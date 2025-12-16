# Smart Contracts

Solidity smart contracts for managing inference verification, staking, and slashing on the blockchain.

## Contracts

### ZenInference.sol

Main contract for inference verification:
- Registers inference requests and results
- Verifies zero-knowledge proofs
- Manages attestation verification
- Stores inference metadata

### ZenStaking.sol

Staking contract for validator participation:
- Allows validators to stake ZEN tokens
- Manages stake delegation
- Tracks validator performance
- Handles reward distribution

### ZenSlashing.sol

Slashing contract for penalizing malicious validators:
- Defines slashing conditions
- Executes slashing penalties
- Tracks slash events
- Manages dispute resolution

## Deployment

```bash
npx hardhat run scripts/deploy.ts --network <network>
```

## Testing

```bash
npx hardhat test
```

## Contract Architecture

```
┌─────────────────┐
│ ZenInference    │
│ - Verifies ZK   │
│ - Stores proofs │
│ - Tracks results│
└────────┬────────┘
         │
         ├─→ ZenStaking ────────→ ZenSlashing
             - Validator stakes   - Slash penalties
             - Reward tracking    - Dispute handling
```

## Security Considerations

- Role-based access control
- Time-locked operations
- Proof verification before settlement
- Multi-signature requirements for critical operations
