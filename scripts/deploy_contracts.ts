/**
 * Deploy smart contracts for the ZEN Inference system
 */

import { ethers } from "hardhat";

async function main() {
  console.log("Starting contract deployment...");

  const [deployer] = await ethers.getSigners();
  console.log("Deploying contracts with account:", deployer.address);

  // Deploy ZEN Token (mock ERC20)
  console.log("\n1. Deploying ZEN Token...");
  const ZENToken = await ethers.getContractFactory("MockERC20");
  const zenToken = await ZENToken.deploy("ZEN Token", "ZEN", ethers.parseEther("1000000"));
  await zenToken.waitForDeployment();
  const zenTokenAddress = await zenToken.getAddress();
  console.log("ZEN Token deployed to:", zenTokenAddress);

  // Deploy Proof Verifier (mock)
  console.log("\n2. Deploying Proof Verifier...");
  const ProofVerifier = await ethers.getContractFactory("MockProofVerifier");
  const proofVerifier = await ProofVerifier.deploy();
  await proofVerifier.waitForDeployment();
  const proofVerifierAddress = await proofVerifier.getAddress();
  console.log("Proof Verifier deployed to:", proofVerifierAddress);

  // Deploy ZenInference
  console.log("\n3. Deploying ZenInference...");
  const ZenInference = await ethers.getContractFactory("ZenInference");
  const zenInference = await ZenInference.deploy(proofVerifierAddress);
  await zenInference.waitForDeployment();
  const zenInferenceAddress = await zenInference.getAddress();
  console.log("ZenInference deployed to:", zenInferenceAddress);

  // Deploy ZenStaking
  console.log("\n4. Deploying ZenStaking...");
  const ZenStaking = await ethers.getContractFactory("ZenStaking");
  const zenStaking = await ZenStaking.deploy(zenTokenAddress);
  await zenStaking.waitForDeployment();
  const zenStakingAddress = await zenStaking.getAddress();
  console.log("ZenStaking deployed to:", zenStakingAddress);

  // Deploy ZenSlashing
  console.log("\n5. Deploying ZenSlashing...");
  const ZenSlashing = await ethers.getContractFactory("ZenSlashing");
  const zenSlashing = await ZenSlashing.deploy(zenStakingAddress, deployer.address);
  await zenSlashing.waitForDeployment();
  const zenSlashingAddress = await zenSlashing.getAddress();
  console.log("ZenSlashing deployed to:", zenSlashingAddress);

  // Save deployment addresses
  const deployment = {
    network: (await ethers.provider.getNetwork()).name,
    deployer: deployer.address,
    zenToken: zenTokenAddress,
    proofVerifier: proofVerifierAddress,
    zenInference: zenInferenceAddress,
    zenStaking: zenStakingAddress,
    zenSlashing: zenSlashingAddress,
    timestamp: new Date().toISOString(),
  };

  console.log("\n=== Deployment Summary ===");
  console.log(JSON.stringify(deployment, null, 2));

  return deployment;
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
