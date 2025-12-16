// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title ZenSlashing
 * @dev Slashing contract for penalizing malicious validators
 */

interface IZenStaking {
    function getStake(address validator) external view returns (uint256);
    function isActiveValidator(address validator) external view returns (bool);
}

contract ZenSlashing {
    // Constants
    uint256 public constant MINOR_SLASH_PERCENT = 5; // 5%
    uint256 public constant MAJOR_SLASH_PERCENT = 50; // 50%
    uint256 public constant SLASH_COOLDOWN = 1 days;

    // Enums
    enum SlashType {
        MINOR,
        MAJOR,
        CRITICAL
    }

    // Events
    event SlashInitiated(
        bytes32 indexed slashId,
        address indexed validator,
        SlashType slashType,
        string reason,
        uint256 timestamp
    );

    event SlashExecuted(
        bytes32 indexed slashId,
        address indexed validator,
        uint256 slashAmount,
        uint256 timestamp
    );

    event SlashDisputed(
        bytes32 indexed slashId,
        address indexed disputer,
        uint256 timestamp
    );

    event DisputeResolved(
        bytes32 indexed slashId,
        bool slashConfirmed,
        uint256 timestamp
    );

    // Structures
    struct SlashProposal {
        address validator;
        SlashType slashType;
        uint256 slashAmount;
        string reason;
        uint256 timestamp;
        bool executed;
        bool disputed;
        uint256 disputeDeadline;
    }

    struct SlashEvent {
        address validator;
        uint256 amount;
        SlashType slashType;
        uint256 timestamp;
        string reason;
    }

    // State variables
    IZenStaking public zenStaking;
    address public admin;
    address public arbiter; // Dispute resolution authority

    mapping(bytes32 => SlashProposal) public slashProposals;
    mapping(address => SlashEvent[]) public slashHistory;
    mapping(address => uint256) public lastSlashTime;

    bytes32[] public slashIds;
    uint256 public totalSlashAmount;

    // Constructor
    constructor(address _zenStaking, address _arbiter) {
        admin = msg.sender;
        zenStaking = IZenStaking(_zenStaking);
        arbiter = _arbiter;
        totalSlashAmount = 0;
    }

    /**
     * @dev Propose slashing a validator
     * @param validator Address of validator to slash
     * @param slashType Type of slash (MINOR, MAJOR, CRITICAL)
     * @param reason Reason for slashing
     */
    function proposeSlash(
        address validator,
        SlashType slashType,
        string calldata reason
    ) external onlyAdmin returns (bytes32) {
        require(zenStaking.isActiveValidator(validator), "Invalid validator");
        require(
            block.timestamp >= lastSlashTime[validator] + SLASH_COOLDOWN,
            "Cooldown not passed"
        );

        bytes32 slashId = keccak256(
            abi.encodePacked(validator, slashType, block.timestamp)
        );

        uint256 slashAmount = calculateSlashAmount(validator, slashType);

        slashProposals[slashId] = SlashProposal({
            validator: validator,
            slashType: slashType,
            slashAmount: slashAmount,
            reason: reason,
            timestamp: block.timestamp,
            executed: false,
            disputed: false,
            disputeDeadline: block.timestamp + 2 days
        });

        slashIds.push(slashId);

        emit SlashInitiated(slashId, validator, slashType, reason, block.timestamp);

        return slashId;
    }

    /**
     * @dev Execute a proposed slash
     * @param slashId ID of the slash proposal
     */
    function executeSlash(bytes32 slashId) external onlyAdmin {
        SlashProposal storage proposal = slashProposals[slashId];

        require(!proposal.executed, "Already executed");
        require(!proposal.disputed, "Dispute in progress");
        require(
            block.timestamp >= proposal.disputeDeadline,
            "Dispute period not ended"
        );

        proposal.executed = true;
        lastSlashTime[proposal.validator] = block.timestamp;
        totalSlashAmount += proposal.slashAmount;

        slashHistory[proposal.validator].push(
            SlashEvent({
                validator: proposal.validator,
                amount: proposal.slashAmount,
                slashType: proposal.slashType,
                timestamp: block.timestamp,
                reason: proposal.reason
            })
        );

        emit SlashExecuted(slashId, proposal.validator, proposal.slashAmount, block.timestamp);
    }

    /**
     * @dev Dispute a slash proposal
     * @param slashId ID of the slash proposal
     */
    function disputeSlash(bytes32 slashId) external {
        SlashProposal storage proposal = slashProposals[slashId];

        require(!proposal.executed, "Already executed");
        require(!proposal.disputed, "Already disputed");
        require(block.timestamp <= proposal.disputeDeadline, "Dispute period ended");

        proposal.disputed = true;

        emit SlashDisputed(slashId, msg.sender, block.timestamp);
    }

    /**
     * @dev Resolve a disputed slash (arbiter only)
     * @param slashId ID of the slash proposal
     * @param shouldSlash Whether to proceed with slashing
     */
    function resolveDispute(bytes32 slashId, bool shouldSlash) external onlyArbiter {
        SlashProposal storage proposal = slashProposals[slashId];

        require(proposal.disputed, "Not disputed");
        require(!proposal.executed, "Already executed");

        if (shouldSlash) {
            proposal.disputed = false;
            // Can now execute
        } else {
            // Cancel the slash
            proposal.executed = true; // Mark as executed but don't apply slash
        }

        emit DisputeResolved(slashId, shouldSlash, block.timestamp);
    }

    /**
     * @dev Calculate slash amount based on type
     */
    function calculateSlashAmount(address validator, SlashType slashType)
        internal
        view
        returns (uint256)
    {
        uint256 stake = zenStaking.getStake(validator);

        if (slashType == SlashType.MINOR) {
            return (stake * MINOR_SLASH_PERCENT) / 100;
        } else if (slashType == SlashType.MAJOR) {
            return (stake * MAJOR_SLASH_PERCENT) / 100;
        } else {
            // CRITICAL - slash entire stake
            return stake;
        }
    }

    /**
     * @dev Get slash history for a validator
     */
    function getSlashHistory(address validator)
        external
        view
        returns (SlashEvent[] memory)
    {
        return slashHistory[validator];
    }

    /**
     * @dev Get number of slashes for a validator
     */
    function getSlashCount(address validator) external view returns (uint256) {
        return slashHistory[validator].length;
    }

    /**
     * @dev Get slash proposal details
     */
    function getSlashProposal(bytes32 slashId)
        external
        view
        returns (SlashProposal memory)
    {
        return slashProposals[slashId];
    }

    // Modifiers
    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin");
        _;
    }

    modifier onlyArbiter() {
        require(msg.sender == arbiter, "Only arbiter");
        _;
    }
}
