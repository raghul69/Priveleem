#!/bin/bash

# Run complete demo of enclave AI confidential inference system

set -e

echo "=================================="
echo "Enclave AI Confidential Inference Demo"
echo "=================================="

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"
command -v python3 &> /dev/null || { echo "Python 3 is required"; exit 1; }
command -v node &> /dev/null || { echo "Node.js is required"; exit 1; }

# Setup Python environment
echo -e "${YELLOW}Setting up Python environment...${NC}"
python3 -m venv venv || true
source venv/bin/activate

# Install Python dependencies
echo -e "${YELLOW}Installing Python dependencies...${NC}"
pip install -q -r client/requirements.txt
pip install -q -r enclave/requirements.txt

# Install Node dependencies
echo -e "${YELLOW}Installing Node dependencies...${NC}"
npm install > /dev/null 2>&1

# Generate keypair for demo
echo -e "${YELLOW}Generating keypair...${NC}"
python3 << 'EOF'
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

# Generate private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend()
)

# Save private key
with open("demo_private_key.pem", "wb") as f:
    f.write(private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    ))

# Save public key
public_key = private_key.public_key()
with open("demo_public_key.pem", "wb") as f:
    f.write(public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ))

print("✓ Keys generated")
EOF

# Create sample request
echo -e "${YELLOW}Creating sample inference request...${NC}"
cat > demo_request.json << 'EOF'
{
  "model": "risk_model",
  "features": [0.5, 0.7, 0.3, 0.6, 0.4]
}
EOF

echo -e "${GREEN}Demo preparation complete!${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Start the enclave server:"
echo "   python3 enclave/enclave_server.py"
echo ""
echo "2. In another terminal, encrypt and submit a request:"
echo "   python3 client/encrypt.py --input demo_request.json --output demo_encrypted.bin --key demo_public_key.pem"
echo "   python3 client/submit_request.py --data demo_request.json --enclave-url http://localhost:8000 --key demo_public_key.pem"
echo ""
echo "3. Deploy smart contracts:"
echo "   npm run deploy"
echo ""

echo -e "${GREEN}Demo setup complete!${NC}"
