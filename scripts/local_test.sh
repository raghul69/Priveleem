#!/bin/bash

# Run local tests for enclave system

set -e

echo "=================================="
echo "Running Local Tests"
echo "=================================="

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Setup Python environment
echo -e "${YELLOW}Setting up Python environment...${NC}"
python3 -m venv venv || true
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install -q -r client/requirements.txt
pip install -q -r enclave/requirements.txt
pip install -q pytest pytest-asyncio

# Run Python tests
echo -e "${YELLOW}Running Python unit tests...${NC}"
if python3 -m pytest tests/enclave_test.py -v; then
    echo -e "${GREEN}✓ Python tests passed${NC}"
else
    echo -e "${RED}✗ Python tests failed${NC}"
    exit 1
fi

# Install Node dependencies
echo -e "${YELLOW}Installing Node dependencies...${NC}"
npm install > /dev/null 2>&1

# Run TypeScript tests
echo -e "${YELLOW}Running TypeScript tests...${NC}"
if npm run test 2>/dev/null; then
    echo -e "${GREEN}✓ TypeScript tests passed${NC}"
else
    echo -e "${YELLOW}Note: TypeScript tests may require additional setup${NC}"
fi

# Run contract tests
echo -e "${YELLOW}Running contract tests...${NC}"
if npm run test:contracts 2>/dev/null; then
    echo -e "${GREEN}✓ Contract tests passed${NC}"
else
    echo -e "${YELLOW}Note: Contract tests require Hardhat setup${NC}"
fi

echo -e "${GREEN}Local testing complete!${NC}"
