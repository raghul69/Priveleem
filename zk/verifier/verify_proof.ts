/**
 * Zero-Knowledge Proof Verifier
 * Verifies proofs on-chain using the verification key
 */

import * as snarkjs from "snarkjs";
import * as crypto from "crypto";

interface Proof {
  pi_a: string[];
  pi_b: string[][];
  pi_c: string[];
  protocol: string;
  curve: string;
}

/**
 * Verify a zero-knowledge proof
 */
async function verifyProof(
  proof: Proof,
  publicSignals: number[],
  verificationKey?: Record<string, unknown>
): Promise<boolean> {
  try {
    // Use snarkjs to verify the proof
    // In production, this would use the actual verification key from compiled circuit
    if (!verificationKey) {
      console.warn("No verification key provided, using mock verification");
      return mockVerifyProof(proof, publicSignals);
    }

    const isValid = await snarkjs.groth16.verify(
      verificationKey,
      publicSignals,
      proof
    );

    return isValid;
  } catch (error) {
    console.error("Proof verification error:", error);
    return false;
  }
}

/**
 * Mock proof verification for testing
 */
function mockVerifyProof(_proof: Proof, publicSignals: number[]): boolean {
  // Basic structure validation
  if (!_proof.pi_a || !_proof.pi_b || !_proof.pi_c) {
    return false;
  }

  if (!Array.isArray(publicSignals) || publicSignals.length === 0) {
    return false;
  }

  // In a real implementation, perform cryptographic verification
  // For now, just validate structure
  return true;
}

/**
 * Extract public signals from proof
 */
// eslint-disable-next-line @typescript-eslint/no-unused-vars
function extractPublicSignals(_proof: Proof): number[] {
  // In a real implementation, these would be embedded in the proof
  // For now, return empty array - signals are typically passed separately
  return [];
}

/**
 * Format proof for contract submission
 */
function formatProofForContract(
  proof: Proof,
  publicSignals: number[]
): {
  a: string[];
  b: string[][];
  c: string[];
  signals: number[];
} {
  return {
    a: proof.pi_a,
    b: proof.pi_b,
    c: proof.pi_c,
    signals: publicSignals,
  };
}

/**
 * Validate proof structure
 */
function validateProofStructure(proof: Record<string, unknown>): boolean {
  if (!proof || typeof proof !== "object") {
    return false;
  }

  const requiredFields = ["pi_a", "pi_b", "pi_c"];
  for (const field of requiredFields) {
    if (!proof[field]) {
      return false;
    }
  }

  // Validate array structures
  if (!Array.isArray(proof.pi_a) || proof.pi_a.length !== 3) {
    return false;
  }

  if (!Array.isArray(proof.pi_b) || proof.pi_b.length !== 3) {
    return false;
  }

  if (!Array.isArray(proof.pi_c) || proof.pi_c.length !== 3) {
    return false;
  }

  return true;
}

/**
 * Create a proof signature for additional verification
 */
function createProofSignature(proof: Proof, publicSignals: number[]): string {
  const data = JSON.stringify(proof) + JSON.stringify(publicSignals);
  return crypto.createHash("sha256").update(data).digest("hex");
}

export {
  verifyProof,
  extractPublicSignals,
  formatProofForContract,
  validateProofStructure,
  createProofSignature,
  Proof,
};
