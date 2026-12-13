---
name: roblox-live-economy-sinks
description: Monitors live game economies, balances currency faucets and sinks, detects inflation, and implements mathematical dampening and non-destructive remediation without wiping player balances.
---

## When to Use

Apply this skill whenever you are designing, implementing, balancing, or debugging a persistent economy in a Roblox experience. Specifically, use this skill when:

- **Designing Currency Loops**: Establishing base earn rates (faucets) and consumption loops (sinks) for soft, hard, or event currencies before or during launch.
- **Inflation Detection & Alerting**: Detecting runaway currency accumulation where top-percentile player balances grow exponentially faster than baseline content costs.
- **Monetization Integration**: Structuring the exchange between paid platform mechanics (Game Passes and Developer Products) and in-game resources without destabilizing organic gameplay loops.
- **Offline Progress Implementation**: Calculating, storing, and clamping passive reward accumulation for returning players to prevent AFK and bot-driven devaluation.
- **Dynamic Balancing & Diminishing Returns**: Implementing soft caps, progressive tax brackets, exponential sink scaling, or reduced faucet efficiency as balances exceed target thresholds.
- **Live Incident Recovery**: Repairing an over-inflated, exploited, or misbalanced economy without executing a balance or DataStore wipe.

---

## Core Principles

### 1. The Macroeconomic Balance Equation
Every live virtual economy is governed by the conservation of liquidity:

$$\Delta B = \sum Faucets - \sum Sinks$$

Where:
- $\Delta B$ is the net change in circulating currency within a fixed observation window (e.g., 24 hours).
- $Faucets$ are all system-generated currency injections (quest completions, mob drops, passive generation, developer product conversions, level-up milestones).
- $Sinks$ are all system-destroying currency removals (gear repairs, consumable purchases, crafting fees, progression upgrade costs, listing taxes, vanity cosmetics). Player-to-player trading without a tax is **not** a sink; it is pure velocity.

To maintain economic stability across months of live operations:
- **Target Sink-to-Faucet Ratio ($R_{sf}$)**:
  $$R_{sf} = \frac{\sum Sinks}{\sum Faucets}$$
  - **Healthy Target**: $0.85 \le R_{sf} \le 0.95$. A slight net positive inflow accommodates a growing player base and organic progression.
  - **Hyperinflation Risk**: $R_{sf} < 0.70$. Currency enters the world 30%+ faster than it can be destroyed. Prices in open markets inflate, mid-game content becomes trivial, and player retention decays.
  - **Deflationary Stagnation**: $R_{sf} > 1.05$. The economy extracts more currency than it injects. Casual and mid-core players experience resource starvation, progression friction spikes, and churn increases.

### 2. Velocity, Liquidity, and Percentile Distribution
Tracking mean (average) player balance is actively misleading. Live game economies follow extreme Pareto distributions (power laws) where the top 1% to 5% of players hold 70% to 90% of all liquid currency.

Track the distribution across cohorts:
- **$P_{10}$ to $P_{25}$ (Early / Casual)**: Focus on liquidity preservation. Sinks must be negligible to prevent early churn.
- **$P_{50}$ (Median Core Player)**: Balance baseline content pacing around this group. Median earn-to-sink ratio should sit precisely at $0.90$.
- **$P_{90}$ to $P_{99}$ (Hardcore / Whales / Bot-adjacent)**: The source of macroeconomic pressure. Sinks targeting this bracket must be non-mandatory, prestige-driven, or exponentially scaling.

```
PERCENTILE   TARGET SINK RATIO   TYPICAL BALANCE PROFILE   PRIMARY SYSTEM ROLE
P10 - P25    0.20 - 0.40         Near Zero / Hand-to-Mouth Progression Onboarding
P25 - P75    0.75 - 0.85         Controlled Accumulation   Core Content Loop
P75 - P90    0.90 - 0.98         Buffer Accumulation       Endgame Preparation
P90 - P99+   1.00 - 1.15+        Structural Surplus        Prestige / Infinite Sinks
```

### 3. Price Anchoring: Soft vs. Hard vs. Real-World Currency
Players form mental anchors based on conversion costs:
- **Developer Products (Consumable / Repeatable)**: Processed exclusively through `MarketplaceService.ProcessReceipt`. These inject soft currency or immediate resources in exchange for Robux. Set the soft-currency-to-Robux ratio high enough to feel rewarding, but gate product purchases behind progressive cooldowns or tiered bundles to prevent instantaneous hyper-liquidity injection.
- **Game Passes (Permanent Ownership)**: Checked via `MarketplaceService.UserOwnsGamePassAsync`. Game passes must **never** award raw liquid currency directly on purchase. Instead, award static perks, capacity multipliers, or quality-of-life bonuses. If a Game Pass provides a permanent faucet multiplier (e.g., "2x Coins"), all endgame sinks for that player profile must feature compensatory scalar sinks (such as mastery tiers or vanity sinks).

### 4. Capped Offline Progress (Anti-Bot & Anti-Inflation Shield)
Uncapped offline progression is the leading cause of catastrophic economic collapse in live Roblox experiences. Autonomous farming, alternate accounts, and multi-client scripts generate infinite supply without server engagement.

**Mandatory Invariants for Offline Earnings**:
1. **Time Clamp**: Cap accumulated offline time at a strict ceiling: **4 hours maximum** (240 minutes).
2. **Efficiency Penalty**: Apply a **50% yield reduction** compared to active play. If active play generates 100 coins/minute, offline play must not exceed 50 coins/minute.
3. **Claim Throttling**: Claiming offline earnings requires an active server session, explicit client interaction (button press), and a server-side timestamp verification against persistent storage (`os.time()`).

### 5. The Golden Rule of Live Remediation: Never Wipe Balances
Executing a global balance or DataStore wipe permanently destroys player trust, breaks retention cohorts, and triggers mass review-bombing and community churn. When an exploit, bug, or miscalculation floods the economy with trillions of units of currency:

- **Do Not**: Clear player balance keys in DataStores.
- **Do Not**: Uniformly slash all player wallets by an arbitrary percentage (punishes innocent players who earned currency legitimately).
- **Do**: Introduce aspirational, prestige-based high-order sinks (e.g., cosmetic titles, seasonal badges, clan contributions, infinite visual tiering).
- **Do**: Transition the broken currency into an "Archive/Legacy" tier and introduce a seasonal, parallel soft currency for all upcoming progression.
- **Do**: Implement server-side soft caps and logarithmic diminishing returns on high-balance accounts.

---

## Workflow

### Step 1: Inflow/Outflow Topology Mapping
Map every single source of currency entry and exit before writing persistence code.

```
FAUCETS (Inflows)                                    SINKS (Outflows)
├── Active Combat (Kills, Bosses)                    ├── Core Progression (Upgrades, Unlocks)
├── Quest & Milestone Completion                     ├── Maintenance (Repairs, Fuel, Consumables)
├── Daily / Login Streak Rewards                     ├── Transaction Fees (Marketplace / Trade Tax)
├── Passive / Offline Generation [CAPPED]            ├── RNG Loops (Rolling / Enchanting / Rerolling)
└── Developer Products (Robux Injection)            └── Prestige Vanity (Titles, Auras, Leaderboard Sinks)
```

1. Assign an expected daily throughput per active player hour (e.g., 5,000 Coins/Hour active).
2. Assign mandatory progression sinks consuming 70% of throughput (e.g., 3,500 Coins/Hour).
3. Assign optional consumable/RNG sinks consuming 15% to 25% of throughput (e.g., 1,000 Coins/Hour).
4. Reserve 5% to 10% for baseline player accumulation buffer.

### Step 2: Telemetry Pipeline Setup
Instrument `AnalyticsService` and server logging to capture economy metrics in real time. Do not rely on guesswork; monitor these three essential telemetry points:
- `Economy:Faucet:Awarded` (currency, amount, sink_or_source_category, player_tier)
- `Economy:Sink:Consumed` (currency, amount, sink_or_source_category, player_tier)
- `Economy:Wallet:Snapshot` (logged on player leave: total_balance, playtime_seconds, lifetime_earned)

```
        CLIENT                      SERVER                     ROBLOX ENGINE
          │                           │                              │
          │   Request Sink Purchase   │                              │
          │──────────────────────────>│ Validate Wallet Balance      │
          │                           │ Deduct Balance Atomically    │
          │                           │                              │
          │                           │ AnalyticsService:            │
          │                           │   LogEconomyEvent()          │
          │                           │─────────────────────────────>│
          │      Confirm Purchase     │                              │
          │<──────────────────────────│                              │
```

### Step 3: Implement Diminishing Returns and Soft Caps
Apply mathematical dampening formulas when calculating faucet payouts for accounts holding balances beyond defined thresholds.

Instead of a hard ceiling that prevents earning (which feels punitive and leads to bug reports), use a logarithmic or rational decay curve:

$$EffectiveReward = BaseReward \times \frac{1}{1 + \left(\frac{CurrentBalance}{SoftCapThreshold}\right)^p}$$

Where:
- $SoftCapThreshold$ is the target wealth ceiling (e.g., 1,000,000 coins).
- $p$ is the decay power (typically $1.0 \le p \le 2.0$).
- As $CurrentBalance \to \infty$, $EffectiveReward \to 0$, naturally choking bot accumulation without abrupt cutoffs.

### Step 4: Configure Offline Accumulation Clamping
Calculate offline progress strictly on the server during session initialization.

1. Fetch `LastLogoutTimestamp` from the player's DataStore.
2. Calculate $Elapsed = os.time() - LastLogoutTimestamp$.
3. Clamp: $EffectiveSeconds = \min(Elapsed, 14400)$ (14,400 seconds = 4 hours).
4. Calculate yield: $OfflineCoins = EffectiveSeconds \times BaseRatePerSecond \times 0.50$.
5. Present the calculated claim to the user upon joining.

### Step 5: Live Inflation Audit & Remediation Execution
When telemetry flags a systemic inflation event ($R_{sf} < 0.70$ over 7 consecutive days, or $P_{99}$ balance expands by $>300\%$ without new content):

1. **Audit Logs**: Identify the rogue faucet (e.g., an over-tuned minigame, a duplicate-item exploit, or missing cooldown).
2. **Patch the Faucet Immediately**: Hotfix the reward formula or wrap it in a server-side remote gate.
3. **Deploy Non-Destructive Sinks**:
   - Release a limited-time community goal (e.g., "Donate 500M Global Gold to unlock Server-Wide 1.25x EXP Weekend").
   - Add exclusive vanity items (cosmetic auras, chat tags, housing trophies) priced precisely at the $P_{95}$ balance mark.
   - Introduce an irreversible "Prestige Reset" that converts high volumes of liquid soft currency into account-bound, non-transferable cosmetic tokens.

---

## Luau Patterns

### Pattern 1: Complete Economy Manager with Telemetry and Invariant Assertions
This server-side module enforces safe transactions, updates wallets atomically, prevents balance underflows, and dispatches real-time telemetry events via `AnalyticsService`.

```luau
--!strict
local AnalyticsService = game:GetService("AnalyticsService")
local Players = game:GetService("Players")

export type TransactionType = "Faucet" | "Sink"
export type CurrencyFlowReason = 
	| "MobKill"
	| "QuestReward"
	| "ShopPurchase"
	| "GearUpgrade"
	| "OfflineProgress"
	| "TradingTax"
	| "PrestigeSink"

export type WalletData = {
	Balance: number,
	LifetimeEarned: number,
	LifetimeSpent: number,
	LastUpdateTimestamp: number,
}

local EconomyManager = {}
EconomyManager.__index = EconomyManager

local wallets: { [Player]: WalletData } = {}

function EconomyManager.RegisterPlayer(player: Player, initialData: WalletData?)
	wallets[player] = initialData or {
		Balance = 0,
		LifetimeEarned = 0,
		LifetimeSpent = 0,
		LastUpdateTimestamp = os.time(),
	}
end

function EconomyManager.UnregisterPlayer(player: Player): WalletData?
	local data = wallets[player]
	wallets[player] = nil
	return data
end

function EconomyManager.GetBalance(player: Player): number
	local wallet = wallets[player]
	return wallet and wallet.Balance or 0
end

-- Awards currency (Faucet) with validation and telemetry
function EconomyManager.AwardCurrency(
	player: Player,
	amount: number,
	currencyType: string,
	reason: CurrencyFlowReason
): boolean
	if amount <= 0 then
		warn(string.format("[EconomyManager] Invalid faucet amount: %f for %s", amount, player.Name))
		return false
	end

	local wallet = wallets[player]
	if not wallet then
		warn(string.format("[EconomyManager] Attempted faucet on unregistered player: %s", player.Name))
		return false
	end

	wallet.Balance += amount
	wallet.LifetimeEarned += amount
	wallet.LastUpdateTimestamp = os.time()

	-- Telemetry logging
	task.spawn(function()
		pcall(function()
			AnalyticsService:LogEconomyEvent(
				player,
				Enum.AnalyticsEconomyFlowType.Sink, -- Faucet is source in engine terms
				currencyType,
				amount,
				wallet.Balance,
				Enum.AnalyticsEconomyTransactionType.Gameplay.Name,
				reason
			)
		end)
	end)

	return true
end

-- Deducts currency (Sink) with balance verification and telemetry
function EconomyManager.SpendCurrency(
	player: Player,
	cost: number,
	currencyType: string,
	reason: CurrencyFlowReason
): boolean
	if cost <= 0 then
		warn(string.format("[EconomyManager] Invalid sink cost: %f for %s", cost, player.Name))
		return false
	end

	local wallet = wallets[player]
	if not wallet then
		return false
	end

	if wallet.Balance < cost then
		return false -- Insufficient funds, strict failure
	end

	wallet.Balance -= cost
	wallet.LifetimeSpent += cost
	wallet.LastUpdateTimestamp = os.time()

	-- Telemetry logging
	task.spawn(function()
		pcall(function()
			AnalyticsService:LogEconomyEvent(
				player,
				Enum.AnalyticsEconomyFlowType.Sink,
				currencyType,
				cost,
				wallet.Balance,
				Enum.AnalyticsEconomyTransactionType.Gameplay.Name,
				reason
			)
		end)
	end)

	return true
end

return EconomyManager
```

### Pattern 2: Server-Side Offline Progress Resolver with Anti-Inflation Clamping
This module computes offline gains when a player rejoins, strictly enforcing the 4-hour time ceiling and 50% yield reduction, validated via DataStore timestamps.

```luau
--!strict
local Players = game:GetService("Players")

export type OfflineProfile = {
	LastLogoutUnix: number,
	BaseCoinRatePerMinute: number,
	PendingOfflineGold: number,
}

local OfflineCalculator = {}

local MAX_OFFLINE_SECONDS: number = 4 * 3600 -- Strict 4 Hour Ceiling
local OFFLINE_PENALTY_MULTIPLIER: number = 0.50 -- 50% of active gameplay rate

-- Resolves accumulated offline earnings safely
function OfflineCalculator.CalculatePendingReward(
	currentTimestamp: number,
	lastLogoutTimestamp: number,
	ratePerMinute: number
): (number, number)
	if lastLogoutTimestamp <= 0 or currentTimestamp <= lastLogoutTimestamp then
		return 0, 0
	end

	local rawElapsedSeconds = currentTimestamp - lastLogoutTimestamp
	local clampedElapsedSeconds = math.clamp(rawElapsedSeconds, 0, MAX_OFFLINE_SECONDS)
	local elapsedMinutes = clampedElapsedSeconds / 60

	local generatedCurrency = math.floor(elapsedMinutes * ratePerMinute * OFFLINE_PENALTY_MULTIPLIER)

	return generatedCurrency, clampedElapsedSeconds
end

-- Processes the claim, updating the timestamp to prevent double-claiming
function OfflineCalculator.ClaimReward(
	player: Player,
	profile: OfflineProfile,
	awardCallback: (Player, number) -> boolean
): (boolean, number)
	local now = os.time()
	local reward, secondsApplied = OfflineCalculator.CalculatePendingReward(
		now,
		profile.LastLogoutUnix,
		profile.BaseCoinRatePerMinute
	)

	if reward <= 0 then
		return false, 0
	end

	-- Advance timestamp immediately before external state mutation
	profile.LastLogoutUnix = now

	local success = awardCallback(player, reward)
	if not success then
		-- Revert timestamp on critical award failure
		profile.LastLogoutUnix = now - secondsApplied
		return false, 0
	end

	return true, reward
end

return OfflineCalculator
```

### Pattern 3: Soft-Cap Diminishing Returns & Escalating Sinks
This pattern provides mathematical scaling for both dampening rewards when player reserves are massive, and calculating non-linear sink pricing (exponential and polynomial) for endgame item sinks.

```luau
--!strict
local EconomyFormulas = {}

-- Applies a smooth rational decay curve to faucet payouts once a balance threshold is crossed
function EconomyFormulas.CalculateDampedReward(
	baseReward: number,
	currentBalance: number,
	softCapThreshold: number,
	steepnessPower: number?
): number
	if currentBalance <= softCapThreshold then
		return baseReward
	end

	local power = steepnessPower or 1.0
	local surplusRatio = (currentBalance - softCapThreshold) / softCapThreshold
	local dampeningFactor = 1 / (1 + math.pow(surplusRatio, power))

	-- Enforce a minimum floor (e.g., 5% of base reward) so progression never completely halts
	local minimumFloor = baseReward * 0.05
	local calculatedReward = baseReward * dampeningFactor

	return math.max(math.floor(calculatedReward), math.floor(minimumFloor))
end

-- Computes exponential sink cost for infinite sinks (e.g., prestige ranks, storage expansions)
-- Formula: BaseCost * (GrowthRate ^ CurrentTier)
function EconomyFormulas.GetExponentialSinkCost(
	baseCost: number,
	growthRate: number,
	currentTier: number
): number
	assert(growthRate > 1.0, "Growth rate must be greater than 1.0 for sinks")
	assert(currentTier >= 0, "Current tier cannot be negative")

	local cost = baseCost * math.pow(growthRate, currentTier)
	return math.floor(cost)
end

-- Computes tiered marketplace listing tax to prevent speculative hoards
-- Higher item prices face progressively steeper sink cuts
function EconomyFormulas.CalculateTransactionTax(price: number): number
	if price <= 100 then
		return math.ceil(price * 0.05) -- 5% base tax for entry items
	elseif price <= 1000 then
		return math.ceil(price * 0.10) -- 10% tax for mid tier
	elseif price <= 10000 then
		return math.ceil(price * 0.15) -- 15% tax for high tier
	else
		return math.ceil(price * 0.25) -- 25% luxury tax for extreme liquid transactions
	end
end

return EconomyFormulas
```

---

## Platform Pitfalls

### 1. Developer Product vs. Game Pass Confusion
Mixing up monetization primitives will permanently alter your game's economy:
- **Developer Products** are consumable and repeatable. They must be processed via `MarketplaceService.ProcessReceipt`. Crucially, `ProcessReceipt` must return `Enum.ProductPurchaseDecision.PurchaseGranted` **only after** the data persistence has completed or registered safely in session memory. Returning `PurchaseGranted` prematurely during a failed DataStore write loses the player's purchase; returning `NotProcessedYet` allows Roblox to retry safely.
- **Game Passes** are permanent, one-time purchases checked via `MarketplaceService.UserOwnsGamePassAsync`. Caching must be accounted for: `UserOwnsGamePassAsync` caches results within an engine session. If a user buys a game pass inside the game, listen to `MarketplaceService.PromptGamePassPurchaseFinished` to update in-memory perks rather than continually polling the cached engine check.

### 2. Client-Sided Time Exploitation (`tick()` vs `os.time()`)
Never calculate offline earnings or cooldown intervals using client timestamps or client-supplied elapsed time via RemoteEvents. Malicious actors modify client time or pass fake elapsed payloads (e.g., `remote:FireServer(999999999)`). 
- Always compute elapsed time on the server using `DateTime.now().UnixTimestamp` or `os.time()`.
- Store the server's Unix timestamp in the DataStore upon session teardown (`Players.PlayerRemoving`).

### 3. DataStore Concurrency & Desynchronization
When updating currency balances across servers (such as during inter-place teleports or simultaneous trading sessions), never use `DataStore:GetAsync()` followed by `DataStore:SetAsync()`.
- Doing so creates race conditions (read-modify-write hazard) that enable currency duplication exploits.
- Always use `DataStore:UpdateAsync()` to ensure atomic read-write operations with internal retries.
- Check and handle `DataStoreRequestType` rate limits: exceeding 60 + (numPlayers × 10) requests per minute triggers throttling, queuing transactions and generating artificial balance rollbacks.

### 4. Telemetry Flooding with `AnalyticsService`
`AnalyticsService:LogEconomyEvent` is strictly rate-limited by the Roblox platform. 
- Do not log an economy event for every single enemy kill or broken coin block if the frequency exceeds multiple calls per second per player.
- **Batch micro-transactions**: Aggregate rapid coin pickups into 30-second buffers or zone-completion sums before firing `LogEconomyEvent`. Reserve direct, un-batched telemetry calls for major sinks, purchases, quest payouts, and session closeout snapshots.

### 5. Flat Listing Fees in Player Trading Systems
Allowing players to set arbitrary trade prices without a scalable sink creates private shadow economies and real-world trading (RWT) networks.
- Always implement a non-refundable listing fee or completion tax deducted strictly from the recipient's gross proceeds.
- The tax must scale progressively with the transaction size (as demonstrated in Pattern 3) to naturally constrain hyper-inflated trades.

---

## Verification

### 1. Studio Mock: Offline Progress Boundary Verification
Execute the following verification script in the Roblox Studio Command Bar or as a standalone ServerScript to validate offline clamping under boundary conditions:

```luau
local OfflineCalculator = require(game:GetService("ServerScriptService").OfflineCalculator)

local function RunTest()
	local now = 1700000000
	local baseRate = 100 -- 100 coins per minute active

	-- Test Case 1: Normal offline (2 hours)
	local twoHoursAgo = now - (2 * 3600)
	local reward1, time1 = OfflineCalculator.CalculatePendingReward(now, twoHoursAgo, baseRate)
	assert(time1 == 7200, "Should use exact 2 hours")
	assert(reward1 == 6000, "2 hours * 60 min * 100 cpm * 0.50 = 6000")

	-- Test Case 2: Extreme offline (48 hours - exceeds 4-hour clamp)
	local twoDaysAgo = now - (48 * 3600)
	local reward2, time2 = OfflineCalculator.CalculatePendingReward(now, twoDaysAgo, baseRate)
	assert(time2 == 14400, "Should clamp strictly to 14400 seconds (4 hours)")
	assert(reward2 == 12000, "4 hours * 60 min * 100 cpm * 0.50 = 12000")

	-- Test Case 3: Future or corrupted timestamp
	local futureTime = now + 500
	local reward3, time3 = OfflineCalculator.CalculatePendingReward(now, futureTime, baseRate)
	assert(reward3 == 0 and time3 == 0, "Corrupted/Future time must yield 0")

	print("✅ Offline Progress Clamping Logic Verified Successfully.")
end

RunTest()
```

### 2. Multi-Tier Economy Health Stress Test
Verify that soft-cap dampening prevents top-bracket balance runaways while keeping early-bracket earnings completely intact.

```luau
local EconomyFormulas = require(game:GetService("ServerScriptService").EconomyFormulas)

local function VerifyDampening()
	local baseQuestReward = 1000
	local softCap = 100000 -- 100k Soft Cap

	-- Early Player (5k Balance)
	local earlyReward = EconomyFormulas.CalculateDampedReward(baseQuestReward, 5000, softCap, 1.5)
	assert(earlyReward == baseQuestReward, "Players below soft cap must receive 100% of base reward")

	-- At Soft Cap (100k Balance)
	local atCapReward = EconomyFormulas.CalculateDampedReward(baseQuestReward, 100000, softCap, 1.5)
	assert(atCapReward == baseQuestReward, "Players exactly at soft cap must receive 100% of base reward")

	-- High Surplus Player (500k Balance -> 5x Soft Cap)
	local highSurplusReward = EconomyFormulas.CalculateDampedReward(baseQuestReward, 500000, softCap, 1.5)
	assert(highSurplusReward < baseQuestReward, "Surplus players must receive damped rewards")
	assert(highSurplusReward >= baseQuestReward * 0.05, "Reward must not fall below the 5% minimum floor")

	print(string.format("✅ Dampening Verified: 5k Bal = %d | 100k Bal = %d | 500k Bal = %d", 
		earlyReward, atCapReward, highSurplusReward))
end

VerifyDampening()
```

### 3. Telemetry Ingestion Verification
To verify that economy events are properly registered on production:
1. Publish the experience to a testing environment.
2. Ensure **AnalyticsService** is active in Game Settings.
3. Simulate user spend and faucet events through playtesting sessions.
4. Open the **Roblox Creator Hub** -> **Analytics** -> **Economy**.
5. Confirm that **Sink/Source Ratios**, **Top Sinks**, and **Top Faucets** populate data within 24 hours. Ensure that custom transaction types (`MobKill`, `QuestReward`, `PrestigeSink`) map directly to the defined `Enum.AnalyticsEconomyTransactionType`.

---

## Tuning Checklist

- [ ] **Baseline Ratio Bounds**: Is the global Sink-to-Faucet ratio ($R_{sf}$) calibrated between **0.85 and 0.95** for the average active user?
- [ ] **Offline Earnings Clamped**: 
  - [ ] Hard time ceiling is clamped to **$\le$ 4 hours** (14,400 seconds).
  - [ ] Yield rate is reduced to **$\le$ 50%** of active session rate.
  - [ ] Calculation uses server-side timestamps (`os.time()`), never client parameters.
- [ ] **Monetization Invariants**:
  - [ ] Repeatable currency injections are strictly handled via Developer Products (`ProcessReceipt`).
  - [ ] Game Passes use `UserOwnsGamePassAsync` and provide utility, convenience, or capability multipliers rather than instant liquid currency grants.
  - [ ] All `ProcessReceipt` executions return `PurchaseGranted` only after wallet persistence is guaranteed.
- [ ] **Telemetry Coverage**:
  - [ ] Micro-transactions (rapid drops) are batched locally before calling `AnalyticsService:LogEconomyEvent`.
  - [ ] Major sinks and faucets trigger discrete analytics events with categorical identifiers.
  - [ ] Player wallet balances ($P_{10}$, $P_{50}$, $P_{90}$, $P_{99}$) are logged at session close.
- [ ] **DataStore Integrity**:
  - [ ] Multi-server currency transfers and trades utilize `UpdateAsync` exclusively (zero instances of naked `GetAsync` -> `SetAsync` writes).
  - [ ] Wallet balances are asserted against `amount >= 0` to prevent underflow exploits.
- [ ] **Dynamic Safeguards & Remediation**:
  - [ ] Logarithmic or rational soft caps activate when balances exceed target limits ($P_{90}$ threshold).
  - [ ] High-order prestige sinks (titles, vanity auras, cosmetics) exist to absorb surplus liquid currency from $P_{95+}$ users.
  - [ ] Emergency protocol strictly prohibits global database wipes; balance correction levers utilize tier migrations, vanity drains, and currency phase-outs.
