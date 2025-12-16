# Zero-Knowledge Proofs

Zero-knowledge circuit implementations for verifying confidential inference properties without revealing the underlying data.

## Architecture

- **Circuit**: Circom circuit implementing threshold checking logic
- **Prover**: TypeScript code to generate ZK proofs
- **Verifier**: On-chain verification of ZK proofs

## Components

### Circuit (Circom)

`circuit/threshold_check.circom` - Implements logic to prove:
- Model output is above/below a threshold
- Prediction confidence meets requirements
- Without revealing actual output values

### Prover

`prover/generate_proof.ts` - Generates zero-knowledge proofs:
- Compiles circuit
- Generates witness
- Creates proof

### Verifier

`verifier/verify_proof.ts` - Verifies proofs on-chain:
- Validates proof structure
- Checks proof against public signals
- Returns verification result

## Building

```bash
npm install
npx ts-node prover/generate_proof.ts
```

## Usage

```typescript
import { generateProof } from './prover/generate_proof';

const proof = await generateProof({
  modelOutput: 0.75,
  threshold: 0.5,
  confidence: 0.95
});
```

## Requirements

- Node.js 16+
- snarkjs
- circomlibjs
- ethereum-cryptography
