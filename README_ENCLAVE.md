# Enclave AI Confidential Inference

A comprehensive system for secure, confidential AI inference using trusted execution environments (TEEs), zero-knowledge proofs, and blockchain-based attestation.

## Architecture Overview

This project demonstrates a complete end-to-end solution for confidential AI inference combining:

- **Enclave**: Python-based server running in a Trusted Execution Environment (TEE)
- **Client**: Python client for submitting encrypted requests and decrypting results
- **ZK Proofs**: Zero-knowledge circuits to verify model outputs without revealing data
- **Smart Contracts**: Blockchain-based staking and slashing for attestation verification
- **Attestation**: Integration with TEE attestation mechanisms

## Project Structure

```
enclave-ai-confidential-inference/
├── client/               # Python client for secure submissions
├── enclave/              # Python enclave server
│   ├── model/            # AI models (ONNX format)
│   └── attestation/      # Attestation generation
├── zk/                   # Zero-knowledge proofs
│   ├── circuit/          # Circom circuits
│   ├── prover/           # ZK proof generation
│   └── verifier/         # ZK proof verification
├── contracts/            # Solidity smart contracts
├── scripts/              # Deployment and test scripts
├── docs/                 # Architecture and threat model documentation
└── tests/                # Test suites
```

## Components

### Client
- Python-based client for encrypted request submission
- End-to-end encryption using the enclave's public key
- Result decryption and verification

### Enclave
- Runs inside a TEE (Intel SGX, AMD SEV, etc.)
- Hosts ONNX-based AI models
- Processes encrypted requests and generates attestations
- Provides cryptographic proofs of execution

### ZK Proofs
- Circom circuits for threshold checking
- TypeScript prover for generating zero-knowledge proofs
- Verifier for on-chain proof validation

### Smart Contracts
- ZenInference: Core inference contract
- ZenStaking: Staking mechanism for attestation
- ZenSlashing: Slashing for malicious behavior

## Getting Started

### Prerequisites
- Python 3.8+
- Node.js 16+ (for contracts and ZK)
- Docker (for enclave)

### Installation

```bash
# Install client dependencies
cd client
pip install -r requirements.txt

# Install enclave dependencies
cd ../enclave
pip install -r requirements.txt

# Install ZK and contract dependencies
cd ../zk
npm install
```

### Running the Demo

```bash
./scripts/run_demo.sh
```

### Running Tests

```bash
./scripts/local_test.sh
```

## Documentation

- [Architecture](docs/architecture.md) - System design and components
- [Threat Model](docs/threat_model.md) - Security assumptions and threat analysis
- [ZEN Token Flow](docs/zen_token_flow.md) - Economic model and token mechanics
- [Demo Walkthrough](docs/demo_walkthrough.md) - Step-by-step demo guide

## License

MIT License - See LICENSE file for details
