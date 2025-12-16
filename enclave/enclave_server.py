"""
Enclave server for confidential AI inference.
Runs inside a trusted execution environment (TEE).
"""

import json
import argparse
import uuid
from flask import Flask, request, jsonify
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend
import base64
import onnxruntime as ort
from attestation.generate_attestation import AttestationGenerator


app = Flask(__name__)

# In-memory request storage (replace with database in production)
request_store = {}
result_store = {}
attestation_store = {}


class EnclaveServer:
    """Main enclave server for confidential inference."""

    def __init__(self, model_path: str = None, attestation_type: str = 'sgx'):
        """
        Initialize the enclave server.

        Args:
            model_path: Path to ONNX model file
            attestation_type: Type of attestation (sgx, sev, etc.)
        """
        self.model_path = model_path
        self.attestation_type = attestation_type
        self.attestation_generator = AttestationGenerator(attestation_type)
        self.session = None
        
        if model_path and Path(model_path).exists():
            self.session = ort.InferenceSession(model_path)
        
        # Generate server keypair
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()

    def get_public_key(self) -> str:
        """Get server's public key in PEM format."""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')

    def process_request(self, encrypted_data: str, client_public_key: str = None) -> dict:
        """
        Process an encrypted inference request.

        Args:
            encrypted_data: Base64-encoded encrypted request
            client_public_key: Client's public key for result encryption

        Returns:
            Decrypted request data
        """
        encrypted_bytes = base64.b64decode(encrypted_data)
        
        decrypted_data = self.private_key.decrypt(
            encrypted_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return json.loads(decrypted_data.decode('utf-8'))

    def run_inference(self, request_data: dict) -> dict:
        """
        Run inference on the provided data.

        Args:
            request_data: Request containing model and features

        Returns:
            Inference result
        """
        if not self.session:
            return {
                'status': 'error',
                'message': 'Model not loaded'
            }
        
        features = request_data.get('features', [])
        
        # Get input name
        input_name = self.session.get_inputs()[0].name
        
        # Run inference
        try:
            import numpy as np
            input_array = np.array([features]).astype(np.float32)
            result = self.session.run(None, {input_name: input_array})
            
            return {
                'status': 'success',
                'output': result[0].tolist(),
                'model': request_data.get('model', 'unknown')
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    def encrypt_result(self, result: dict, client_public_key_pem: str = None) -> str:
        """
        Encrypt result for transmission to client.

        Args:
            result: Result dictionary to encrypt
            client_public_key_pem: Client's public key (PEM format)

        Returns:
            Base64-encoded encrypted result
        """
        result_json = json.dumps(result).encode('utf-8')
        
        if client_public_key_pem:
            from cryptography.hazmat.primitives import serialization
            client_public_key = serialization.load_pem_public_key(
                client_public_key_pem.encode('utf-8'),
                backend=default_backend()
            )
            
            encrypted_data = client_public_key.encrypt(
                result_json,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
        else:
            # Encrypt with server key for testing
            encrypted_data = self.public_key.encrypt(
                result_json,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
        
        return base64.b64encode(encrypted_data).decode('utf-8')

    def generate_attestation(self, request_id: str, result: dict) -> str:
        """
        Generate attestation for the request result.

        Args:
            request_id: Request identifier
            result: Result data to attest

        Returns:
            Attestation string
        """
        attestation = self.attestation_generator.generate(
            request_id=request_id,
            result_hash=self._hash_result(result),
            server_public_key=self.get_public_key()
        )
        return attestation

    @staticmethod
    def _hash_result(result: dict) -> str:
        """Hash result for attestation."""
        import hashlib
        result_json = json.dumps(result, sort_keys=True).encode('utf-8')
        return hashlib.sha256(result_json).hexdigest()


# Global server instance
server = None


def init_server(model_path=None, attestation_type='sgx'):
    """Initialize the enclave server."""
    global server
    server = EnclaveServer(model_path, attestation_type)


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'healthy'}), 200


@app.route('/api/pubkey', methods=['GET'])
def get_public_key():
    """Get server's public key."""
    return jsonify({'public_key': server.get_public_key()}), 200


@app.route('/api/infer', methods=['POST'])
def submit_inference():
    """Submit an encrypted inference request."""
    try:
        data = request.get_json()
        encrypted_data = data.get('encrypted_data')
        client_public_key = data.get('client_public_key')
        
        if not encrypted_data:
            return jsonify({'error': 'Missing encrypted_data'}), 400
        
        request_id = str(uuid.uuid4())
        
        # Decrypt and process
        request_data = server.process_request(encrypted_data, client_public_key)
        request_store[request_id] = request_data
        
        # Run inference
        result = server.run_inference(request_data)
        result_store[request_id] = result
        
        # Generate attestation
        attestation = server.generate_attestation(request_id, result)
        attestation_store[request_id] = attestation
        
        return jsonify({'request_id': request_id}), 202
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/result/<request_id>', methods=['GET'])
def get_result(request_id):
    """Retrieve encrypted result."""
    if request_id not in result_store:
        return jsonify({'error': 'Result not found'}), 404
    
    result = result_store[request_id]
    encrypted_result = server.encrypt_result(result)
    
    return jsonify({'encrypted_result': encrypted_result}), 200


@app.route('/api/attestation/<request_id>', methods=['GET'])
def get_attestation(request_id):
    """Get attestation for a result."""
    if request_id not in attestation_store:
        return jsonify({'error': 'Attestation not found'}), 404
    
    attestation = attestation_store[request_id]
    
    return jsonify({
        'request_id': request_id,
        'attestation': attestation,
        'server_public_key': server.get_public_key()
    }), 200


def main():
    parser = argparse.ArgumentParser(description='Run enclave server')
    parser.add_argument('--model', help='Path to ONNX model')
    parser.add_argument('--attestation-type', default='sgx',
                       choices=['sgx', 'sev', 'simulation'],
                       help='Type of attestation')
    parser.add_argument('--port', type=int, default=8000, help='Port to listen on')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    
    args = parser.parse_args()
    
    init_server(args.model, args.attestation_type)
    
    print(f"Enclave server starting on {args.host}:{args.port}")
    print(f"Public key:\n{server.get_public_key()}")
    
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == '__main__':
    main()
