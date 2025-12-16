# ZEN Token Economics

## Overview

The ZEN token is the native utility token of the Enclave AI Confidential Inference network. It powers validator participation, enables governance, and incentivizes honest behavior.

## Token Supply

- **Total Supply**: 1,000,000 ZEN
- **Decimal Places**: 18
- **Token Standard**: ERC-20 (Ethereum)

## Token Use Cases

### 1. Validator Staking

**Purpose**: Secure the network by requiring validators to stake capital

**Mechanics**:
- Minimum stake: 100 ZEN
- Validators earn 5% annual reward on staked amount
- Slashing reduces stake for malicious behavior
- Unstaking requires 7-day delay

**Economic Incentive**:
```
Annual Reward = Stake × 0.05
Daily Reward = (Stake × 0.05) / 365
```

### 2. Request Fees

**Purpose**: Compensate validators for inference processing

**Fee Structure**:
- Base fee: 0.1 ZEN per inference
- Priority fee: 1-10 ZEN for expedited processing
- Volume discounts: Available for high-volume users

**Fee Distribution**:
```
Total Fee = Base + Priority
Validator Share = 70%
Protocol = 30%
```

### 3. Governance

**Purpose**: Enable token holders to participate in protocol governance

**Rights**:
- Propose protocol upgrades
- Vote on slashing parameters
- Elect security council
- Approve new TEE providers

**Voting Weight**: 1 ZEN = 1 Vote

### 4. Insurance Pool

**Purpose**: Protect users against validator misbehavior

**Mechanism**:
- Protocol allocates 30% of fees to insurance
- Victims of slashing receive compensation
- Minimum coverage: 95% of inference cost

## Token Economics Models

### Validator Rewards

```
┌──────────────────────────────────────┐
│      Validator Economics             │
├──────────────────────────────────────┤
│ Annual ROI:          5.0%             │
│ Slashing Risk:       2-50% of stake   │
│ Net Expected Return: 3-5% annually    │
└──────────────────────────────────────┘
```

### Fee Economics

```
Request Flow:
  User pays base fee → Validator processes → Validator earns 70%
                                         → Protocol earns 30%

Example:
  Base fee: 0.1 ZEN
  Validator earnings: 0.07 ZEN
  Protocol earnings: 0.03 ZEN
  (Plus priority fee if applicable)
```

## Staking Mechanics

### Staking Process

1. **Approval Phase**
   ```solidity
   zenToken.approve(stakingContract, amount)
   ```

2. **Staking**
   ```solidity
   staking.stake(amount)  // amount >= 100 ZEN
   ```

3. **Active Participation**
   - Stake recorded at current timestamp
   - Rewards accrue daily
   - Validator performs inference operations

4. **Unstaking Request**
   ```solidity
   staking.requestUnstake(amount)
   ```

5. **Unstaking Delay**
   - 7-day cooldown period begins
   - Stake remains locked
   - Slashing still possible

6. **Execute Unstake**
   ```solidity
   staking.executeUnstake()  // After 7 days
   ```

### Reward Calculation

```
Pending Rewards = (StakeAmount × AnnualRate / 365) × Days Staked
Daily Rewards = (StakeAmount × 0.05) / 365

Example:
  Stake: 100 ZEN
  Daily reward: (100 × 0.05) / 365 = 0.0137 ZEN/day
  Annual reward: 5 ZEN
  30-day reward: 0.41 ZEN
```

## Slashing Mechanics

### Slashing Types

#### Minor Slash (5% penalty)
- Invalid attestation
- Missed inference deadlines
- Penalty: 5% of stake

#### Major Slash (50% penalty)
- Submitting false proofs
- Collusion detected
- Penalty: 50% of stake

#### Critical Slash (100% penalty)
- Enclave compromise
- Consensus manipulation
- Penalty: Entire stake

### Slashing Example

```
Validator A with 100 ZEN stake
Behavior: Submits invalid proof (Major slash)

Slashed Amount = 100 × 0.50 = 50 ZEN
Remaining Stake = 50 ZEN
Insurance Payment to User = 50 ZEN (from pool)
Validator A Status: Still active (50 ZEN remaining > 100 minimum)
Wait: No, minimum is 100 ZEN, so validator is removed
```

## Token Distribution

### Initial Distribution

```
┌─────────────────────────────────┐
│  Token Distribution             │
├─────────────────────────────────┤
│ Team:                  150,000   │
│ Early Investors:       200,000   │
│ Community Rewards:     300,000   │
│ Validator Incentives:  200,000   │
│ Protocol Reserve:      150,000   │
│ Total:               1,000,000   │
└─────────────────────────────────┘
```

### Vesting Schedules

**Team** (150,000 ZEN):
- 2-year vest, 6-month cliff
- Monthly releases after cliff

**Early Investors** (200,000 ZEN):
- 1-year vest, immediate unlock
- Monthly releases

**Community** (300,000 ZEN):
- Earned through staking and participation
- No lockup period

**Validators** (200,000 ZEN):
- Earned through infrastructure provision
- Tiered based on participation

## Economic Incentives

### For Validators

**Positive Incentives**:
- 5% annual staking rewards
- 70% of inference fees
- Governance participation rights
- Reputation benefits

**Negative Incentives**:
- Slashing for misbehavior
- Removal for insufficient stake
- Reputation damage
- Protocol restrictions

### For Users

**Positive Incentives**:
- Low inference costs (0.1 ZEN base)
- Insurance protection
- Speed improvements with priority fees
- Volume discounts for high usage

**Negative Incentives**:
- Proof-of-work for DoS prevention
- Reputation penalties for abuse
- Rate limiting
- Account suspension

## Price Dynamics

### Supply Growth

```
Year 1: Validator rewards = 200,000 × 0.05 = 10,000 ZEN
Year 2: Validator rewards = 210,000 × 0.05 = 10,500 ZEN
(Assuming validator pool grows)
```

### Demand Drivers

1. **Growing inference usage** → Increased fees → Higher demand
2. **Validator network growth** → More staking → Higher demand
3. **Protocol development** → Better incentives → Increased participation

### Equilibrium

Expected equilibrium price:
- Validator APY = 5% target
- Price discovery through market forces
- Organic growth as utility increases

## Governance

### Voting Mechanism

```
Proposal Submission:
  - Requires 10,000 ZEN locked
  - Community review period: 7 days
  - Voting period: 7 days
  
Vote Calculation:
  - 1 ZEN = 1 Vote
  - Quorum: 30% of total ZEN
  - Approval: 50% + 1 votes needed
```

### Governance Parameters

Modifiable via governance:
- Slashing percentages
- Minimum stake amounts
- Annual reward rates
- Fee structures
- Unstake delay period

## Risk Management

### Reserve Fund

- 30% of protocol fees allocated to reserve
- Used for:
  - Insurance payouts
  - Emergency protocol adjustments
  - Technical upgrades
  - Community grants

### Slashing Fund

- Accumulated slashed tokens
- Used to:
  - Compensate wronged parties
  - Fund security improvements
  - Support network participants

## Future Developments

### Planned Enhancements

1. **Tier-based Staking** (Q2)
   - Increased rewards for larger stakes
   - Extended lockup periods
   - Additional governance rights

2. **Cross-chain Bridging** (Q3)
   - Support for other blockchains
   - Wrapped ZEN tokens
   - Multi-chain governance

3. **Delegation Staking** (Q4)
   - Users can delegate voting to validators
   - Passive income for delegators
   - Reduced minimum for delegated stake

4. **Advanced Governance** (2025)
   - Quadratic voting
   - Liquid democracy
   - Multi-signature mechanisms
