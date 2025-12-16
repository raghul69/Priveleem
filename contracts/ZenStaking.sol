// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title ZenStaking
 * @dev Staking contract for validator participation and rewards
 */

interface IERC20 {
    function transfer(address recipient, uint256 amount) external returns (bool);
    function transferFrom(address sender, address recipient, uint256 amount)
        external
        returns (bool);
    function balanceOf(address account) external view returns (uint256);
    function approve(address spender, uint256 amount) external returns (bool);
}

contract ZenStaking {
    // Constants
    uint256 public constant MINIMUM_STAKE = 100 ether;
    uint256 public constant UNSTAKE_DELAY = 7 days;
    uint256 public constant REWARD_RATE = 5; // 5% annual reward

    // Events
    event Staked(address indexed validator, uint256 amount);
    event UnstakeRequested(address indexed validator, uint256 amount);
    event Unstaked(address indexed validator, uint256 amount);
    event RewardClaimed(address indexed validator, uint256 amount);

    // Structures
    struct ValidatorStake {
        uint256 amount;
        uint256 stakedAt;
        bool active;
    }

    struct UnstakeRequest {
        uint256 amount;
        uint256 requestedAt;
        bool executed;
    }

    // State variables
    IERC20 public stakingToken;
    address public admin;

    mapping(address => ValidatorStake) public stakes;
    mapping(address => UnstakeRequest) public unstakeRequests;
    mapping(address => uint256) public rewards;

    uint256 public totalStaked;
    address[] public validators;
    mapping(address => bool) public isValidator;

    // Constructor
    constructor(address _stakingToken) {
        admin = msg.sender;
        stakingToken = IERC20(_stakingToken);
        totalStaked = 0;
    }

    /**
     * @dev Stake tokens as a validator
     * @param amount Amount of tokens to stake
     */
    function stake(uint256 amount) external {
        require(amount >= MINIMUM_STAKE, "Stake below minimum");
        require(
            stakingToken.transferFrom(msg.sender, address(this), amount),
            "Token transfer failed"
        );

        if (!isValidator[msg.sender]) {
            validators.push(msg.sender);
            isValidator[msg.sender] = true;
        }

        stakes[msg.sender].amount += amount;
        stakes[msg.sender].stakedAt = block.timestamp;
        stakes[msg.sender].active = true;
        totalStaked += amount;

        emit Staked(msg.sender, amount);
    }

    /**
     * @dev Request to unstake tokens
     * @param amount Amount of tokens to unstake
     */
    function requestUnstake(uint256 amount) external {
        require(stakes[msg.sender].amount >= amount, "Insufficient stake");

        unstakeRequests[msg.sender] = UnstakeRequest({
            amount: amount,
            requestedAt: block.timestamp,
            executed: false
        });

        emit UnstakeRequested(msg.sender, amount);
    }

    /**
     * @dev Execute unstaking after delay period
     */
    function executeUnstake() external {
        UnstakeRequest memory request = unstakeRequests[msg.sender];
        require(request.amount > 0, "No unstake request");
        require(!request.executed, "Already executed");
        require(
            block.timestamp >= request.requestedAt + UNSTAKE_DELAY,
            "Delay period not passed"
        );

        require(
            stakingToken.transfer(msg.sender, request.amount),
            "Token transfer failed"
        );

        stakes[msg.sender].amount -= request.amount;
        totalStaked -= request.amount;
        unstakeRequests[msg.sender].executed = true;

        if (stakes[msg.sender].amount == 0) {
            stakes[msg.sender].active = false;
        }

        emit Unstaked(msg.sender, request.amount);
    }

    /**
     * @dev Calculate pending rewards
     * @param validator Address of validator
     */
    function calculateRewards(address validator) public view returns (uint256) {
        ValidatorStake memory stake = stakes[validator];
        if (stake.amount == 0) return 0;

        uint256 stakingDuration = block.timestamp - stake.stakedAt;
        uint256 dailyReward = (stake.amount * REWARD_RATE) / 365 / 100;
        uint256 daysStaked = stakingDuration / 1 days;

        return dailyReward * daysStaked;
    }

    /**
     * @dev Claim accumulated rewards
     */
    function claimRewards() external {
        uint256 pending = calculateRewards(msg.sender);
        require(pending > 0, "No rewards available");

        stakes[msg.sender].stakedAt = block.timestamp;
        rewards[msg.sender] += pending;

        require(stakingToken.transfer(msg.sender, pending), "Reward transfer failed");

        emit RewardClaimed(msg.sender, pending);
    }

    /**
     * @dev Get validator stake
     */
    function getStake(address validator) external view returns (uint256) {
        return stakes[validator].amount;
    }

    /**
     * @dev Get validator status
     */
    function isActiveValidator(address validator) external view returns (bool) {
        return stakes[validator].active && stakes[validator].amount >= MINIMUM_STAKE;
    }

    /**
     * @dev Get total validators
     */
    function getValidatorCount() external view returns (uint256) {
        return validators.length;
    }

    /**
     * @dev Get all validators
     */
    function getValidators() external view returns (address[] memory) {
        return validators;
    }
}
