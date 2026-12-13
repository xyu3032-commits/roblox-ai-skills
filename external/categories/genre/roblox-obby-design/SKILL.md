---
name: roblox-obby-design
description: Designs, scripts, and balances Roblox obstacle courses (obbies) with robust server-side checkpoint validation, instant respawn mechanics, anti-cheat progression gating, balanced monetization, and competitive leaderboards. Use this skill when architecting or refining any linear, checkpoint-based platformer in Luau.
---

## When to Use

Apply this skill when designing, building, or refactoring obstacle courses (obbies) on Roblox. This includes:
- Architecting stage-based checkpoint progression systems, whether linear, tiered, or speedrun-focused.
- Eliminating respawn friction to maximize session length, day-1 retention, and player engagement.
- Implementing server-authoritative stage progression that prevents clients from spoofing stage completion via character teleportation, physics injection, or remote manipulation.
- Structuring obby monetization (Stage Skips, Checkpoint Teleports, Halo/Cosmetic effects) safely via `MarketplaceService.ProcessReceipt` without duplicate awards or stage desync.
- Building leaderboard pipelines that track both progression (highest stage reached) and speedrun completions (fastest run time) while mitigating `DataStoreService` throttling.
- Calibrating jump geometry, movement speeds, avatar scale tolerances (R6 vs. R15), and fall-recovery mechanisms to maintain a balanced difficulty curve.

Do not use this skill for open-world procedural parkour games lacking checkpoint structures, physics-based sandbox games where stages are non-linear, or vehicle-driven platformers with custom physics models.

---

## Core Principles

### 1. Zero-Friction Respawn Loop
Player churn in obbies directly correlates with retry latency. The default Roblox respawn sequence—in which the humanoid dies, the camera lingers on ragdoll physics for `Players.RespawnTime` (default 3 seconds), screen fades or delays, and the character reloads from the server—drastically reduces play sessions. 
- Target respawn delay: **0.1 to 0.4 seconds maximum**.
- For casual and mid-core obbies, bypass full character rebuilding by anchoring, zeroing velocities, and teleporting the `Model` via `PivotTo` directly back to the current active checkpoint, then resetting `Humanoid.Health = Humanoid.MaxHealth`.
- If using standard character reloading, set `Players.RespawnTime = 0.25` or lower, preload character assets, and anchor the root part immediately until the camera is re-aligned.

### 2. Absolute Server Authority on Progression
The client owns network physics authority over their `BasePart` assemblies (`HumanoidRootPart`). Consequently, an exploiter can set their character's `CFrame` directly to the end of the course, trigger physical touch events, or fire remotes claiming stage increments.
- Progression must never be incremented by client request.
- The server must validate every checkpoint reached against three strict criteria:
  1. **Sequential Integrity**: The claimed stage must be exactly `CurrentStage + 1` (or within an explicitly purchased skip range).
  2. **Spatial Proximity**: The server-measured Euclidean distance between the player's `HumanoidRootPart.Position` and the target checkpoint's `Position` must be less than a strict threshold (typically 15–25 studs).
  3. **Temporal Feasibility**: The elapsed server time between reaching stage $N$ and stage $N+1$ must meet or exceed the physically possible minimum transit time ($t_{min} = \frac{\text{direct distance}}{\text{MaxWalkSpeed}} \times 0.65$, accounting for momentum and cuts).
- When using physical spawns, disable `SpawnLocation.Neutral = false` and map individual `TeamColor` values, or implement a tag-based/attribute-driven checkpoint volume tracked strictly on the server.

### 3. Jump Physics and Geometric Metrics
Jump calculations must be designed around standard Roblox physics constants to avoid impassable hurdles across differing avatar sizes:
- Standard physics settings: `Workspace.Gravity = 196.2`, `Humanoid.WalkSpeed = 16`, `Humanoid.JumpHeight = 7.2` (or `Humanoid.JumpPower = 50`).
- **Maximum Horizontal Gap**: A standard running flat jump covers **11.5 studs** reliably. Maximum possible flat jump gap with frame-perfect edge take-off is **12.5 studs**. For casual obbies, keep standard gaps between **7.0 and 9.5 studs**.
- **Maximum Vertical Step**: A standard jump provides a peak height of 7.2 studs. Jumpable ledges must not exceed **6.0 studs** for casual gameplay, or **6.8 studs** for precision play.
- **Truss & Ladder Gaps**: Truss climbing speed is **12 studs/sec**. Wrap-around truss jumps require a clearance margin of at least **1.5 studs** from the wall edge to account for character bounding boxes.
- **R6 vs. R15 Tolerances**: R15 bundles vary widely in bounding volume (e.g., packages like "Magma Fiend" or "Jester"). Hitboxes and gap clearances must be tested against both the R6 standard bounding box ($4 \times 5 \times 2$ studs) and extreme R15 scale ranges. Enforce `StarterPlayer` avatar scaling rules (`ScaleType`, `Height`, `Width`) if precision jumps are core to progression.

### 4. Pacing: The 3:1 Rhythm Curve
Player drop-off spikes when high frustration occurs without reward. Structure stages according to the 3:1 rhythm:
- **Stages 1–3**: Flow state (intuitive jumps, clear visual path, 5–10 seconds completion each).
- **Stage 4**: Climax/Challenge (precision timing, moving hazard, or tighter gap, 15–25 seconds completion).
- **Stage 5 (Checkpoint/Rest Point)**: Visual reward, rest area, distinct aesthetic theme, automatic progress save, optional soft-monetization prompt (skip/cosmetic).
- Average stage transit time across an entire obby must target **8 to 15 seconds**. Any single stage requiring over 45 seconds of continuous execution without a checkpoint creates an exponential fall-off in retention.

### 5. Idempotent Monetization
Stage skips sold via Developer Products must be resilient to network failures, double processing, and server crashes:
- Every transaction handled by `MarketplaceService.ProcessReceipt` must return `ProductPurchaseDecision.PurchaseGranted` **only** after stage progression is safely committed to the server memory and queued for persistence.
- Skips must account for current stage dynamically: a player purchasing a skip while on stage 49 must be advanced to stage 50, not hardcoded to an arbitrary index.
- If a player purchases a stage skip while currently at the maximum stage, the purchase must grant alternative compensation (e.g., coins, prestige, or trail cosmetics) or reject gracefully before prompt display.

---

## Workflow

```
[1. Metric Architecture] ---> [2. Spatial Tagging] ---> [3. Server Validator]
                                                               |
[6. Persistence & Leaderboards] <-- [5. Respawn Loop] <-- [4. Hazard Engine]
```

### Step 1: Metric and Character Configuration
1. Configure `StarterPlayer`:
   - Set `CharacterUseJumpPower = false` and define `JumpHeight = 7.2`.
   - Set `EnableMouseLockOption = true` to allow Shift Lock on desktop.
   - Restrict avatar scaling under `StarterPlayer` settings: Set `AvatarUnificationMode` or constrain minimum/maximum scale values (`Height: 0.9–1.05`, `Width: 0.9–1.05`, `Proportions: 0%`) to prevent pay-to-win avatar package advantages.
2. Define a continuous reference grid in `Workspace.Stages`. Each stage must be a discrete `Folder` or `Model` named by its integer index (e.g., `Workspace.Stages["1"]`, `Workspace.Stages["2"]`).

### Step 2: Checkpoint Architecture and Spatial Tagging
1. Create a `BasePart` checkpoint per stage inside the stage folder.
2. Set properties: `Anchored = true`, `CanCollide = false`, `Transparency = 0.5`, `Material = Enum.Material.Neon`.
3. Use `CollectionService` to tag every checkpoint part with `"ObbyCheckpoint"`.
4. Assign an integer attribute `StageIndex` to each checkpoint part. Do not rely exclusively on string parsing of names at runtime.
5. Store a dedicated attachment or `CFrame` value inside the checkpoint part named `"SpawnTransform"` representing the exact position and orientation where the character should respawn (raised at least 2.5 studs above ground to avoid floor clipping).

### Step 3: Implement Server Checkpoint Validator
1. Maintain an authoritative in-memory state table on the server: `PlayerStages[player.UserId] = currentStageNumber`.
2. Bind a centralized spatial listener using spatial queries (`Workspace:GetPartsInPart` or spatial spatial hashing) or server-managed `.Touched` signals on the tagged checkpoint parts.
3. Upon trigger:
   - Check if `claimedStage == PlayerStages[userId] + 1`.
   - Calculate horizontal distance: `(rootPart.Position - checkpointPart.Position) * Vector3.new(1, 0, 1)`. Ensure distance $\le 20\text{ studs}$.
   - Ensure the player's `Humanoid.Health > 0`.
   - Verify minimum stage duration using an epoch/timestamp stored per player.
4. If validation passes:
   - Update `PlayerStages[userId]`.
   - Update `player.leaderstats.Stage.Value`.
   - Fire an untrusted `RemoteEvent` to that specific client to trigger client-side audio-visual celebration (particles, sound, UI update).
   - If using `Teams`, set `player.Team = CheckpointTeams[claimedStage]`.

### Step 4: Construct Hazard (Kill Part) Infrastructure
1. Tag every lethal obstacle (`KillParts`, lava, lasers) with `CollectionService.AddTag(part, "KillPart")`.
2. Do not attach individual scripts or independent `.Touched` connections to hundreds of individual parts. This saturates memory and causes frame drops.
3. Use a single centralized server manager that monitors `"KillPart"` tags via `CollectionService:GetTagged("KillPart")` and connects them to a unified damage pipeline, or execute client-side instant detection with server confirmation.

### Step 5: High-Speed Respawn and Fall Recovery
1. Set up a low boundary plane (`Workspace.FallenPartsDestroyHeight` or a dedicated invisible lethal kill-volume beneath the entire course).
2. For maximum performance and near-zero delay:
   - Listen to `Humanoid.Died` or handle lethal collisions directly.
   - When a kill part touches a player, immediately set `Humanoid.Health = 0`.
   - Alternatively, handle soft resets: Set `rootPart.AssemblyLinearVelocity = Vector3.zero`, `rootPart.AssemblyAngularVelocity = Vector3.zero`, and execute `character:PivotTo(targetCheckpointCFrame)`. This eliminates full character teardown and rebuild cycles entirely.

### Step 6: Monetization (Stage Skips) Implementation
1. Register a Developer Product in the Roblox Creator Dashboard for "Skip 1 Stage" and optionally "Skip 5 Stages".
2. Store product IDs in a central configuration module on the server.
3. Connect `MarketplaceService.ProcessReceipt` to an idempotent handler that:
   - Checks if the purchase has already been processed using a cached list of recent `PurchaseId`s.
   - Advances `PlayerStages[userId]` by the skip count.
   - Repositions the character safely to the newly granted checkpoint.
   - Returns `Enum.ProductPurchaseDecision.PurchaseGranted`.

### Step 7: Persistence and Dual Leaderboards
1. Initialize a `DataStoreService` key-value store for stage progress: `StageData_v1`.
2. Initialize an `OrderedDataStore` for speedrun times: `Speedrun_Global_v1`.
3. Auto-save stage index upon completion of major milestones (e.g., every 5 stages) and on `Players.PlayerRemoving`. Throttle updates using an internal cache to avoid hitting the 6-second-per-key write limit.
4. Record run times using `os.clock()` initialized when crossing the Stage 1 threshold and finalized upon touching the final stage checkpoint.

---

## Luau Patterns

### Pattern 1: Centralized, High-Efficiency Hazard (Kill Part) Controller

Attaching a separate `Touched` script to every kill part degrades physics performance. This pattern utilizes `CollectionService` and a centralized touch registry with debounce per humanoid.

```luau
--!strict
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")

local KILL_PART_TAG = "KillPart"
local DEBOUNCE_ATTR = "LastKillTick"
local MIN_KILL_INTERVAL = 0.5 -- Seconds

local function onPartTouched(hit: BasePart)
	local character = hit.Parent
	if not character then return end
	
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then return end
	
	local player = Players:GetPlayerFromCharacter(character)
	if not player then return end

	-- Check debounce to avoid redundant server processing
	local currentTick = os.clock()
	local lastKill = character:GetAttribute(DEBOUNCE_ATTR) or 0
	if (currentTick - lastKill) < MIN_KILL_INTERVAL then
		return
	end
	character:SetAttribute(DEBOUNCE_ATTR, currentTick)

	-- Instantly neutralize the player
	humanoid.Health = 0
end

local function registerKillPart(part: BasePart)
	if not part:IsA("BasePart") then return end
	part.CanTouch = true
	part.Touched:Connect(onPartTouched)
end

-- Bind existing and future tagged parts
for _, part in CollectionService:GetTagged(KILL_PART_TAG) do
	if part:IsA("BasePart") then
		task.spawn(registerKillPart, part)
	end
end

CollectionService:GetInstanceAddedSignal(KILL_PART_TAG):Connect(function(instance: Instance)
	if instance:IsA("BasePart") then
		registerKillPart(instance)
	end
end)
```

### Pattern 2: Secure Server-Side Checkpoint Manager with Spatial Gating

This module manages in-memory stage progression, strictly validates player proximity and sequential progression on the server, and repositions players on death.

```luau
--!strict
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")

local CheckpointManager = {}
CheckpointManager.__index = CheckpointManager

type PlayerState = {
	CurrentStage: number,
	LastStageTimestamp: number,
}

local playerStates: { [number]: PlayerState } = {}
local checkpointNodes: { [number]: BasePart } = {}

local CHECKPOINT_TAG = "ObbyCheckpoint"
local MAX_VALID_DISTANCE_STUDS = 25
local MIN_STAGE_TRANSIT_SECONDS = 0.75 -- Absolute physical minimum for any stage

-- Populate indexed checkpoint cache
local function indexCheckpoints()
	for _, inst in CollectionService:GetTagged(CHECKPOINT_TAG) do
		if inst:IsA("BasePart") then
			local stageNum = inst:GetAttribute("StageIndex")
			if typeof(stageNum) == "number" then
				checkpointNodes[stageNum] = inst
			end
		end
	end
end

function CheckpointManager.GetPlayerStage(player: Player): number
	local state = playerStates[player.UserId]
	return if state then state.CurrentStage else 1
end

function CheckpointManager.GetCheckpointCFrame(stageNum: number): CFrame
	local part = checkpointNodes[stageNum]
	if part then
		return part.CFrame + Vector3.new(0, 3, 0)
	end
	return CFrame.new(0, 50, 0) -- Fallback default
end

function CheckpointManager.ValidateAndSetStage(player: Player, requestedStage: number): boolean
	local state = playerStates[player.UserId]
	if not state then return false end

	-- 1. Must be sequential
	if requestedStage ~= state.CurrentStage + 1 then
		return false
	end

	-- 2. Checkpoint must exist
	local targetPart = checkpointNodes[requestedStage]
	if not targetPart then
		return false
	end

	local character = player.Character
	if not character then return false end
	local rootPart = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not rootPart or not humanoid or humanoid.Health <= 0 then
		return false
	end

	-- 3. Temporal verification
	local now = os.clock()
	if (now - state.LastStageTimestamp) < MIN_STAGE_TRANSIT_SECONDS then
		return false
	end

	-- 4. Spatial verification (Server-authoritative distance check)
	local horizontalDist = (rootPart.Position - targetPart.Position) * Vector3.new(1, 0, 1)
	if horizontalDist.Magnitude > MAX_VALID_DISTANCE_STUDS then
		return false
	end

	-- Validation Successful
	state.CurrentStage = requestedStage
	state.LastStageTimestamp = now

	-- Update leaderstats
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local stageValue = leaderstats:FindFirstChild("Stage") :: IntValue?
		if stageValue then
			stageValue.Value = requestedStage
		end
	end

	return true
end

function CheckpointManager.Init()
	indexCheckpoints()

	Players.PlayerAdded:Connect(function(player)
		playerStates[player.UserId] = {
			CurrentStage = 1,
			LastStageTimestamp = os.clock(),
		}

		player.CharacterAdded:Connect(function(character)
			local stage = CheckpointManager.GetPlayerStage(player)
			local spawnCFrame = CheckpointManager.GetCheckpointCFrame(stage)
			
			local rootPart = character:WaitForChild("HumanoidRootPart", 5) :: BasePart?
			if rootPart then
				-- Position character safely at current stage
				task.defer(function()
					character:PivotTo(spawnCFrame)
				end)
			end
		end)
	end)

	Players.PlayerRemoving:Connect(function(player)
		playerStates[player.UserId] = nil
	end)

	-- Centralized touch hook on checkpoint volumes
	CollectionService:GetInstanceAddedSignal(CHECKPOINT_TAG):Connect(function(inst)
		if inst:IsA("BasePart") then
			local stageNum = inst:GetAttribute("StageIndex")
			if typeof(stageNum) == "number" then
				checkpointNodes[stageNum] = inst
			end
		end
	end)
end

return CheckpointManager
```

### Pattern 3: Idempotent Stage Skip Receipt Processing

This pattern handles monetization securely via `MarketplaceService.ProcessReceipt`. It features transaction deduplication, dynamic stage calculation, and safe repositioning.

```luau
--!strict
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local CheckpointManager = require(script.Parent.CheckpointManager)

local PRODUCT_IDS = {
	SKIP_STAGE_1 = 123456789, -- Replace with actual Developer Product ID
	SKIP_STAGE_5 = 987654321, -- Replace with actual Developer Product ID
}

local processedReceipts: { [string]: boolean } = {}

local function processReceipt(receiptInfo: {
	PurchaseId: string,
	PlayerId: number,
	ProductId: number,
	CurrencySpent: number,
}): Enum.ProductPurchaseDecision
	local purchaseId = receiptInfo.PurchaseId
	local userId = receiptInfo.PlayerId
	local productId = receiptInfo.ProductId

	-- 1. Idempotency Check: Return granted immediately if already processed in memory
	if processedReceipts[purchaseId] then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end

	local player = Players:GetPlayerByUserId(userId)
	if not player then
		-- Player left; return NotProcessedYet so Roblox retries when they rejoin
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	-- 2. Determine Stage Skip Count
	local skipCount = 0
	if productId == PRODUCT_IDS.SKIP_STAGE_1 then
		skipCount = 1
	elseif productId == PRODUCT_IDS.SKIP_STAGE_5 then
		skipCount = 5
	else
		-- Unrecognized product
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end

	-- 3. Apply progression safely
	local currentStage = CheckpointManager.GetPlayerStage(player)
	local targetStage = currentStage + skipCount

	-- Directly set progression bypassing proximity checks (authorized server bypass)
	local leaderstats = player:FindFirstChild("leaderstats")
	local stageValue = if leaderstats then (leaderstats:FindFirstChild("Stage") :: IntValue?) else nil

	-- Commit to state
	player:SetAttribute("CurrentStage", targetStage)
	if stageValue then
		stageValue.Value = targetStage
	end

	-- Reposition player to the new checkpoint immediately
	local character = player.Character
	if character and character:FindFirstChild("HumanoidRootPart") then
		local newCFrame = CheckpointManager.GetCheckpointCFrame(targetStage)
		character:PivotTo(newCFrame)
	end

	-- 4. Mark purchase as successfully recorded
	processedReceipts[purchaseId] = true

	return Enum.ProductPurchaseDecision.PurchaseGranted
end

MarketplaceService.ProcessReceipt = processReceipt
```

### Pattern 4: Ultra-Low Latency Soft-Respawn (Character Reuse)

This pattern prevents the expensive teardown/rebuild cycle of `Player:LoadCharacter()` by catching player death and repositioning the existing character model instantly.

```luau
--!strict
local Players = game:GetService("Players")
local CheckpointManager = require(script.Parent.CheckpointManager)

local function hookFastRespawn(character: Model, player: Player)
	local humanoid = character:WaitForChild("Humanoid", 5) :: Humanoid?
	local rootPart = character:WaitForChild("HumanoidRootPart", 5) :: BasePart?
	if not humanoid or not rootPart then return end

	-- Intercept health changes before standard Died destruction occurs
	humanoid.HealthChanged:Connect(function(health: number)
		if health <= 0 then
			-- Disable standard death state physics drop
			rootPart.Anchored = true
			rootPart.AssemblyLinearVelocity = Vector3.zero
			rootPart.AssemblyAngularVelocity = Vector3.zero

			task.wait(0.15) -- Minimal visual pause for death acknowledgement

			local currentStage = CheckpointManager.GetPlayerStage(player)
			local spawnCFrame = CheckpointManager.GetCheckpointCFrame(currentStage)

			character:PivotTo(spawnCFrame)

			-- Reset humanoid properties without full character reload
			humanoid:ChangeState(Enum.HumanoidStateType.GettingUp)
			humanoid.Health = humanoid.MaxHealth
			rootPart.Anchored = false
		end
	end)
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(function(char)
		hookFastRespawn(char, player)
	end)
end)
```

---

## Platform Pitfalls

### 1. Client Network Ownership and Checkpoint Teleportation
- **Problem**: Roblox grants clients physical network ownership of their character. An exploiter can run `character.HumanoidRootPart.CFrame = stage100.CFrame` locally. Because the client is physics owner, this position replicates up to the server. If the server trusts `Touched` signals blindly, the exploiter clears the game in 1 second.
- **Mitigation**: Do not connect `Touched` directly to progression updates without spatial validation. In the touch callback, calculate `(rootPart.Position - checkpoint.Position).Magnitude`. If the delta exceeds 25 studs, drop the event. Cross-reference `targetStage == currentStage + 1`.

### 2. Flaky `.Touched` Detection at High Velocities
- **Problem**: When players move rapidly (speed coils, slide mechanics, trampolines) or experience network latency spikes, the physics engine can skip standard `.Touched` events over thin hitboxes (tunneling).
- **Mitigation**: 
  - Make checkpoint and kill-part hitboxes thick. Never use flat 0.2-stud parts for floor triggers. Use bounding boxes at least **4 to 6 studs deep** on the collision axis.
  - Set `CanCollide = false` and `CanTouch = true` on trigger volumes.
  - Supplement physics touching with periodic spatial queries (`Workspace:GetPartsInPart`) on high-speed sections.

### 3. R15 Bundle Hitbox Discrepancies
- **Problem**: Players with extreme R15 proportions (e.g., stick-figure avatars, mini avatars, oversized bundles) can bypass laser grids or reach edges normal avatars cannot.
- **Mitigation**: Under `Game Settings > Avatar`, enforce strict limits or select **R6 Collision Emulation** / standardized R15 boundaries. Ensure all lethal laser beams have an invisible collision-detecting bounding box around them rather than just the thin visible geometry.

### 4. DataStore Write Limit Saturation on Rapid Stage Progression
- **Problem**: If an obby has 100 short stages, and a player clears a stage every 4 seconds, calling `SetAsync` on every checkpoint will exhaust the player's write budget (6 + 10 $\times$ Active Players writes per minute), leading to queue drops and lost progression.
- **Mitigation**: Never call `SetAsync` or `UpdateAsync` on every individual checkpoint. Cache the current stage in server RAM. Write to `DataStoreService` under only three conditions:
  1. Major milestone crossed (e.g., every 10 stages).
  2. The player leaves the game (`PlayerRemoving`).
  3. The server shuts down (`BindToClose`).
  4. Periodic auto-save loop every 120–180 seconds.

### 5. Team-Color Respawn Desync
- **Problem**: Relying solely on legacy `SpawnLocation` objects with `Neutral = false` and assigning `player.TeamColor = stageColor` creates desync when character reloading is faster than team replication. Players occasionally respawn at Stage 1 or fall into the void.
- **Mitigation**: Treat `SpawnLocation` objects purely as geometric coordinates. Disable `CharacterAutoLoads` or override character placement strictly via script using `PivotTo` to authoritative `CFrame` coordinates stored on the server.

### 6. AssemblyLinearVelocity vs. Deprecated Velocity for Conveyors
- **Problem**: Legacy obbies used `Part.Velocity = Vector3.new(...)` for conveyor belts. Assigning `.Velocity` directly is deprecated and produces inconsistent physics transfer with PGS solver updates.
- **Mitigation**: Always use `Part.AssemblyLinearVelocity = Vector3.new(...)` on anchored parts to create conveyor surfaces.

---

## Verification

Execute the following structured tests inside Roblox Studio and live environments to confirm stability:

### 1. Anti-Cheat Teleportation Injection Test
- Run a 2-Player Local Server in Studio.
- In the Client Command Bar for Player 1, execute:
  ```luau
  local p = game.Players.LocalPlayer
  p.Character.HumanoidRootPart.CFrame = workspace.Stages["50"].Checkpoint.CFrame
  ```
- **Pass Criteria**: The server output must reject the stage progression, `leaderstats.Stage.Value` remains unchanged, and the client's progress does not increment.

### 2. High-Speed Lag Simulation
- In Studio, navigate to **Network > Incoming Lag Duration** and set it to `300 ms` (simulating 600ms ping roundtrip).
- Clear 3 stages in sequence at full running speed.
- **Pass Criteria**: Checkpoint triggers must still register sequentially without dropping inputs, and the player must not be falsely flagged by the distance validation checks.

### 3. Fast Respawn Loop Latency
- Trigger a kill part.
- Use a microprofiler capture (`Ctrl + F6`) or log timestamps between `Humanoid.Health = 0` and the character's root part reaching the checkpoint CFrame.
- **Pass Criteria**: Total turnaround time must not exceed **400 milliseconds**. The camera must remain focused on the course without panning across the skybox.

### 4. Marketplace Stage Skip Verification
- Enable the Mock Purchase test suite under `Studio Settings > Network`.
- Open the stage skip purchase prompt at Stage 3.
- Complete the purchase.
- **Pass Criteria**:
  - The character must immediately be placed at Stage 4's checkpoint.
  - The leaderstats must read `4`.
  - Re-purchasing in the same session must properly advance to Stage 5 without getting blocked by idempotency guards.
  - Verify that the receipt logs confirm `Enum.ProductPurchaseDecision.PurchaseGranted`.

---

## Tuning Checklist

| Parameter | Recommended Value | Failure Mode if Outside Range |
| :--- | :--- | :--- |
| **Flat Jump Gap** | Casual: 7.0–9.5 studs<br>Expert: 10.0–12.0 studs | $> 12.5\text{ studs}$: Physically impossible without momentum exploits.<br>$< 5.0\text{ studs}$: Trivial; fails to engage player attention. |
| **Vertical Jump Step** | Casual: 4.0–6.0 studs<br>Precision: 6.0–6.8 studs | $> 7.2\text{ studs}$: Unreachable with default JumpHeight. |
| **Respawn Delay** | 0.15–0.40 seconds | $> 1.0\text{ s}$: Exponential drop in retention over 20+ deaths.<br>$< 0.05\text{ s}$: Glitchy physics transitions and audio clipping. |
| **Checkpoint Bounding Depth** | 4.0–8.0 studs deep | $< 1.0\text{ stud}$: High-speed players tunnel through without triggering. |
| **Kill Part Damage Interval** | Instant (`Health = 0`) | Gradual damage (e.g., 20 DPS) creates awkward limping states and exploit windows. |
| **Stage Duration (Average)** | 8–18 seconds | $> 45\text{ s}$: Extreme fatigue; fall penalties feel disproportionately harsh. |
| **Anti-Cheat Distance Tolerance** | 20–30 studs | $< 15\text{ studs}$: Legitimate fast players get false-positive rejections.<br>$> 50\text{ studs}$: Exploiters can clip skip entire segments. |
| **Minimum Stage Duration Check** | 0.5–1.5 seconds | Set to 0: Allows teleport injectors to walk the progression chain in a single frame. |
| **DataStore Auto-Save Interval** | 120–180 seconds | $< 60\text{ s}$: Risks hitting engine write quotas during high server concurrency. |
| **Conveyor Speed (`AssemblyLinearVelocity`)**| 20–45 studs/second | $> 80\text{ studs/s}$: Unreliable physics interaction with player feet assemblies. |
