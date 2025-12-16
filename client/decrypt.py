"""
Client-side decryption module for inference results.
Decrypts results using the client's private key.
"""

import json
import argparse
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import base64


class DecryptionClient:
    """Client for decrypting inference results."""

    def __init__(self, private_key_path: str, password: bytes = None):
        """
        Initialize the decryption client.

        Args:
            private_key_path: Path to the client's private key file
            password: Password for encrypted private key (optional)
        """
        self.private_key = self._load_private_key(private_key_path, password)

    @staticmethod
    def _load_private_key(key_path: str, password: bytes = None):
        """Load private key from file."""
        with open(key_path, 'rb') as f:
            return serialization.load_pem_private_key(
                f.read(),
                password=password,
                backend=default_backend()
            )

    def decrypt_result(self, encrypted_data: str) -> dict:
        """
        Decrypt a result from the enclave.

        Args:
            encrypted_data: Base64-encoded encrypted result

        Returns:
            Decrypted result dictionary
        """
        encrypted_bytes = base64.b64decode(encrypted_data)
        
        from cryptography.hazmat.primitives.asymmetric import padding
        from cryptography.hazmat.primitives import hashes
        
        decrypted_data = self.private_key.decrypt(
            encrypted_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return json.loads(decrypted_data.decode('utf-8'))

    def decrypt_file(self, input_path: str, output_path: str):
        """
        Decrypt an encrypted results file.

        Args:
            input_path: Path to encrypted file
            output_path: Path to output JSON file
        """
        with open(input_path, 'rb') as f:
            encrypted_data = base64.b64encode(f.read()).decode('utf-8')
        
        result = self.decrypt_result(encrypted_data)
        
        with open(output_path, 'w') as f:
            json.dump(result, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description='Decrypt inference result')
    parser.add_argument('--input', required=True, help='Input encrypted file')
    parser.add_argument('--output', required=True, help='Output JSON file')
    parser.add_argument('--key', required=True, help='Path to client private key')
    parser.add_argument('--password', help='Password for encrypted private key')
    
    args = parser.parse_args()
    
    password = args.password.encode() if args.password else None
    client = DecryptionClient(args.key, password)
    client.decrypt_file(args.input, args.output)
    
    print(f"Result decrypted successfully: {args.output}")


if __name__ == '__main__':
    main()
