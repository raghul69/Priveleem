"""
Attestation generation for TEE execution.
Supports Intel SGX, AMD SEV, and simulation modes.
"""

import json
import hashlib
import hmac
from datetime import datetime, timedelta
from typing import Optional


class AttestationGenerator:
    """Generate attestations for TEE execution."""

    def __init__(self, attestation_type: str = 'simulation'):
        """
        Initialize attestation generator.

        Args:
            attestation_type: Type of attestation ('sgx', 'sev', 'simulation')
        """
        self.attestation_type = attestation_type
        self.attestation_key = b'confidential-enclave-key-12345'

    def generate(self, request_id: str, result_hash: str, 
                server_public_key: str) -> str:
        """
        Generate attestation for an execution.

        Args:
            request_id: Unique request identifier
            result_hash: Hash of the result
            server_public_key: Server's public key

        Returns:
            Attestation string (JSON format)
        """
        timestamp = datetime.utcnow().isoformat()
        expiry = (datetime.utcnow() + timedelta(hours=1)).isoformat()
        
        attestation_data = {
            'type': self.attestation_type,
            'request_id': request_id,
            'result_hash': result_hash,
            'server_public_key': server_public_key,
            'timestamp': timestamp,
            'expiry': expiry,
            'quote': self._generate_quote(request_id, result_hash),
            'signature': self._generate_signature(request_id, result_hash)
        }
        
        return json.dumps(attestation_data, indent=2)

    def _generate_quote(self, request_id: str, result_hash: str) -> str:
        """
        Generate TEE quote (simplified for simulation).

        Args:
            request_id: Request identifier
            result_hash: Result hash

        Returns:
            Quote string
        """
        if self.attestation_type == 'sgx':
            return self._generate_sgx_quote(request_id, result_hash)
        elif self.attestation_type == 'sev':
            return self._generate_sev_quote(request_id, result_hash)
        else:  # simulation
            return self._generate_simulation_quote(request_id, result_hash)

    def _generate_sgx_quote(self, request_id: str, result_hash: str) -> str:
        """Generate Intel SGX quote."""
        quote_data = f"{request_id}:{result_hash}:sgx"
        quote_hash = hashlib.sha256(quote_data.encode()).hexdigest()
        return f"sgx-quote-{quote_hash}"

    def _generate_sev_quote(self, request_id: str, result_hash: str) -> str:
        """Generate AMD SEV quote."""
        quote_data = f"{request_id}:{result_hash}:sev"
        quote_hash = hashlib.sha256(quote_data.encode()).hexdigest()
        return f"sev-quote-{quote_hash}"

    def _generate_simulation_quote(self, request_id: str, result_hash: str) -> str:
        """Generate simulation quote."""
        quote_data = f"{request_id}:{result_hash}:simulation"
        quote_hash = hashlib.sha256(quote_data.encode()).hexdigest()
        return f"simulation-quote-{quote_hash}"

    def _generate_signature(self, request_id: str, result_hash: str) -> str:
        """
        Generate HMAC signature of attestation data.

        Args:
            request_id: Request identifier
            result_hash: Result hash

        Returns:
            Signature string
        """
        data = f"{request_id}:{result_hash}".encode()
        signature = hmac.new(self.attestation_key, data, hashlib.sha256).hexdigest()
        return signature

    def verify(self, attestation_json: str) -> bool:
        """
        Verify an attestation (simplified).

        Args:
            attestation_json: Attestation in JSON format

        Returns:
            True if attestation is valid
        """
        try:
            attestation = json.loads(attestation_json)
            
            # Check required fields
            required_fields = ['type', 'request_id', 'result_hash', 'signature']
            for field in required_fields:
                if field not in attestation:
                    return False
            
            # Verify signature
            data = f"{attestation['request_id']}:{attestation['result_hash']}".encode()
            expected_sig = hmac.new(
                self.attestation_key,
                data,
                hashlib.sha256
            ).hexdigest()
            
            return attestation['signature'] == expected_sig
        except (json.JSONDecodeError, KeyError):
            return False
