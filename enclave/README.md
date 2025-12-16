# Enclave Server

Trusted execution environment (TEE) server for secure, confidential AI inference.

## Features

- Runs inside Intel SGX, AMD SEV, or other TEE
- Processes encrypted inference requests
- Generates attestation proofs
- Returns encrypted results

## Building

### Docker Build

```bash
docker build -t enclave-server:latest .
```

### Running Locally (Simulation Mode)

```bash
python enclave_server.py
```

## Architecture

### Components

1. **Enclave Server** - Main Flask server handling encrypted requests
2. **Model Loading** - ONNX runtime for AI model execution
3. **Attestation** - TEE attestation generation (SGX/SEV)
4. **Encryption** - Result encryption using client's public key

### Endpoints

- `POST /api/infer` - Submit encrypted inference request
- `GET /api/result/{request_id}` - Retrieve encrypted result
- `GET /api/attestation/{request_id}` - Get attestation for result

## Configuration

Create `config.json`:

```json
{
  "port": 8000,
  "model_path": "./model/risk_model.onnx",
  "attestation_type": "sgx",
  "result_timeout": 300
}
```

## Security Considerations

- Requests are decrypted only inside the TEE
- Results are encrypted before transmission
- Attestations prove execution inside authentic TEE
- Private keys never leave the enclave
