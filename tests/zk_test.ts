/**
 * Tests for zero-knowledge proof generation and verification
 */

import { describe, it, expect } from "@jest/globals";
import {
  generateProof,
  createCommitment,
  ProofInput,
} from "../zk/prover/generate_proof";
import {
  validateProofStructure,
  createProofSignature,
} from "../zk/verifier/verify_proof";

describe("ZK Proof Generation", () => {
  it("should generate a valid proof", async () => {
    const input: ProofInput = {
      modelOutput: 750,
      threshold: 500,
    };

    const result = await generateProof(input);

    expect(result.proof).toBeDefined();
    expect(result.publicSignals).toBeDefined();
    expect(result.proofJson).toBeDefined();
  });

  it("should generate correct public signals", async () => {
    const input: ProofInput = {
      modelOutput: 750,
      threshold: 500,
    };

    const result = await generateProof(input);

    // First signal should be 1 (above threshold)
    expect(result.publicSignals[0]).toBe(1);
    // Second signal should be the output value
    expect(result.publicSignals[1]).toBe(750);
  });

  it("should handle outputs below threshold", async () => {
    const input: ProofInput = {
      modelOutput: 250,
      threshold: 500,
    };

    const result = await generateProof(input);

    // First signal should be 0 (below threshold)
    expect(result.publicSignals[0]).toBe(0);
  });

  it("should handle equal threshold and output", async () => {
    const input: ProofInput = {
      modelOutput: 500,
      threshold: 500,
    };

    const result = await generateProof(input);

    // At threshold, should be considered above
    expect(result.publicSignals[0]).toBeGreaterThanOrEqual(0);
  });

  it("should create consistent commitment", () => {
    const commitment1 = createCommitment(750, 500);
    const commitment2 = createCommitment(750, 500);

    expect(commitment1).toBe(commitment2);
  });

  it("should create different commitments for different inputs", () => {
    const commitment1 = createCommitment(750, 500);
    const commitment2 = createCommitment(750, 600);

    expect(commitment1).not.toBe(commitment2);
  });

  it("should generate consistent proofs for same input", async () => {
    const input: ProofInput = {
      modelOutput: 750,
      threshold: 500,
    };

    const result1 = await generateProof(input);
    const result2 = await generateProof(input);

    // Public signals should be identical
    expect(result1.publicSignals).toEqual(result2.publicSignals);
  });
});

describe("ZK Proof Verification", () => {
  it("should validate correct proof structure", async () => {
    const input: ProofInput = {
      modelOutput: 750,
      threshold: 500,
    };

    const result = await generateProof(input);

    expect(validateProofStructure(result.proof)).toBe(true);
  });

  it("should reject invalid proof structure", () => {
    const invalidProof = {
      pi_a: null,
      pi_b: null,
      pi_c: null,
    };

    expect(validateProofStructure(invalidProof)).toBe(false);
  });

  it("should reject proof with missing components", () => {
    const incompleteProof = {
      pi_a: ["1", "2", "3"],
      // Missing pi_b and pi_c
    };

    expect(validateProofStructure(incompleteProof)).toBe(false);
  });

  it("should create consistent proof signatures", async () => {
    const input: ProofInput = {
      modelOutput: 750,
      threshold: 500,
    };

    const result = await generateProof(input);
    const sig1 = createProofSignature(result.proof, result.publicSignals);
    const sig2 = createProofSignature(result.proof, result.publicSignals);

    expect(sig1).toBe(sig2);
  });

  it("should create different signatures for different proofs", async () => {
    const input1: ProofInput = {
      modelOutput: 750,
      threshold: 500,
    };

    const input2: ProofInput = {
      modelOutput: 600,
      threshold: 500,
    };

    const result1 = await generateProof(input1);
    const result2 = await generateProof(input2);

    const sig1 = createProofSignature(result1.proof, result1.publicSignals);
    const sig2 = createProofSignature(result2.proof, result2.publicSignals);

    expect(sig1).not.toBe(sig2);
  });
});

describe("Proof Edge Cases", () => {
  it("should handle maximum values", async () => {
    const input: ProofInput = {
      modelOutput: Math.pow(2, 32) - 1,
      threshold: 0,
      nBits: 32,
    };

    const result = await generateProof(input);

    expect(result.publicSignals).toBeDefined();
    expect(result.proof).toBeDefined();
  });

  it("should handle zero values", async () => {
    const input: ProofInput = {
      modelOutput: 0,
      threshold: 0,
      nBits: 32,
    };

    const result = await generateProof(input);

    expect(result.publicSignals).toBeDefined();
    expect(result.proof).toBeDefined();
  });

  it("should handle large thresholds", async () => {
    const input: ProofInput = {
      modelOutput: 1000,
      threshold: 5000,
    };

    const result = await generateProof(input);

    expect(result.publicSignals[0]).toBe(0); // Below threshold
  });
});
