"""
Unit tests for enclave server
"""

import pytest
import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "enclave"))

from enclave_server import EnclaveServer
from attestation.generate_attestation import AttestationGenerator


class TestEnclaveServer:
    """Test suite for enclave server"""

    @pytest.fixture
    def enclave(self):
        """Create enclave server instance"""
        return EnclaveServer(attestation_type='simulation')

    def test_public_key_generation(self, enclave):
        """Test that public key is generated correctly"""
        public_key = enclave.get_public_key()
        assert public_key is not None
        assert "BEGIN PUBLIC KEY" in public_key
        assert "END PUBLIC KEY" in public_key

    def test_process_request(self, enclave):
        """Test request processing"""
        # Create test data
        request_data = {
            'model': 'test_model',
            'features': [0.5, 0.7, 0.3]
        }

        # Encrypt request
        import json
        import base64
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives import hashes

        request_json = json.dumps(request_data).encode('utf-8')
        encrypted_data = enclave.public_key.encrypt(
            request_json,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        encrypted_b64 = base64.b64encode(encrypted_data).decode('utf-8')

        # Process encrypted request
        decrypted = enclave.process_request(encrypted_b64)
        
        assert decrypted['model'] == 'test_model'
        assert decrypted['features'] == [0.5, 0.7, 0.3]

    def test_run_inference(self, enclave):
        """Test inference execution"""
        request_data = {
            'model': 'test_model',
            'features': [0.5, 0.7, 0.3]
        }

        result = enclave.run_inference(request_data)
        
        # When no model is loaded, should return error
        assert result['status'] == 'error'
        assert 'Model not loaded' in result['message']

    def test_encrypt_result(self, enclave):
        """Test result encryption"""
        result = {
            'status': 'success',
            'output': [0.8],
            'model': 'test_model'
        }

        encrypted = enclave.encrypt_result(result)
        
        assert encrypted is not None
        assert len(encrypted) > 0
        
        # Should be valid base64
        import base64
        try:
            base64.b64decode(encrypted)
        except Exception:
            pytest.fail("Encrypted result is not valid base64")

    def test_attestation_generation(self, enclave):
        """Test attestation generation"""
        request_id = "test-request-123"
        result = {'status': 'success', 'output': [0.8]}

        attestation = enclave.generate_attestation(request_id, result)
        
        assert attestation is not None
        assert 'simulation' in attestation
        assert request_id in attestation


class TestAttestationGenerator:
    """Test suite for attestation generation"""

    @pytest.fixture
    def gen(self):
        """Create attestation generator"""
        return AttestationGenerator(attestation_type='simulation')

    def test_generate_attestation(self, gen):
        """Test basic attestation generation"""
        attestation = gen.generate(
            request_id="req-123",
            result_hash="abc123def456",
            server_public_key="test-key"
        )
        
        assert attestation is not None
        data = json.loads(attestation)
        
        assert data['type'] == 'simulation'
        assert data['request_id'] == 'req-123'
        assert data['result_hash'] == 'abc123def456'

    def test_attestation_verification(self, gen):
        """Test attestation verification"""
        attestation = gen.generate(
            request_id="req-123",
            result_hash="abc123def456",
            server_public_key="test-key"
        )
        
        assert gen.verify(attestation) is True

    def test_sgx_quote_generation(self, gen):
        """Test SGX quote generation"""
        quote = gen._generate_sgx_quote("req-123", "hash-123")
        assert quote.startswith("sgx-quote-")

    def test_sev_quote_generation(self, gen):
        """Test SEV quote generation"""
        quote = gen._generate_sev_quote("req-123", "hash-123")
        assert quote.startswith("sev-quote-")

    def test_simulation_quote_generation(self, gen):
        """Test simulation quote generation"""
        quote = gen._generate_simulation_quote("req-123", "hash-123")
        assert quote.startswith("simulation-quote-")


class TestEncryption:
    """Test encryption and decryption"""

    def test_encrypt_decrypt_roundtrip(self):
        """Test that encryption/decryption is reversible"""
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.hazmat.backends import default_backend
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import padding
        import json
        import base64

        # Generate keypair
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        public_key = private_key.public_key()

        # Test data
        test_data = {'model': 'test', 'features': [0.5, 0.7]}
        test_json = json.dumps(test_data).encode('utf-8')

        # Encrypt
        encrypted = public_key.encrypt(
            test_json,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        # Decrypt
        decrypted = private_key.decrypt(
            encrypted,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        result = json.loads(decrypted.decode('utf-8'))
        assert result == test_data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
