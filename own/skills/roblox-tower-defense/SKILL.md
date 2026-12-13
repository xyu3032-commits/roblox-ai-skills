---
name: roblox-tower-defense
description: Provides design patterns, mathematical formulas, network architecture, and high-performance Luau implementations for building scalable tower defense games in Roblox. Use when designing or coding enemy pathing, wave spawners, tower placement and targeting, upgrade systems, or multiplayer economy balance.
---

## When to Use

Apply this skill file when constructing or refactoring a Tower Defense (TD) game on Roblox. Specific applications include:

*   **System Architecture Design**: Building server-authoritative combat engines capable of handling 300+ concurrent active enemies at 60 FPS server frame rate.
*   **Pathing & Spatial Movement**: Implementing deterministic waypoint systems with zero physics overhead, avoiding `PathfindingService` and `Humanoid` instances for enemy units.
*   **Targeting & Combat Engines**: Coding high-frequency spatial lookup logic for tower targeting modes (*First*, *Last*, *Strongest*, *Weakest*, *Closest*) using fast distance checks.
*   **Economy & Wave Balancing**: Structuring mathematical scaling models for wave compositions, dynamic multi-player health scaling, base income distribution, sell refunds, and upgrade trees.
*   **Network Optimization**: Structuring bulk-state synchronization between server and client using low-bandwidth payloads and compressed CFrame arrays via `UnreliableRemoteEvent`.

---

## Core Principles

### 1. Physics Decoupling & Anchored CFrame Stepping
Standard Roblox `Humanoid` instances with physics solver updates consume significant CPU cycles. A game running 100 `Humanoid` models with active pathing will degrade server frame rate below 30 FPS.
*   **Rule**: Enemy entities must be simple, `Anchored` `BasePart` instances (or root parts of unanchored models with `CanCollide = false`).
*   **Implementation**: Compute position state purely through linear algebraic interpolation (`CFrame.new()` / `Vector3:Lerp()`) inside a central server loop running on `RunService.Heartbeat`. Never use `Humanoid:MoveTo()` or physical velocity solvers.

```
[Server Heartbeat Loop]
      │
      ├──> Iterate Active Pool Array (O(N))
      ├──> Update Distance Traveled & Current Waypoint Segment
      ├──> Calculate Interpolated CFrame (Vector3:Lerp)
      └──> Update Root Part CFrame
```

### 2. Static Pre-Calculated Node Paths Over Dynamic Pathfinding
`PathfindingService` is designed for dynamic environment obstacles. Tower defense maps feature fixed tracks. Computing dynamic paths via `PathfindingService:ComputeAsync()` introduces dynamic memory allocation and async thread delays ($>15\text{ms}$ per batch).
*   **Rule**: Bake path maps into ordered arrays of `Vector3` nodes during game initialization or map loading.
*   **Implementation**: Calculate total cumulative path distance and segment length metadata at start-up. Track enemy progression via a single scalar value: `DistanceTraveled`.

### 3. Instance Pooling & Memory Pre-Allocation
Instantiating (`Instance.new`) and destroying (`Instance:Destroy`) models every time an enemy spawns or dies forces Roblox's engine DOM through costly allocation cycles and triggers frequent Lua Garbage Collector (GC) pauses.
*   **Rule**: Never allocate or destroy enemy instances during combat waves. Pre-allocate a fixed pool of instances upon map load and recycle them.
*   **Implementation**: Maintain two active arrays: `InUse` and `Available`. When an enemy dies or reaches the end of the track, reset its state attributes, set its CFrame off-screen (e.g., `CFrame.new(0, -1000, 0)`), and move the instance reference back to the `Available` stack.

### 4. Spatial Indexing & Squared Distance Comparisons
Performing raw range evaluations using `(PartA.Position - PartB.Position).Magnitude` invokes the square root operator ($\sqrt{x^2 + y^2 + z^2}$). Evaluating 50 towers against 300 enemies every frame creates $50 \times 300 = 15,000$ square root operations per frame ($900,000/\text{sec}$).
*   **Rule**: Perform distance filtering using **Squared Distance**.
*   **Implementation**: Compare `(PositionA - PositionB).SqMagnitude` against `TargetRange * TargetRange`. Skip square root evaluations completely during range filtering.

$$\text{Distance Check: } (x_2 - x_1)^2 + (y_2 - y_1)^2 + (z_2 - z_1)^2 \le \text{Range}^2$$

### 5. Client-Side Visual Interpolation & Server Authority
The server must retain 100% authority over enemy positions, health values, damage application, currency, and wave states. However, replicating enemy position CFrames at 60 Hz over the network to all clients causes network buffer saturation ($>100\text{ KB/s}$).
*   **Rule**: Server updates positions internally at 60 Hz, but broadcasts compressed position state snapshots to clients at a throttled rate (10 Hz to 15 Hz) via `UnreliableRemoteEvent`.
*   **Implementation**: Clients receive position frames containing `[EnemyId, DistanceTraveled]` and locally interpolate physical CFrame transforms smoothly at 60 Hz or higher.

---

## Workflow

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                             DEVELOPMENT WORKFLOW                                │
└──────────────────────────────────────────────────────────────────────────────────┘
                                         │
 ┌───────────────────────────────────────┴───────────────────────────────────────┐
 │ 1. MAP & WAYPOINT DATA SETUP                                                 │
 │    • Place Waypoint Anchors in Workspace (`Map.Waypoints`)                    │
 │    • Pre-calculate node distances, direction vectors, cumulative lengths     │
 └───────────────────────────────────────────────────────────────────────────────┘
                                         │
 ┌───────────────────────────────────────┴───────────────────────────────────────┐
 │ 2. OBJECT POOL ENGINE SETUP                                                  │
 │    • Instantiate Max Concurrent Pool Size (e.g., 300 BaseParts)              │
 │    • Parent off-screen, set CanCollide = false, CastShadow = false            │
 └───────────────────────────────────────────────────────────────────────────────┘
                                         │
 ┌───────────────────────────────────────┴───────────────────────────────────────┐
 │ 3. TOWER TARGETING & RANGE INDEXING                                           │
 │    • Spatial query loop (gated at 10 Hz)                                      │
 │    • Implement Modes: First, Last, Strongest, Weakest, Closest                 │
 └───────────────────────────────────────────────────────────────────────────────┘
                                         │
 ┌───────────────────────────────────────┴───────────────────────────────────────┐
 │ 4. WAVE GENERATOR & BALANCING ENGINE                                         │
 │    • Implement Wave Composition Tables                                       │
 │    • Calculate dynamic scaling formulas (Player count multiplier, Wave math) │
 └───────────────────────────────────────────────────────────────────────────────┘
                                         │
 ┌───────────────────────────────────────┴───────────────────────────────────────┐
 │ 5. UPGRADE TREE & ECONOMY CONTROLLER                                         │
 │    • Validate all placement & upgrade purchases server-side                  │
 │    • Process linear/branching upgrades & co-op income division                │
 └───────────────────────────────────────────────────────────────────────────────┘
                                         │
 ┌───────────────────────────────────────┴───────────────────────────────────────┐
 │ 6. NETWORK REPLICATION & PERFORMANCE OPTIMIZATION                             │
 │    • Streamline state using UnreliableRemoteEvents                            │
 │    • Implement spatial culling & local client visual lerping                 │
 └───────────────────────────────────────────────────────────────────────────────┘
```

### Step 1: Map Construction & Waypoint Graph Architecture
1.  Construct physical path markers in Studio inside `Workspace.Maps[MapName].Waypoints`, named sequentially (`1`, `2`, `3`, ...).
2.  Write a initialization module `WaypointManager.luau` that parses workspace nodes on map load, converting them into a flat table of standard `Vector3` structures.
3.  Calculate global distance metrics:
    *   `SegmentLengths`: Pre-calculated Euclidean distance between consecutive nodes $N_i$ and $N_{i+1}$.
    *   `CumulativeDistances`: Total track length reached when touching node $N_i$.
    *   `TotalPathLength`: Sum of all segment lengths.

### Step 2: Pre-Allocating the Object Pool
1.  Determine the max enemy capacity budget (default recommended cap: **350 active units**).
2.  Construct `EnemyPoolManager.luau`:
    *   Pre-instantiate 350 primitive parts or simple base models inside `ReplicatedStorage.PoolStorage`.
    *   Set `CanCollide = false`, `CanTouch = false`, `CanQuery = false` on all sub-parts to disable physics interactions in Roblox's underlying internal Broadphase physics grid.
    *   Maintain two dynamic array buffers using fixed integer indices: `InUse` array and `Free` stack.

### Step 3: Server Stepper & Pathing Engine
1.  Connect path updates directly to `RunService.Heartbeat`.
2.  On each server tick ($deltaTime$):
    *   Increment `DistanceTraveled = DistanceTraveled + (Speed * deltaTime)` for each active enemy.
    *   Determine current path segment by binary searching or linear stepping through `CumulativeDistances`.
    *   Compute the exact exact segment offset fraction $t = \frac{\text{DistanceTraveled} - \text{CumDist}[i]}{\text{SegmentLength}[i]}$.
    *   Calculate local position using `Vector3:Lerp()`:
        $$\text{Pos} = \text{Waypoint}[i] + t \times (\text{Waypoint}[i+1] - \text{Waypoint}[i])$$
    *   Apply calculated transform via `Part.CFrame = CFrame.lookAt(Pos, Pos + DirectionVector)`.
    *   If `DistanceTraveled >= TotalPathLength`, trigger base leak logic (damage player base, return enemy model back to pool).

### Step 4: Tower Targeting Implementation
1.  Gate targeting evaluation logic to a fixed cadence (e.g., $10\text{ Hz}$ / every $0.1\text{s}$) rather than computing frame-by-frame ($60\text{ Hz}$).
2.  For a given tower with position $P_{\text{tower}}$ and range $R$:
    *   Compute $R_{\text{sq}} = R \times R$.
    *   Iterate over active enemy indices in the pool.
    *   Calculate $\text{dist}_{\text{sq}} = (P_{\text{enemy}} - P_{\text{tower}}).\text{SqMagnitude}$.
    *   If $\text{dist}_{\text{sq}} > R_{\text{sq}}$, discard candidate.
3.  Sort valid candidates based on active `TargetMode`:
    *   **First**: Select maximum `DistanceTraveled`.
    *   **Last**: Select minimum `DistanceTraveled`.
    *   **Strongest**: Select maximum `CurrentHealth` (tie-breaker: `DistanceTraveled`).
    *   **Weakest**: Select minimum `CurrentHealth` (tie-breaker: `DistanceTraveled`).
    *   **Closest**: Select minimum $\text{dist}_{\text{sq}}$.

### Step 5: Upgrade Trees & Server Validation
1.  Structure tower configurations in a shared data module (`TowerData.luau`).
2.  Define upgrade progression (linear or branching):
    *   *Linear*: Tier 1 $\rightarrow$ Tier 2 $\rightarrow$ Tier 3 $\rightarrow$ Tier 4 $\rightarrow$ Tier 5.
    *   *Branching*: Tier 2 $\rightarrow$ Path A (Tier 3A $\rightarrow$ Tier 4A) OR Path B (Tier 3B $\rightarrow$ Tier 4B).
3.  When client sends an upgrade request via `RemoteFunction`:
    *   Verify player currency $\ge \text{UpgradeCost}$.
    *   Verify tower ownership (`Tower.Owner.Value == Player`).
    *   Verify tower's current upgrade path validity (ensure path mutuality rules are strictly enforced).
    *   Deduct currency on server, increment upgrade index, update attributes, and broadcast visual updates.

### Step 6: Wave Scaling & Dynamic Balancing
1.  Define base wave composition parameters:
    *   `BaseHealth`: Initial health value of unit types.
    *   `BaseCount`: Number of units per spawn group.
    *   `SpawnInterval`: Delay between unit spawns.
2.  Apply scaling formulas:
    *   **Wave Health Scaling**:
        $$HP(W) = HP_{\text{base}} \times \left(1 + \alpha \times (W - 1)\right) \times \beta^{(W - 1)}$$
        *Where $\alpha = 0.15$ (linear growth rate), $\beta = 1.06$ (exponential growth factor), and $W = \text{Wave Number}$.*
    *   **Co-op Health Multiplier**:
        $$HP_{\text{coop}} = HP(W) \times \left(1 + (N_{\text{players}} - 1) \times \gamma\right)$$
        *Where $N_{\text{players}}$ is current active player count, and $\gamma = 0.40$ (40% additional enemy health per added player).*
3.  Distribute wave rewards dynamically:
    *   **Base Wave Clear Income**:
        $$\text{Income}(W) = \text{BaseReward} \times (1.05)^{(W - 1)}$$
    *   Split clear income equally among all connected players to preserve multiplayer balance.

---

## Luau Patterns

### Pattern 1: High-Performance CFrame Pathing Engine with Object Pooling

This pattern manages enemy path movement on the server cleanly using an object pool and `RunService.Heartbeat`.

```luau
--!strict
-- ServerScriptService.EnemyEngine
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

type WaypointData = {
	Nodes: {Vector3},
	SegmentLengths: {number},
	CumulativeDistances: {number},
	TotalLength: number,
}

type Enemy = {
	Instance: BasePart,
	Active: boolean,
	Health: number,
	MaxHealth: number,
	Speed: number,
	DistanceTraveled: number,
	CurrentSegment: number,
}

local MAX_POOL_SIZE = 350
local EnemyEngine = {}
EnemyEngine.__index = EnemyEngine

local poolInUse: {Enemy} = {}
local poolFree: {Enemy} = {}
local waypoints: WaypointData = {
	Nodes = {},
	SegmentLengths = {},
	CumulativeDistances = {},
	TotalLength = 0,
}

-- Bake map node data into optimized arrays
function EnemyEngine.InitWaypoints(waypointFolder: Folder)
	local children = waypointFolder:GetChildren()
	table.sort(children, function(a, b)
		return tonumber(a.Name) < tonumber(b.Name)
	end)

	local nodes = table.create(#children)
	for i, child in children do
		if child:IsA("BasePart") then
			nodes[i] = child.Position
		end
	end
	waypoints.Nodes = nodes

	local segLengths = table.create(#nodes - 1)
	local cumDistances = table.create(#nodes)
	cumDistances[1] = 0
	local accum = 0

	for i = 1, #nodes - 1 do
		local dist = (nodes[i + 1] - nodes[i]).Magnitude
		segLengths[i] = dist
		accum += dist
		cumDistances[i + 1] = accum
	end

	waypoints.SegmentLengths = segLengths
	waypoints.CumulativeDistances = cumDistances
	waypoints.TotalLength = accum
end

-- Pre-allocate memory pool for enemy entities
function EnemyEngine.InitPool(templatePart: BasePart)
	local poolContainer = Instance.new("Folder")
	poolContainer.Name = "EnemyPool"
	poolContainer.Parent = workspace

	for i = 1, MAX_POOL_SIZE do
		local part = templatePart:Clone()
		part.Anchored = true
		part.CanCollide = false
		part.CanTouch = false
		part.CanQuery = false
		part.CFrame = CFrame.new(0, -10000, 0)
		part.Parent = poolContainer

		local enemyObj: Enemy = {
			Instance = part,
			Active = false,
			Health = 100,
			MaxHealth = 100,
			Speed = 16,
			DistanceTraveled = 0,
			CurrentSegment = 1,
		}
		table.insert(poolFree, enemyObj)
	end
end

-- Spawn enemy from pool
function EnemyEngine.SpawnEnemy(health: number, speed: number): Enemy?
	local freeCount = #poolFree
	if freeCount == 0 then
		warn("[EnemyEngine]: Pool exhausted! Cannot spawn enemy.")
		return nil
	end

	local enemy = poolFree[freeCount]
	poolFree[freeCount] = nil

	enemy.Active = true
	enemy.Health = health
	enemy.MaxHealth = health
	enemy.Speed = speed
	enemy.DistanceTraveled = 0
	enemy.CurrentSegment = 1
	enemy.Instance.CFrame = CFrame.new(waypoints.Nodes[1])

	table.insert(poolInUse, enemy)
	return enemy
end

-- Despawn enemy and return to free stack
local function despawnAtIndex(index: number)
	local enemy = poolInUse[index]
	enemy.Active = false
	enemy.Instance.CFrame = CFrame.new(0, -10000, 0)

	-- Fast unordered remove from array
	local lastInUse = #poolInUse
	poolInUse[index] = poolInUse[lastInUse]
	poolInUse[lastInUse] = nil

	table.insert(poolFree, enemy)
end

-- Server tick iteration
function EnemyEngine.Start()
	RunService.Heartbeat:Connect(function(deltaTime: number)
		local nodes = waypoints.Nodes
		local segLengths = waypoints.SegmentLengths
		local cumDistances = waypoints.CumulativeDistances
		local totalLength = waypoints.TotalLength

		for i = #poolInUse, 1, -1 do
			local enemy = poolInUse[i]
			local newDist = enemy.DistanceTraveled + (enemy.Speed * deltaTime)

			if newDist >= totalLength then
				-- Enemy reached base path end
				despawnAtIndex(i)
				continue
			end

			enemy.DistanceTraveled = newDist

			-- Calculate node segment index
			local seg = enemy.CurrentSegment
			while seg < #segLengths and newDist > cumDistances[seg + 1] do
				seg += 1
			end
			enemy.CurrentSegment = seg

			-- Compute exact CFrame transform
			local segStartDist = cumDistances[seg]
			local segLength = segLengths[seg]
			local t = (newDist - segStartDist) / segLength

			local p1 = nodes[seg]
			local p2 = nodes[seg + 1]
			local currentPos = p1:Lerp(p2, t)
			local nextPos = currentPos + (p2 - p1).Unit

			enemy.Instance.CFrame = CFrame.lookAt(currentPos, nextPos)
		end
	end)
end

return EnemyEngine
```

### Pattern 2: Optimized Tower Targeting Engine with Fast Distance Checks

This module manages tower target targeting calculations cleanly using non-sqrt squared distance checks and mode filters.

```luau
--!strict
-- ReplicatedStorage.TargetingEngine
local TargetingEngine = {}

export type TargetMode = "First" | "Last" | "Strongest" | "Weakest" | "Closest"

type TargetableEnemy = {
	Instance: BasePart,
	Active: boolean,
	Health: number,
	MaxHealth: number,
	DistanceTraveled: number,
}

function TargetingEngine.GetTarget(
	towerPosition: Vector3,
	range: number,
	enemies: {TargetableEnemy},
	mode: TargetMode
): TargetableEnemy?
	local rangeSq = range * range
	local bestCandidate: TargetableEnemy? = nil
	local bestMetric = -math.huge

	if mode == "Weakest" or mode == "Closest" then
		bestMetric = math.huge
	end

	for _, enemy in enemies do
		if not enemy.Active or enemy.Health <= 0 then
			continue
		end

		local enemyPos = enemy.Instance.Position
		local dx = enemyPos.X - towerPosition.X
		local dy = enemyPos.Y - towerPosition.Y
		local dz = enemyPos.Z - towerPosition.Z
		local distSq = (dx * dx) + (dy * dy) + (dz * dz)

		-- Fast range check without square root
		if distSq > rangeSq then
			continue
		end

		if mode == "First" then
			local metric = enemy.DistanceTraveled
			if metric > bestMetric then
				bestMetric = metric
				bestCandidate = enemy
			end
		elseif mode == "Last" then
			local metric = enemy.DistanceTraveled
			if metric < bestMetric then
				bestMetric = metric
				bestCandidate = enemy
			end
		elseif mode == "Strongest" then
			local metric = enemy.Health
			if metric > bestMetric then
				bestMetric = metric
				bestCandidate = enemy
			elseif metric == bestMetric and bestCandidate then
				-- Tie-breaker: Enemy furthest along track
				if enemy.DistanceTraveled > bestCandidate.DistanceTraveled then
					bestCandidate = enemy
				end
			end
		elseif mode == "Weakest" then
			local metric = enemy.Health
			if metric < bestMetric then
				bestMetric = metric
				bestCandidate = enemy
			elseif metric == bestMetric and bestCandidate then
				if enemy.DistanceTraveled > bestCandidate.DistanceTraveled then
					bestCandidate = enemy
				end
			end
		elseif mode == "Closest" then
			if distSq < bestMetric then
				bestMetric = distSq
				bestCandidate = enemy
			end
		end
	end

	return bestCandidate
end

return TargetingEngine
```

### Pattern 3: Compact Network Replication Snapshot Buffer

Replicate state updates to clients cleanly using compressed byte/array buffers through an `UnreliableRemoteEvent`.

```luau
--!strict
-- ServerScriptService.ReplicationService
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local syncEvent = Instance.new("UnreliableRemoteEvent")
syncEvent.Name = "EnemySyncEvent"
syncEvent.Parent = ReplicatedStorage

local ReplicationService = {}
local SYNC_INTERVAL = 1 / 12 -- Broadcast at 12 Hz to conserve bandwidth
local timeAccumulator = 0

type ReplicatedEnemy = {
	NetworkId: number,
	DistanceTraveled: number,
}

function ReplicationService.Init(activeEnemies: {ReplicatedEnemy})
	RunService.Heartbeat:Connect(function(dt: number)
		timeAccumulator += dt
		if timeAccumulator < SYNC_INTERVAL then
			return
		end
		timeAccumulator = 0

		local count = #activeEnemies
		if count == 0 then
			return
		end

		-- Serialize position data into flat numerical array for bandwidth efficiency
		-- Structure per enemy: [NetworkId, DistanceTraveled]
		local payload = table.create(count * 2)
		local offset = 1

		for i = 1, count do
			local enemy = activeEnemies[i]
			payload[offset] = enemy.NetworkId
			-- Round distance to 2 decimal places to optimize packing
			payload[offset + 1] = math.round(enemy.DistanceTraveled * 100) / 100
			offset += 2
		end

		syncEvent:FireAllClients(payload)
	end)
end

return ReplicationService
```

---

## Platform Pitfalls

### 1. Humanoid Architecture Bloat
*   **Problem**: Using Roblox `Humanoid` instances for enemies causes extreme performance degradation when enemy counts scale above 50 units. `Humanoids` evaluate joint collisions, state machines, stepping physics, and dynamic hip height checks every frame, triggering server CPU lag.
*   **Impact**: Server frame rate drops below 15 FPS, causing input lag, rubber-banding, and delayed damage registration.
*   **Mitigation**: Completely eliminate `Humanoid` objects from enemy instances. Use single `Anchored` `BasePart` models (or MeshParts) manipulated through direct math operations.

### 2. High-Frequency Network Event Flooding
*   **Problem**: Firing a standard `RemoteEvent` every frame for every enemy position update quickly exceeds Roblox's engine bandwidth limit (~50 KB/sec per client limit).
*   **Impact**: Network packet queues overflow, leading to high latency ($>500\text{ms}$ ping) and disconnected clients.
*   **Mitigation**:
    1. Throttle server state network replication to 10–15 Hz.
    2. Use `UnreliableRemoteEvent` instances instead of standard `RemoteEvent` instances for position synchronization (allows packet drop without stalling stream delivery).
    3. Pack state data into flat index tables instead of nested dictionary tables.

### 3. Server Trusting Client Placement Input
*   **Problem**: Passing tower placement parameters (`CFrame`, `TowerType`, `Cost`) directly from client to server without verification allows exploiters to manipulate parameters.
*   **Impact**: Exploiter places towers anywhere on the map, overlays placement structures on existing towers, spawns high-tier towers for 0 gold, or places towers directly on path tracks.
*   **Mitigation**: Treat client input purely as a *placement request*. On the server:
    *   Verify player currency balance $\ge \text{Cost}$.
    *   Perform server-side spatial query (`workspace:GetPartsInPart()` or Raycast) ensuring proposed coordinates fall inside valid placement zone bounding boxes.
    *   Validate tower spatial clearance using Axis-Aligned Bounding Box (AABB) checks against nearby towers.

### 4. Garbage Collection Thrashing inside Execution Loops
*   **Problem**: Constructing new dynamic structures (`Vector3.new()`, `CFrame.new()`, intermediate tables `{}`) inside high-frequency `Heartbeat` loops or targeting evaluations triggers high Lua heap allocation rates.
*   **Impact**: Lua Garbage Collector triggers frequent memory sweeps every few seconds, causing periodic frame-rate hitches.
*   **Mitigation**: Pre-allocate table structures using `table.create(capacity)`. Re-use static math buffers. Perform in-place operations (`Vector3:Lerp()`, `CFrame.lookAt()`) without generating unneeded temporary intermediate state structures.

### 5. Co-op Economy Scaling Collapse
*   **Problem**: Giving full kill rewards to every player or splitting raw enemy health linearly without compensation leads to balance failures. If 4 players join, spawning 4x enemy health without adjusting tower efficiency makes maps impossible; conversely, granting 100% full money to all 4 players quadruples global DPS capacity.
*   **Impact**: Solo matches are trivially easy or co-op matches become unplayable.
*   **Mitigation**: Implement controlled dynamic scaling formulas:
    *   *Health*: Scale enemy health with player count using sub-linear formulas ($HP \times [1 + (N - 1) \times 0.40]$).
    *   *Income*: Shared kill reward pools or player-specific scaled rewards ($Income_{\text{player}} = \frac{\text{BaseReward}}{N^{0.5}}$).
    *   *Player Leaver Compensation*: Re-distribute the net worth and passive income of players who disconnect across remaining active team members.

---

## Verification

### 1. Server Microprofiler Inspection
1. Open Roblox Studio, launch a local server test session with 2+ mock clients.
2. In Studio, hit `Ctrl + F6` to launch the **Microprofiler**.
3. Trigger a wave test containing at least **300 active enemies**.
4. Capture a frame dump (`Ctrl + P`).
5. Inspect the `Heartbeat` thread block:
    *   **Pass Criteria**: `Heartbeat` total server duration spends $< 2.0\text{ms}$ total per frame.
    *   **Fail Criteria**: `Heartbeat` frame time exceeds $> 5.0\text{ms}$, or large `GC` (Garbage Collection) frame pauses appear every few seconds.

```
Microprofiler Frame Analysis:
┌──────────────────────────────────────────────────────────┐
│ Heartbeat (Target: < 2.0ms)                              │
│ ┌───────────────────────┬──────────────────────────────┐ │
│ │ EnemyEngine:Stepping  │ TargetEngine:Scanning        │ │
│ │ (1.1ms)               │ (0.4ms)                      │ │
│ └───────────────────────┴──────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

### 2. Network Bandwidth Audit
1. Open Studio **Developer Console** (`F9`) and switch to the **Stats** tab.
2. Monitor **Data Receive/Send** bandwidth during active maximum enemy load (300 units).
    *   **Pass Criteria**: Total network send bandwidth remains under **$15\text{ KB/s}$**.
    *   **Fail Criteria**: Network usage spikes over **$50\text{ KB/s}$**, or incoming packet count triggers queue backpressure alerts.

### 3. Automated Automated Load Test Harness
Add a test script in `ServerScriptService` to verify engine stability under load:

```luau
-- TestHarness.server.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local EnemyEngine = require(script.Parent.EnemyEngine)

task.wait(5)
print("[TestHarness]: Starting Stress Test Strategy...")

local startTime = os.clock()
local totalSpawned = 0

-- Stress Test: Spawn 500 units sequentially
task.spawn(function()
	for i = 1, 500 do
		local enemy = EnemyEngine.SpawnEnemy(1000, 20)
		if enemy then
			totalSpawned += 1
		end
		task.wait(0.02) -- Spawn rapid stream
	end
	
	print(string.format("[TestHarness]: Completed spawning %d entities in %.2f seconds.", totalSpawned, os.clock() - startTime))
end)

-- Monitor FPS
task.spawn(function()
	while task.wait(1) do
		print(string.format("[Engine Performance Stats]: Current Server FPS: %.1f", 1 / RunService.Heartbeat:Wait()))
	end
end)
```

### 4. Low-End Device Mobile Emulation Verification
1. Click **Test** $\rightarrow$ **Device** in Studio. Select **Low-End Mobile (iPhone 8 / Generic Android)**.
2. Verify visual client frame rate during max wave density:
    *   **Pass Criteria**: Solid 60 FPS visual interpolation without stuttering or memory warnings ($<200\text{ MB}$ total Lua Heap footprint).

---

## Tuning Checklist

| Parameter | Recommended Value / Formula | Rationale / Performance Target |
| :--- | :--- | :--- |
| **Max Enemy Pool Size** | `300 - 400` instances | Prevents memory allocation spikes while providing rich wave density. |
| **Targeting Scan Cadence** | `10 Hz` (`0.1s` delay) | Scans towers at sufficient frequency without wasting frame cycles at 60 Hz. |
| **Network Sync Frequency** | `10 Hz - 15 Hz` | Keeps bandwidth footprint $< 15\text{ KB/s}$ using client interpolation. |
| **Network Serialization Protocol** | `UnreliableRemoteEvent` | Prevents packet loss stall issues during path streaming updates. |
| **Enemy Physics Profile** | `Anchored = true`, `CanCollide = false`, `CanTouch = false`, `CanQuery = false` | Excludes entities completely from Roblox internal spatial broadphase physics structures. |
| **Distance Comparison Operator** | Fast Squared Distance (`(P1 - P2).SqMagnitude`) | Removes costly `math.sqrt` floating point calls inside targeting calculation loops. |
| **Wave Base HP Growth** | $HP(W) = HP_0 \times (1 + 0.15 \times (W - 1)) \times 1.06^{(W - 1)}$ | Provides ideal hybrid linear-exponential difficulty scaling curves. |
| **Co-op Health Multiplier** | $HP_{\text{coop}} = HP \times (1 + (N_{\text{players}} - 1) \times 0.40)$ | Prevents solo content trivialization while keeping 4-player co-op balanced. |
| **Base Tower Sell Ratio** | `0.50` ($50\%$) to `0.75` ($75\%$) | Recovers initial investment without enabling full refund exploit swapping. |
| **Upgrade Cost Growth Factor** | $\text{Cost}(L) = \text{BaseCost} \times (1.65)^{(L - 1)}$ | Controls tower power progression curve across higher wave numbers. |
| **Target Server Frame Rate** | `60.0 FPS` ($< 2.0\text{ms}$ Heartbeat spend) | Sustained frame rate performance budget for server hardware. |
