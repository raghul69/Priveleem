# Architecture Overview

## System Design

The Enclave AI Confidential Inference system combines trusted execution environments (TEEs), zero-knowledge proofs, and blockchain-based attestation to enable secure, confidential AI inference at scale.

## Components

### 1. Client Layer

**Purpose**: Submit encrypted inference requests and retrieve decrypted results

**Components**:
- `encrypt.py`: Client-side request encryption
- `decrypt.py`: Result decryption
- `submit_request.py`: Request submission and polling

**Flow**:
1. Client encrypts request using enclave's public key
2. Submits encrypted request to enclave server
3. Polls for result
4. Decrypts result using own private key

### 2. Enclave Server

**Purpose**: Execute AI models inside a trusted execution environment

**Components**:
- `enclave_server.py`: Main TEE server
- `model/`: ONNX AI models
- `attestation/`: TEE attestation generation

**Supported TEEs**:
- Intel SGX (Software Guard Extensions)
- AMD SEV (Secure Encrypted Virtualization)
- Simulation mode for development

**Execution Flow**:
1. Receive encrypted request
2. Decrypt inside TEE (confidential)
3. Load and execute ONNX model
4. Generate attestation proof
5. Encrypt result with client's public key
6. Return encrypted result

### 3. Zero-Knowledge Proof System

**Purpose**: Verify properties of AI model outputs without revealing actual values

**Components**:
- `circuit/threshold_check.circom`: Circom circuit
- `prover/generate_proof.ts`: Proof generation
- `verifier/verify_proof.ts`: Proof verification

**Use Cases**:
- Verify model output is above/below threshold
- Prove prediction confidence
- Demonstrate compliance with constraints

### 4. Smart Contracts

**Purpose**: Manage on-chain attestation, staking, and slashing

**Contracts**:
- `ZenInference.sol`: Inference verification and proof storage
- `ZenStaking.sol`: Validator staking and rewards
- `ZenSlashing.sol`: Malicious behavior penalties

**Integration**:
- Stores inference proofs on-chain
- Manages validator staking
- Enforces slashing for violations

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        Client Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ encrypt.py   │  │ decrypt.py   │  │ submit_request   │  │
│  │ - RSA        │  │ - Decryption │  │ .py              │  │
│  │   encryption │  │ - Result     │  │ - Polling        │  │
│  │              │  │   retrieval  │  │ - Error handling │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
        ┌───────────┴──────────┐   ┌───┴──────────────────┐
        │                      │   │                      │
        ▼                      ▼   ▼                      ▼
  ┌──────────────┐      ┌──────────────┐         ┌──────────────┐
  │ ZK Proof     │      │   Enclave    │         │  Blockchain  │
  │   System     │      │    Server    │         │   Network    │
  │              │      │              │         │              │
  │ ┌──────────┐ │      │ ┌──────────┐ │         │ ┌──────────┐ │
  │ │ Circuit  │ │      │ │ TEE      │ │         │ │ZenInfer- │ │
  │ │threshold │ │      │ │Server    │ │         │ │ence.sol  │ │
  │ │_check    │ │      │ │          │ │         │ │          │ │
  │ └──────────┘ │      │ ├──────────┤ │         │ ├──────────┤ │
  │ ┌──────────┐ │      │ │ONNX      │ │         │ │ZenStaking│ │
  │ │ Prover   │ │      │ │Models    │ │         │ │.sol      │ │
  │ │generate_ │ │      │ │          │ │         │ │          │ │
  │ │proof.ts  │ │      │ ├──────────┤ │         │ ├──────────┤ │
  │ └──────────┘ │      │ │Attestation│ │         │ │ZenSlashing│
  │ ┌──────────┐ │      │ │Generator │ │         │ │.sol       │
  │ │ Verifier │ │      │ │          │ │         │ │          │
  │ │verify_   │ │      │ └──────────┘ │         │ └──────────┘ │
  │ │proof.ts  │ │      └──────────────┘         └──────────────┘
  │ └──────────┘ │
  └──────────────┘
```

## Data Flow

### Inference Request

```
Client                Enclave                Blockchain
  │                     │                       │
  ├─ Generate keypair──→ │                       │
  │                     │                       │
  ├─ Encrypt request───→ │                       │
  │                     │                       │
  ├─ Submit request────→ │                       │
  │                     ├─ Decrypt request       │
  │                     ├─ Run inference         │
  │                     ├─ Generate attestation  │
  │                     ├─ Generate ZK proof───→ │
  │                     ├─ Encrypt result       │
  │                     │                       ├─ Verify proof
  │                     │                       ├─ Store metadata
  │                     │                       ├─ Update state
  │  ←── Return result ─┤                       │
  │                     │                       │
  ├─ Decrypt result     │                       │
  │                     │                       │
  └─ Process output     │                       │
```

### Validator Staking

```
Validator          Blockchain
  │                   │
  ├─ Approve tokens──→ │
  │                   │
  ├─ Stake tokens────→ │
  │                   ├─ Record stake
  │                   ├─ Track duration
  │                   ├─ Calculate rewards
  │                   │
  │ ←─ Confirm stake ─┤
  │                   │
  │ [After duration]  │
  │                   │
  ├─ Claim rewards───→ │
  │                   ├─ Transfer rewards
  │                   │
  │ ←─ Send tokens ───┤
  │                   │
  └─ Receive tokens  │
```

## Security Properties

### Confidentiality
- Request data encrypted with enclave public key
- Decryption only occurs inside TEE
- Result encryption before transmission

### Integrity
- Attestations prove execution inside authentic TEE
- ZK proofs verify output properties cryptographically
- Smart contracts enforce state consistency

### Availability
- Redundant enclave instances
- Blockchain-based verification enables fallback
- Validator network ensures decentralization

## Deployment Models

### Development
- Enclave in simulation mode (no TEE required)
- Local Python server
- In-memory state management

### Staging
- Single SGX enclave instance
- Test blockchain network
- Full attestation validation

### Production
- Multi-region SGX/SEV deployment
- Mainnet blockchain
- Advanced slashing and dispute resolution
