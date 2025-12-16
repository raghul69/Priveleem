"""
Client-side encryption module for confidential inference requests.
Encrypts requests using the enclave's public key.
"""

import json
import argparse
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend
import base64


class EncryptionClient:
    """Client for encrypting inference requests."""

    def __init__(self, enclave_public_key_path: str):
        """
        Initialize the encryption client.

        Args:
            enclave_public_key_path: Path to the enclave's public key file
        """
        self.enclave_public_key = self._load_public_key(enclave_public_key_path)

    @staticmethod
    def _load_public_key(key_path: str):
        """Load public key from file."""
        with open(key_path, 'rb') as f:
            return serialization.load_pem_public_key(
                f.read(),
                backend=default_backend()
            )

    def encrypt_request(self, request_data: dict) -> str:
        """
        Encrypt a request dictionary.

        Args:
            request_data: Dictionary containing the inference request

        Returns:
            Base64-encoded encrypted data
        """
        request_json = json.dumps(request_data).encode('utf-8')
        
        encrypted_data = self.enclave_public_key.encrypt(
            request_json,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return base64.b64encode(encrypted_data).decode('utf-8')

    def encrypt_file(self, input_path: str, output_path: str):
        """
        Encrypt a JSON file containing request data.

        Args:
            input_path: Path to input JSON file
            output_path: Path to output encrypted file
        """
        with open(input_path, 'r') as f:
            request_data = json.load(f)
        
        encrypted = self.encrypt_request(request_data)
        
        with open(output_path, 'wb') as f:
            f.write(base64.b64decode(encrypted))


def main():
    parser = argparse.ArgumentParser(description='Encrypt inference request')
    parser.add_argument('--input', required=True, help='Input JSON file')
    parser.add_argument('--output', required=True, help='Output encrypted file')
    parser.add_argument('--key', required=True, help='Path to enclave public key')
    
    args = parser.parse_args()
    
    client = EncryptionClient(args.key)
    client.encrypt_file(args.input, args.output)
    
    print(f"Request encrypted successfully: {args.output}")


if __name__ == '__main__':
    main()
