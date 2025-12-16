# Enclave AI Client

Python client for submitting encrypted requests to the confidential inference enclave.

## Features

- End-to-end encryption with the enclave's public key
- Automatic result decryption
- Attestation verification
- Request submission and polling for results

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Request Submission

```python
from encrypt import EncryptionClient

client = EncryptionClient(enclave_public_key='path/to/key.pub')
encrypted_request = client.encrypt_request({
    'model': 'risk_model',
    'features': [0.5, 0.7, 0.3]
})

result = client.submit(encrypted_request)
decrypted_result = client.decrypt(result)
```

### Encryption

```bash
python encrypt.py --input data.json --output encrypted_data.bin
```

### Decryption

```bash
python decrypt.py --input encrypted_data.bin --key private_key.pem --output decrypted_data.json
```

### Submit Request

```bash
python submit_request.py --data data.json --enclave-url http://localhost:8000
```

## Components

### encrypt.py
Handles client-side encryption of inference requests using the enclave's public key.

### decrypt.py
Handles decryption of results using the client's private key.

### submit_request.py
Submits encrypted requests to the enclave and handles polling for results.

## Configuration

Configure enclave connection details in `config.json`:

```json
{
  "enclave_url": "http://localhost:8000",
  "enclave_public_key": "path/to/enclave.pub",
  "request_timeout": 300,
  "poll_interval": 1
}
```
