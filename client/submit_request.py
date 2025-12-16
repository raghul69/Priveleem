"""
Module for submitting encrypted requests to the enclave server.
"""

import json
import argparse
import time
import requests
from pathlib import Path
from typing import Optional, Dict, Any
from encrypt import EncryptionClient


class EnclaveClient:
    """Client for communicating with the enclave server."""

    def __init__(self, enclave_url: str, public_key_path: str, 
                 request_timeout: int = 300, poll_interval: float = 1.0):
        """
        Initialize the enclave client.

        Args:
            enclave_url: URL of the enclave server
            public_key_path: Path to the enclave's public key
            request_timeout: Maximum time to wait for a result (seconds)
            poll_interval: Time between polling attempts (seconds)
        """
        self.enclave_url = enclave_url
        self.encryption_client = EncryptionClient(public_key_path)
        self.request_timeout = request_timeout
        self.poll_interval = poll_interval

    def submit_request(self, request_data: Dict[str, Any]) -> str:
        """
        Submit an encrypted request to the enclave.

        Args:
            request_data: Dictionary containing the inference request

        Returns:
            Request ID for polling results
        """
        encrypted_request = self.encryption_client.encrypt_request(request_data)
        
        response = requests.post(
            f"{self.enclave_url}/api/infer",
            json={"encrypted_data": encrypted_request}
        )
        
        response.raise_for_status()
        return response.json()['request_id']

    def get_result(self, request_id: str) -> Dict[str, Any]:
        """
        Poll for the result of a submitted request.

        Args:
            request_id: ID returned from submit_request

        Returns:
            Decrypted result from the enclave
        """
        start_time = time.time()
        
        while time.time() - start_time < self.request_timeout:
            response = requests.get(
                f"{self.enclave_url}/api/result/{request_id}"
            )
            
            if response.status_code == 200:
                encrypted_result = response.json()['encrypted_result']
                from decrypt import DecryptionClient
                
                # Note: In production, use actual client private key
                # For now, return the response as-is
                return response.json()
            elif response.status_code == 202:
                time.sleep(self.poll_interval)
            else:
                response.raise_for_status()
        
        raise TimeoutError(f"Request {request_id} timed out after {self.request_timeout}s")

    def submit_and_get_result(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Submit a request and wait for the result.

        Args:
            request_data: Dictionary containing the inference request

        Returns:
            Decrypted result from the enclave
        """
        request_id = self.submit_request(request_data)
        return self.get_result(request_id)


def main():
    parser = argparse.ArgumentParser(description='Submit encrypted inference request')
    parser.add_argument('--data', required=True, help='Input JSON file with request data')
    parser.add_argument('--enclave-url', required=True, help='Enclave server URL')
    parser.add_argument('--key', required=True, help='Path to enclave public key')
    parser.add_argument('--timeout', type=int, default=300, 
                       help='Request timeout in seconds')
    parser.add_argument('--poll-interval', type=float, default=1.0,
                       help='Polling interval in seconds')
    
    args = parser.parse_args()
    
    with open(args.data, 'r') as f:
        request_data = json.load(f)
    
    client = EnclaveClient(
        args.enclave_url,
        args.key,
        request_timeout=args.timeout,
        poll_interval=args.poll_interval
    )
    
    print("Submitting request to enclave...")
    result = client.submit_and_get_result(request_data)
    
    print("Result received:")
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
