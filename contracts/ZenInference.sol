// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title ZenInference
 * @dev Main contract for managing confidential inference verification
 */

interface IProofVerifier {
    function verifyProof(
        uint256[2] calldata a,
        uint256[2][2] calldata b,
        uint256[2] calldata c,
        uint256[] calldata input
    ) external view returns (bool);
}

contract ZenInference {
    // Constants
    uint256 public constant PROOF_EXPIRY = 1 days;
    uint256 public constant MAX_INFERENCE_AGE = 7 days;

    // Events
    event InferenceRequested(
        bytes32 indexed requestId,
        address indexed requester,
        uint256 timestamp
    );

    event InferenceVerified(
        bytes32 indexed requestId,
        address indexed validator,
        bool proofValid,
        uint256 timestamp
    );

    event ProofSubmitted(
        bytes32 indexed requestId,
        bytes32 proofHash,
        uint256 timestamp
    );

    // Structures
    struct InferenceRequest {
        address requester;
        bytes32 inputHash;
        uint256 timestamp;
        bool verified;
        address verifier;
    }

    struct InferenceProof {
        bytes32 proofHash;
        bytes attestation;
        uint256 timestamp;
        bool isValid;
    }

    // State variables
    mapping(bytes32 => InferenceRequest) public requests;
    mapping(bytes32 => InferenceProof) public proofs;
    mapping(bytes32 => uint256[]) public proofSignals;

    address public proofVerifier;
    address public admin;

    uint256 public requestCounter;
    bytes32[] public requestIds;

    // Modifiers
    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can call this");
        _;
    }

    modifier onlyValidRequest(bytes32 requestId) {
        require(requests[requestId].requester != address(0), "Invalid request");
        require(
            block.timestamp - requests[requestId].timestamp <= MAX_INFERENCE_AGE,
            "Request expired"
        );
        _;
    }

    // Constructor
    constructor(address _proofVerifier) {
        admin = msg.sender;
        proofVerifier = _proofVerifier;
        requestCounter = 0;
    }

    /**
     * @dev Request a confidential inference
     * @param inputHash Hash of the encrypted input
     */
    function requestInference(bytes32 inputHash) external returns (bytes32) {
        bytes32 requestId = keccak256(
            abi.encodePacked(msg.sender, inputHash, block.timestamp, requestCounter)
        );

        requests[requestId] = InferenceRequest({
            requester: msg.sender,
            inputHash: inputHash,
            timestamp: block.timestamp,
            verified: false,
            verifier: address(0)
        });

        requestIds.push(requestId);
        requestCounter++;

        emit InferenceRequested(requestId, msg.sender, block.timestamp);
        return requestId;
    }

    /**
     * @dev Submit a zero-knowledge proof for an inference result
     * @param requestId The request ID
     * @param proofHash Hash of the proof
     * @param attestation Enclave attestation
     */
    function submitProof(
        bytes32 requestId,
        bytes32 proofHash,
        bytes calldata attestation
    ) external onlyValidRequest(requestId) {
        require(proofs[requestId].proofHash == bytes32(0), "Proof already submitted");

        proofs[requestId] = InferenceProof({
            proofHash: proofHash,
            attestation: attestation,
            timestamp: block.timestamp,
            isValid: false
        });

        emit ProofSubmitted(requestId, proofHash, block.timestamp);
    }

    /**
     * @dev Verify a proof for an inference result
     * @param requestId The request ID
     * @param a First component of proof
     * @param b Second component of proof
     * @param c Third component of proof
     * @param input Public input signals
     */
    function verifyInference(
        bytes32 requestId,
        uint256[2] calldata a,
        uint256[2][2] calldata b,
        uint256[2] calldata c,
        uint256[] calldata input
    ) external onlyValidRequest(requestId) returns (bool) {
        require(proofs[requestId].proofHash != bytes32(0), "No proof submitted");
        require(!requests[requestId].verified, "Already verified");

        // Verify the proof
        bool proofValid = IProofVerifier(proofVerifier).verifyProof(a, b, c, input);

        // Update state
        requests[requestId].verified = proofValid;
        requests[requestId].verifier = msg.sender;
        proofs[requestId].isValid = proofValid;
        proofSignals[requestId] = input;

        emit InferenceVerified(requestId, msg.sender, proofValid, block.timestamp);

        return proofValid;
    }

    /**
     * @dev Get inference request details
     */
    function getRequest(bytes32 requestId)
        external
        view
        returns (InferenceRequest memory)
    {
        return requests[requestId];
    }

    /**
     * @dev Get proof details
     */
    function getProof(bytes32 requestId)
        external
        view
        returns (InferenceProof memory)
    {
        return proofs[requestId];
    }

    /**
     * @dev Get public signals for a proof
     */
    function getProofSignals(bytes32 requestId)
        external
        view
        returns (uint256[] memory)
    {
        return proofSignals[requestId];
    }

    /**
     * @dev Update proof verifier address
     */
    function setProofVerifier(address _proofVerifier) external onlyAdmin {
        proofVerifier = _proofVerifier;
    }

    /**
     * @dev Get total number of inference requests
     */
    function getRequestCount() external view returns (uint256) {
        return requestIds.length;
    }

    /**
     * @dev Check if a request is verified
     */
    function isVerified(bytes32 requestId) external view returns (bool) {
        return requests[requestId].verified;
    }
}
