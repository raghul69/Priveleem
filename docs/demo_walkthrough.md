# Demo Walkthrough

Complete step-by-step guide to running the Enclave AI Confidential Inference system demo.

## Prerequisites

- Python 3.8+
- Node.js 16+
- Docker (optional, for containerized enclave)
- Git

## Setup

### 1. Clone and Install

```bash
git clone <repository>
cd enclave-ai-confidential-inference

# Install Python dependencies
pip install -r client/requirements.txt
pip install -r enclave/requirements.txt

# Install Node dependencies
npm install
```

### 2. Generate Keys

```bash
# Run setup script
bash scripts/run_demo.sh

# Or manually generate keys
python3 << 'EOF'
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend()
)

with open("demo_private_key.pem", "wb") as f:
    f.write(private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))

public_key = private_key.public_key()
with open("demo_public_key.pem", "wb") as f:
    f.write(public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))

print("Keys generated successfully")
EOF
```

## Demo Scenario: Credit Risk Assessment

In this demo, we'll submit an encrypted inference request to assess credit risk and get back a proof-verified result.

### Step 1: Start the Enclave Server

**Terminal 1:**

```bash
cd enclave
python3 enclave_server.py --attestation-type simulation

# Output should show:
# Enclave server starting on 0.0.0.0:8000
# Public key:
# -----BEGIN PUBLIC KEY-----
# ... (your key here)
# -----END PUBLIC KEY-----
```

### Step 2: Create an Inference Request

**Terminal 2:**

Create a sample request file:

```bash
cat > credit_request.json << 'EOF'
{
  "model": "risk_model",
  "features": [
    0.75,  # Income score (normalized)
    0.65,  # Credit history
    0.80,  # Employment stability
    0.45,  # Debt ratio
    0.90   # Payment history
  ]
}
EOF
```

### Step 3: Encrypt the Request

```bash
python3 client/encrypt.py \
  --input credit_request.json \
  --output credit_encrypted.bin \
  --key demo_public_key.pem

# Output: Request encrypted successfully: credit_encrypted.bin
```

### Step 4: Submit the Request

```bash
python3 client/submit_request.py \
  --data credit_request.json \
  --enclave-url http://localhost:8000 \
  --key demo_public_key.pem

# Output shows:
# Submitting request to enclave...
# Result received:
# {
#   "status": "error",
#   "message": "Model not loaded"
# }
```

(Note: Error is expected since we don't have an actual ONNX model loaded)

### Step 5: View Enclave Public Key

```bash
curl http://localhost:8000/api/pubkey

# Returns:
# {"public_key": "-----BEGIN PUBLIC KEY-----\n..."}
```

### Step 6: Check Server Health

```bash
curl http://localhost:8000/api/health

# Returns:
# {"status": "healthy"}
```

## Advanced Demo: Full Integration

### Deploy Smart Contracts

**Terminal 3:**

```bash
# Assuming Hardhat is configured
npx hardhat run scripts/deploy_contracts.ts --network localhost

# Output shows deployed contract addresses:
# ================================
# Contract Deployment Summary
# ================================
# Network: localhost
# Deployer: 0x...
# ZEN Token: 0x...
# Proof Verifier: 0x...
# ZenInference: 0x...
# ZenStaking: 0x...
# ZenSlashing: 0x...
```

### Stake ZEN Tokens

```bash
npx hardhat run << 'EOF'
const hre = require("hardhat");

async function main() {
  const [deployer] = await ethers.getSigners();
  
  // Load staking contract
  const stakingAddress = "0x..."; // from deployment
  const ZenStaking = await ethers.getContractAt("ZenStaking", stakingAddress);
  
  // Approve tokens
  const tokenAddress = "0x...";
  const ERC20 = await ethers.getContractAt("ERC20", tokenAddress);
  await ERC20.approve(stakingAddress, ethers.parseEther("1000"));
  
  // Stake
  const tx = await ZenStaking.stake(ethers.parseEther("100"));
  await tx.wait();
  
  console.log("Staking successful!");
  
  // Check balance
  const stake = await ZenStaking.getStake(deployer.address);
  console.log("Stake amount:", ethers.formatEther(stake), "ZEN");
}

main().catch(error => {
  console.error(error);
  process.exit(1);
});
EOF
```

### Submit Inference with Proof

```bash
npx hardhat run << 'EOF'
const hre = require("hardhat");

async function main() {
  const [requester] = await ethers.getSigners();
  
  // Load contract
  const inferenceAddress = "0x...";
  const ZenInference = await ethers.getContractAt("ZenInference", inferenceAddress);
  
  // Create inference request
  const inputHash = ethers.id("credit_risk_assessment");
  const tx = await ZenInference.requestInference(inputHash);
  const receipt = await tx.wait();
  
  console.log("Request submitted!");
  
  // Get request count
  const count = await ZenInference.getRequestCount();
  console.log("Total requests:", count.toString());
}

main().catch(error => {
  console.error(error);
  process.exit(1);
});
EOF
```

## Testing the Full Pipeline

### Run Unit Tests

```bash
# Python tests
python3 -m pytest tests/enclave_test.py -v

# TypeScript tests
npm test

# Contract tests (if Hardhat is configured)
npx hardhat test
```

### Run Integration Tests

```bash
bash scripts/local_test.sh
```

## Monitoring and Debugging

### View Enclave Logs

Check logs in Terminal 1 where enclave server is running:

```
Enclave server starting on 0.0.0.0:8000
...
POST /api/infer - Request received
Decrypting request...
Processing inference...
Generating attestation...
Encrypting result...
```

### Monitor Blockchain Transactions

If using Hardhat with local network:

```bash
# View accounts and balances
npx hardhat accounts

# Check block number
npx hardhat run << 'EOF'
const blockNumber = await ethers.provider.getBlockNumber();
console.log("Current block:", blockNumber);
EOF
```

### Debug Encryption/Decryption

```bash
python3 << 'EOF'
from client.encrypt import EncryptionClient
from client.decrypt import DecryptionClient
import json

# Test encryption/decryption
enc = EncryptionClient("demo_public_key.pem")
dec = DecryptionClient("demo_private_key.pem")

test_data = {"model": "test", "features": [0.5, 0.7]}
encrypted = enc.encrypt_request(test_data)
print("Encrypted:", encrypted[:50], "...")

# Note: Can't decrypt without the actual private key from the keypair
# In production, client would have their own keypair
EOF
```

## Common Issues and Solutions

### Issue: "Connection refused" on localhost:8000

**Solution**: Make sure enclave server is running (Terminal 1)

```bash
cd enclave
python3 enclave_server.py
```

### Issue: "Model not loaded" error

**Solution**: This is expected without an actual ONNX model. To add a model:

```bash
# Copy ONNX model to enclave/model/
cp my_model.onnx enclave/model/risk_model.onnx

# Restart enclave server with model path
python3 enclave_server.py --model model/risk_model.onnx
```

### Issue: Hardhat compilation errors

**Solution**: Install Hardhat and dependencies:

```bash
npm install hardhat @nomicfoundation/hardhat-toolbox
npx hardhat init
```

### Issue: Python dependency conflicts

**Solution**: Use virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r client/requirements.txt
pip install -r enclave/requirements.txt
```

## Next Steps

1. **Load Real Model**: Replace dummy model with actual ONNX inference model
2. **Deploy to Testnet**: Try deploying contracts to Ethereum testnet
3. **Add TEE Attestation**: Integrate real SGX/SEV attestation
4. **Scale Infrastructure**: Deploy multiple enclave instances
5. **Security Audit**: Get professional security review before production

## Production Checklist

- [ ] Load production ML models
- [ ] Configure TLS for client-server communication
- [ ] Implement request rate limiting
- [ ] Set up monitoring and alerting
- [ ] Configure backup and recovery
- [ ] Deploy to production blockchain
- [ ] Perform security audit
- [ ] Set up incident response procedures
- [ ] Train operations team
- [ ] Monitor for anomalies

## Support

For issues or questions:

1. Check documentation in `docs/`
2. Review code comments and docstrings
3. Check test files for usage examples
4. Open GitHub issues for bugs
5. Submit PRs for improvements
