---
name: roblox-npc-patrol-aggro
description: Implements scalable NPC patrol routes, line-of-sight perception, threat-based aggro tables, leashing algorithms, and horror-game fairness systems in Luau for Roblox server scripts. Use when building enemy AI, stealth guards, or horror monsters.
---

## When to Use

Use this skill when building non-player character (NPC) systems in Roblox that require intelligent spatial navigation, target detection, persistent threat tracking, dynamic combat/stealth state transitions, or fairness-constrained monster behavior.

### Primary Use Cases
* **Survival Horror Monsters:** Single or low-count entities tracking players via sight and sound, requiring strict fairness constraints, grace periods, line-of-sight visual validation, and minimum ambient light guarantees.
* **Tactical Stealth Guards:** Enemies with defined vision cones, hearing radii, alert states (Idle -> Suspicious -> Searching -> Combat), and cross-NPC alert networks.
* **Action RPG / Dungeon Crawler Mobs:** Multi-target threat tables (aggro tables), leash boundaries to prevent map dragging, reset health behaviors, and pathfinding around complex dynamic terrain.
* **Open-World Patrol Networks:** NPCs cycling through static spatial node graphs, dynamically computing pathfinding segments, and handling stuck states gracefully.

### When NOT to Use
* **Client-Only Visual Crowds:** For ambient background characters with no gameplay impact, use client-rendered position interpolation or Instanced Rendering without server AI state machines.
* **Massive Swarm AI (>100 active units):** Standard `Humanoid` + `PathfindingService` + Raycast setups overhead will saturate server CPU ticks. Use custom bulk spatial hashing with minimal vector math and custom physics/movement primitives instead.
* **Fixed Turrets / Static Hazards:** Do not build full state machines or pathfinding for immobile hazards. Use simple spatial overlap queries (`Workspace:GetPartBoundsInRadius` or fast dot-product checks) on a localized frame loop.

---

## Core Principles

### 1. Server-Authoritative State & Deterministic Staggering
All gameplay-critical AI logic—such as threat levels, target selection, path recalculation, and state transitions—must execute on the server. To avoid micro-stuttering and CPU spikes when handling multiple NPCs, never update perception and pathfinding for every NPC on the exact same frame. Stagger updates across frames using a global tick scheduler or staggered module runner.

### 2. Strict Staggered Raycast & Perception Budgets
Line-of-sight (LOS) checking requires raycasting (`Workspace:Raycast`). Raycasts are computationally expensive when invoked across dozens of NPCs per frame. 
* **Budget Rule:** Limit global server-side AI raycasts to a maximum budget (e.g., 50–100 raycasts per frame total across all active NPCs).
* **Per-NPC Rate:** Evaluate perception per NPC every `0.1` to `0.25` seconds (5 to 10 Hz) rather than every `RunService.Heartbeat` tick (60 Hz).
* **Distance Cull:** Never execute a raycast to a player who is outside the NPC’s maximum perception distance.

### 3. Three-Tiered Perception Pipeline
Process targets through three filtering layers to eliminate unnecessary math and physical queries as early as possible:
1. **Broadphase (Distance Check):** Magnitude check between `NPC.PrimaryPart.Position` and target `BasePart.Position`. Eliminate targets beyond `MaxPerceptionRadius`.
2. **Midphase (Vision Cone & Sound Check):** 
   * *Sight:* Compute the dot product between the NPC's forward vector (`LookVector`) and the vector pointing toward the target. Check if the resulting angle lies within the Half-Field-Of-View angle (`cos(FOV / 2)`).
   * *Hearing:* Check if target emitted a sound event within `HearingRadius`, scaled by player movement state (crouching vs. running).
3. **Narrowphase (Line of Sight Raycast):** Cast a single ray from the NPC's eye position to the target's primary posture points (e.g., Head, HumanoidRootPart). Check for environmental occlusion.

### 4. Threat-Based Aggro Tables & Hysteresis
Avoid abrupt target switching ("target flickering") by using a weighted Aggro/Threat Table.
* Each target maintains a numerical threat score.
* Threat increases via direct sight time, close proximity, sound volume, or damage dealt.
* Threat decays exponentially or linearly over time when out of sight.
* **Hysteresis Threshold:** An NPC will only switch from Target A to Target B if Target B's threat exceeds Target A's threat by a buffer ratio (e.g., `ThreatB > ThreatA * 1.25`).

### 5. Leashing, Territory Boundaries, and Resets
NPCs must have strict leash zones defined by a maximum radius from their home spawn or an enclosed polygon zone.
* **Soft Leash:** NPC receives a speed penalty or increased threat decay when moving outside the zone.
* **Hard Leash:** When the NPC exceeds `MaxLeashDistance` or stays outside the leash zone for longer than `MaxLeashTime`, wipe the threat table, disable target acquisition, enable invulnerability (optional), and force a direct pathfinding path back to the spawn origin.

### 6. Spatial Alert Propagation
When an NPC transitions to an alerted or combat state, it emits a spatial alert event to nearby allies.
* Use `Workspace:GetPartBoundsInRadius` or custom spatial hash grids to find allied NPCs within `AlertPropagationRadius`.
* Boost target threat in nearby allies so they join combat without needing direct line-of-sight immediately.

### 7. Horror Monster Tuning, Telemetry, and Perceptual Fairness
A horror monster that instantly kills a player the millisecond a foot pixel peeks around a wall feels unresponsive and unfair.
* **Fairness Limits:** Implement a sight *grace period* (e.g., 0.4s – 0.8s of sustained line-of-sight before the monster transitions from `Searching` to full `Sprint Chase`).
* **Velocity Limits:** Monster chase speed should rarely exceed player sprint speed by more than 10–15% unless there are predictable escape/hide mechanics.
* **Visible-Light Floor:** Always maintain a non-zero minimum ambient/directional light floor in horror environments so players can navigate without relying entirely on pure blackness guesswork. If a room is pitch black, provide a flashlight or visual silhouette mechanism.
* **Audio Telephony:** Monsters must emit distinct, directional sound cues (footsteps, breathing, roar) before entering an attack phase.

---

## Workflow

```
       +-------------------------------------------------------+
       |               1. Setup Spatial Nodes                  |
       |  - Place Attachment/Part Nodes in Workspace           |
       |  - Build connections or index via sequential folder   |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |             2. Initialize State Machine               |
       |  - Define states: Idle, Patrol, Suspicious, Chase,    |
       |    Search, Returning                                  |
       |  - Set Network Ownership to Server (nil)              |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |         3. Register with Staggered Scheduler          |
       |  - Assign tick offset to balance CPU budget           |
       |  - Setup RaycastParams (Exclude NPC's own model)      |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |           4. Execute Perception Pipeline              |
       |  - Broadphase: Magnitude check                        |
       |  - Midphase: Dot product (FOV) + Sound radius          |
       |  - Narrowphase: Raycast to target Head/Root           |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |         5. Evaluate Threat & State Transition         |
       |  - Apply delta threat (Sight/Sound/Damage)            |
       |  - Apply Hysteresis for target selection              |
       |  - Check Leash limits -> Trigger Return if breached   |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |             6. Execute Navigation Action              |
       |  - High Threat: MoveTo / PathfindingService to target  |
       |  - Low Threat: Patrol along Node Graph                |
       |  - Returning: Reset health, move to Home Position     |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |       7. Propagate Alerts & Apply Horror Tuning       |
       |  - Broadcast to allies within radius                  |
       |  - Enforce grace periods & directional sound cues     |
       +-------------------------------------------------------+
```

### Step 1: Spatial Nodes & Patrol Graph Construction
1. Create a `Folder` in `Workspace` named `PatrolRoutes`.
2. Inside, create sub-folders for each route (e.g., `Route_A`). Place `Part` or `Attachment` objects representing path points.
3. Order nodes using an attribute `Order` (number) or by naming convention (`Node_1`, `Node_2`, `Node_3`).
4. Validate that nodes are placed in walkable locations and avoid tight dynamic geometry traps.

### Step 2: Initialize NPC State & Network Ownership
1. Instantiate the NPC model on the server.
2. Call `PrimaryPart:SetNetworkOwner(nil)` to enforce server physics control and prevent client-side latency exploits or physics hijacking.
3. Configure the `Humanoid` properties:
   * Disable unnecessary states: `Humanoid:SetStateEnabled(Enum.HumanoidStateType.Climbing, false)`, `Humanoid:SetStateEnabled(Enum.HumanoidStateType.Swimming, false)`.
   * Set `Humanoid.AutoRotate = true`.

### Step 3: Register with Staggered Scheduler
1. Maintain a central script managing an array of registered NPCs.
2. Group NPCs into update buckets (e.g., 4 buckets updated on alternating frames) or assign a dynamic timer (`lastUpdateTimestamp`) so each NPC updates its perception every `0.1`–`0.2` seconds.
3. Create a pre-allocated `RaycastParams` instance per NPC. Set `FilterType = Enum.RaycastFilterType.Exclude` and assign `RaycastParams.FilterObjects = {npcModel}`.

### Step 4: Execute Perception Pipeline
1. **Broadphase:** Iterate through `Players:GetPlayers()`. For each player character:
   * Check if character exists, has a valid `Humanoid` with `Health > 0`, and a `HumanoidRootPart`.
   * Measure `(targetPosition - npcPosition).Magnitude`. If `distance > SightRadius`, reject immediately.
2. **Midphase:**
   * Compute normalized direction: `dirToTarget = (targetPosition - eyePosition).Unit`.
   * Compute dot product: `dot = forwardVector:Dot(dirToTarget)`.
   * Compare `dot` against `math.cos(math.rad(FOVAngle / 2))`. If inside cone, target is candidate for vision.
   * Check hearing: If player is running or making noise within `HearingRadius`, mark candidate for hearing detection even if outside FOV.
3. **Narrowphase:**
   * Perform `Workspace:Raycast(eyePosition, targetPosition - eyePosition, raycastParams)`.
   * Inspect `RaycastResult`. If `Result.Instance` is a descendant of the target character, LOS is confirmed. If it hits static geometry (terrain, walls), target is occluded.

### Step 5: Evaluate Aggro Table & Leash Limits
1. If LOS confirmed: Increase threat: `Threat += GainRate * dt`.
2. If target obscured: Decay threat: `Threat -= DecayRate * dt`.
3. If target damaged NPC: `Threat += DamageAmount * DamageMultiplier`.
4. Check Distance from `HomePosition`:
   * If `(npcPosition - HomePosition).Magnitude > MaxLeashDistance`, set state to `RETURNING`. Clear threat table.
5. Select top threat target if `TopThreat > CurrentTargetThreat * 1.25`.

### Step 6: Navigation Execution & Pathfinding
1. **Patrol State:** Move to current waypoint using `Humanoid:MoveTo()`. Listen to `Humanoid.MoveToFinished:Wait()` or tick checks. On arrival, wait for `IdleTime` then select next waypoint index.
2. **Chase State:** If direct line of sight exists and distance is short, call `Humanoid:MoveTo(targetPosition)` directly. If target is behind cover or far away, compute path using `PathfindingService:CreatePath()` and navigate through `Path:GetWaypoints()`.
3. **Stuck Handling:** Monitor `HumanoidRootPart.AssemblyLinearVelocity.Magnitude`. If moving < 0.5 studs/sec while `MoveTo` is active for over 1 second, force a jump `Humanoid.Jump = true` or recalculate path.

### Step 7: Apply Horror & Fairness Limits
1. Enforce `GracePeriod` timer (e.g., 0.5s) when transitioning from `SUSPICIOUS` to `CHASE`.
2. Ensure environmental minimum illumination (`Lighting.Ambient` or local `PointLight` attached to monster) is present so the monster is visible as a shadow or silhouette before killing the player.
3. Trigger alerting sounds via 3D `Sound` objects parented to the monster's head before initiating sprint phase.

---

## Luau Patterns

### Pattern 1: Staggered Line-of-Sight Perception & Threat Evaluator

```luau
--!strict
-- ServerScriptService/NPCPerceptionEngine.luau

local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

export type TargetData = {
	Player: Player,
	Character: Model,
	RootPart: BasePart,
	Threat: number,
	LastSeenTimestamp: number,
	HasLOS: boolean,
}

export type NPCConfig = {
	SightRadius: number,
	FOVAngleDegrees: number,
	HearingRadius: number,
	ThreatGainRate: number,
	ThreatDecayRate: number,
	HysteresisMultiplier: number,
}

local NPCPerceptionEngine = {}
NPCPerceptionEngine.__index = NPCPerceptionEngine

function NPCPerceptionEngine.new(npcModel: Model, config: NPCConfig)
	local head = npcModel:FindFirstChild("Head") :: BasePart?
	local root = npcModel:FindFirstChild("HumanoidRootPart") :: BasePart?
	assert(head and root, "NPC Model missing Head or HumanoidRootPart")

	local raycastParams = RaycastParams.new()
	raycastParams.FilterType = Enum.RaycastFilterType.Exclude
	raycastParams.FilterObjects = {npcModel}
	raycastParams.IgnoreWater = true

	local self = setmetatable({
		_npcModel = npcModel,
		_head = head,
		_root = root,
		_config = config,
		_raycastParams = raycastParams,
		_targets = {} :: { [Player]: TargetData },
		_currentTarget = nil :: TargetData?,
	}, NPCPerceptionEngine)

	return self
end

function NPCPerceptionEngine:EvaluatePerception(dt: number): TargetData?
	local npcEyePos = self._head.Position
	local npcLookVector = self._head.CFrame.LookVector
	local minDot = math.cos(math.rad(self._config.FOVAngleDegrees / 2))

	for _, player in Players:GetPlayers() do
		local char = player.Character
		if not char then continue end

		local targetRoot = char:FindFirstChild("HumanoidRootPart") :: BasePart?
		local targetHead = char:FindFirstChild("Head") :: BasePart?
		local humanoid = char:FindFirstChildOfClass("Humanoid")

		if not targetRoot or not targetHead or not humanoid or humanoid.Health <= 0 then
			if self._targets[player] then
				self._targets[player] = nil
			end
			continue
		end

		local targetData = self._targets[player] or {
			Player = player,
			Character = char,
			RootPart = targetRoot,
			Threat = 0,
			LastSeenTimestamp = 0,
			HasLOS = false,
		}

		local toTarget = targetRoot.Position - npcEyePos
		local distance = toTarget.Magnitude
		local isCandidate = false
		local isHeard = false

		-- 1. Broadphase: Distance check
		if distance <= self._config.SightRadius then
			-- 2. Midphase: Vision Cone
			local dirToTarget = toTarget.Unit
			local dot = npcLookVector:Dot(dirToTarget)
			if dot >= minDot then
				isCandidate = true
			end
		end

		-- Midphase: Hearing Check (Alternative candidate path)
		if not isCandidate and distance <= self._config.HearingRadius then
			-- Check if player is moving at normal/sprint speed
			if targetRoot.AssemblyLinearVelocity.Magnitude > 8 then
				isCandidate = true
				isHeard = true
			end
		end

		-- 3. Narrowphase: Raycast Line-of-Sight
		local hasLOS = false
		if isCandidate then
			local rayDestination = if isHeard then targetRoot.Position else targetHead.Position
			local rayDir = rayDestination - npcEyePos
			local result = Workspace:Raycast(npcEyePos, rayDir, self._raycastParams)

			if result and result.Instance:IsDescendantOf(char) then
				hasLOS = true
			end
		end

		-- Update Threat Score
		targetData.HasLOS = hasLOS
		if hasLOS then
			targetData.LastSeenTimestamp = os.clock()
			-- Closer targets gain threat faster
			local distanceFactor = 1 - (distance / self._config.SightRadius)
			targetData.Threat += (self._config.ThreatGainRate * (1 + distanceFactor)) * dt
		else
			targetData.Threat = math.max(0, targetData.Threat - (self._config.ThreatDecayRate * dt))
		end

		if targetData.Threat > 0 then
			self._targets[player] = targetData
		else
			self._targets[player] = nil
		end
	end

	-- Target Selection with Hysteresis
	local highestThreatTarget: TargetData? = nil
	local highestThreat = 0

	for _, data in self._targets do
		if data.Threat > highestThreat then
			highestThreat = data.Threat
			highestThreatTarget = data
		end
	end

	if highestThreatTarget then
		if self._currentTarget == nil then
			self._currentTarget = highestThreatTarget
		elseif highestThreatTarget ~= self._currentTarget then
			local currentThreat = self._currentTarget.Threat
			-- Apply Hysteresis buffer to avoid flickering
			if highestThreatTarget.Threat > currentThreat * self._config.HysteresisMultiplier then
				self._currentTarget = highestThreatTarget
			end
		end
	else
		self._currentTarget = nil
	end

	return self._currentTarget
end

return NPCPerceptionEngine
```

---

### Pattern 2: Pathfinding Execution, Leashing, and Alert Propagation

```luau
--!strict
-- ServerScriptService/NPCController.luau

local PathfindingService = game:GetService("PathfindingService")
local Workspace = game:GetService("Workspace")

type State = "Idle" | "Patrol" | "Chase" | "Returning"

local NPCController = {}
NPCController.__index = NPCController

function NPCController.new(model: Model, patrolNodes: {BasePart}, homePosition: Vector3)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart
	assert(humanoid and root, "NPC Model requires Humanoid and HumanoidRootPart")

	-- Enforce server network ownership
	root:SetNetworkOwner(nil)

	local self = setmetatable({
		_model = model,
		_humanoid = humanoid,
		_root = root,
		_patrolNodes = patrolNodes,
		_homePosition = homePosition,
		_currentPatrolIndex = 1,
		_state = "Idle" :: State,
		_maxLeashDistance = 120,
		_path = PathfindingService:CreatePath({
			AgentRadius = 3,
			AgentHeight = 6,
			AgentCanJump = true,
			WaypointSpacing = 4,
		}),
	}, NPCController)

	return self
end

function NPCController:UpdateNavigation(targetPart: BasePart?, currentThreat: number)
	local currentPos = self._root.Position
	local distanceFromHome = (currentPos - self._homePosition).Magnitude

	-- Enforce Leash Constraint
	if distanceFromHome > self._maxLeashDistance and self._state ~= "Returning" then
		self._state = "Returning"
		self:_alertNearbyAllies(100) -- Alert allies before retreating
	end

	if self._state == "Returning" then
		if distanceFromHome < 8 then
			self._state = "Idle"
		else
			self:_moveToDirectOrPath(self._homePosition)
		end
		return
	end

	-- State Machine Logic
	if targetPart and currentThreat > 10 then
		self._state = "Chase"
		self:_moveToDirectOrPath(targetPart.Position)
	else
		self._state = "Patrol"
		self:_executePatrol()
	end
end

function NPCController:_moveToDirectOrPath(destination: Vector3)
	local origin = self._root.Position
	local distance = (destination - origin).Magnitude

	-- If close and clear, simple MoveTo (saves Pathfinding CPU)
	if distance < 25 then
		self._humanoid:MoveTo(destination)
		return
	end

	-- Compute Pathfinding for long distances or obstructed paths
	local success, err = pcall(function()
		self._path:ComputeAsync(origin, destination)
	end)

	if success and self._path.Status == Enum.PathStatus.Success then
		local waypoints = self._path:GetWaypoints()
		if #waypoints > 1 then
			-- Move to next immediate waypoint
			local nextWaypoint = waypoints[2]
			if nextWaypoint.Action == Enum.PathWaypointAction.Jump then
				self._humanoid.Jump = true
			end
			self._humanoid:MoveTo(nextWaypoint.Position)
		end
	else
		-- Fallback simple move if path computation fails
		self._humanoid:MoveTo(destination)
	end
end

function NPCController:_executePatrol()
	if #self._patrolNodes == 0 then return end

	local targetNode = self._patrolNodes[self._currentPatrolIndex]
	local dist = (self._root.Position - targetNode.Position).Magnitude

	if dist < 4 then
		-- Advance to next patrol point
		self._currentPatrolIndex = (self._currentPatrolIndex % #self._patrolNodes) + 1
	else
		self._humanoid:MoveTo(targetNode.Position)
	end
end

function NPCController:_alertNearbyAllies(alertRadius: number)
	local overlapParams = OverlapParams.new()
	overlapParams.FilterType = Enum.RaycastFilterType.Include
	
	-- Query workspace for nearby NPC models tagged in a specific folder or group
	local spatialResults = Workspace:GetPartBoundsInRadius(self._root.Position, alertRadius)
	for _, part in spatialResults do
		local ancestorModel = part:FindFirstAncestorOfClass("Model")
		if ancestorModel and ancestorModel ~= self._model then
			local allyHumanoid = ancestorModel:FindFirstChildOfClass("Humanoid")
			if allyHumanoid then
				-- Trigger custom BindableEvent or attribute on ally NPC model
				ancestorModel:SetAttribute("AggroAlertPosition", self._root.Position)
			end
		end
	end
end

return NPCController
```

---

## Platform Pitfalls

### 1. Network Ownership Hijacking
* **Problem:** If an NPC’s primary part network ownership defaults to dynamic assignment, Roblox will assign ownership to the nearest client. The client can then spoof physics, freeze the NPC, or introduce unhandled latency.
* **Fix:** Always explicitly set network ownership to the server immediately after spawning the model: `npc.PrimaryPart:SetNetworkOwner(nil)`.

### 2. PathfindingService Memory Leaks & Path Stalls
* **Problem:** Calling `PathfindingService:CreatePath()` repeatedly inside a 60 Hz loop creates significant GC pressure and performance stalls.
* **Fix:** Cache and reuse a single `Path` instance per NPC. Only compute new paths (`ComputeAsync`) at bounded time intervals (e.g., max once every `0.5` seconds per NPC) or when the target moves a threshold distance away (e.g., > 10 studs from previous path endpoint).

### 3. Raycast Self-Collision & Accessory Occlusion
* **Problem:** Raycasts hit the NPC’s own hitboxes, sword handles, or target player accessories (hats, cloaks), resulting in false-negative Line-of-Sight failures.
* **Fix:** Always add the NPC model to the `RaycastParams.FilterObjects` table. Set `RaycastParams.FilterType = Enum.RaycastFilterType.Exclude`. Raycast against specific target body parts (`Head`, `HumanoidRootPart`) rather than un-scoped accessory geometry.

### 4. The Humanoid 8-Second MoveTo Timeout Trap
* **Problem:** Roblox's `Humanoid:MoveTo()` automatically times out and halts character movement after 8 seconds if the target point has not been reached.
* **Fix:** Re-issue `Humanoid:MoveTo()` calls periodically within your control loop before the 8-second threshold expires, or listen to `Humanoid.MoveToFinished` and re-evaluate movement commands immediately.

### 5. Unbounded CPU Saturation from Unstaggered Heartbeat Loops
* **Problem:** Running LOS calculations and Pathfinding updates for 30+ NPCs inside individual `RunService.Heartbeat` connections causes severe server tick rate drops (dropping below 60 FPS down to 15-20 FPS).
* **Fix:** Register all active NPCs into a single central AI Scheduler. Process a fixed sub-slice of NPCs per frame (e.g., process `N / 4` NPCs each frame over a 4-frame rotating cycle).

### 6. Desynchronized Dynamic Lighting Floor in Horror Games
* **Problem:** Server logic assumes a player is hidden in total darkness, but client settings (graphics quality, local scripts, post-processing shaders, color correction) render the room fully visible to the player, ruining stealth immersion and creating unfair deaths.
* **Fix:** Ensure room illumination is backed by real Light objects (`PointLight`, `SurfaceLight`) or mandatory client atmosphere settings. Treat light as a gameplay object: evaluate player exposure by checking distance to nearby active light sources on both server and client.

---

## Verification

### 1. Studio Visual Debuggers
Construct debug visualizers in Studio using `Beam` or `LineHandleAdornment` objects to render vision cones, raycast vectors, and leash boundaries in real time.

```luau
-- Visualizer Helper Snippet (Debug Mode Only)
local function DrawDebugRay(origin: Vector3, target: Vector3, hit: boolean)
	local rayPart = Instance.new("Part")
	rayPart.Anchored = true
	rayPart.CanCollide = false
	rayPart.Size = Vector3.new(0.1, 0.1, (target - origin).Magnitude)
	rayPart.CFrame = CFrame.lookAt(origin, target) * CFrame.new(0, 0, -rayPart.Size.Z / 2)
	rayPart.Color = if hit then Color3.fromRGB(0, 255, 0) else Color3.fromRGB(255, 0, 0)
	rayPart.Material = Enum.Material.Neon
	rayPart.Parent = Workspace.CurrentCamera
	game:GetService("Debris"):AddItem(rayPart, 0.1)
end
```

### 2. Microprofiler Tagging
Wrap critical perception and pathfinding loops in `debug.profilebegin` and `debug.profileend` tags.
* Open the Roblox Studio Microprofiler (`Ctrl + F6`).
* Search for your custom tags (e.g., `NPC_Perception_Pipeline`, `NPC_Pathfinding_Compute`).
* Verify that total frame execution time for all AI scripts combined remains well under **2.0 milliseconds** per frame budget.

### 3. Stress Tests & Metric Logging
Set up a stress testing benchmark script to validate performance scalability:
1. Spawn 25, 50, and 75 active NPCs in a complex Studio test place.
2. Measure server heartbeats (`Workspace:GetRealPhysicsFPS()` and server script execution stats).
3. Log the following metrics over a 5-minute stress test run:
   * **Raycasts per Second:** Should stay below `1000` total across all server scripts.
   * **Pathfinding Computations per Second:** Should stay below `30` total across all server scripts.
   * **Server FPS:** Must remain at a stable `60.0 FPS`.

### 4. Horror Monster Fairness Validation Protocol
Perform manual playtests with a recorded frame capture tool to verify fairness limits:
* **Detection Grace Window Check:** Stand in clear LOS of the monster. Ensure the delay between the monster playing an alert audio cue and initiating movement is at least `0.5` seconds.
* **Break-LOS Escape Window Check:** Break line-of-sight around a corner. Verify the monster continues to the last known position rather than instantly tracking through walls.
* **Minimum Light Floor Navigation:** Turn off flashlights and verify that all hallway escape paths retain a minimum visual contrast floor (e.g., non-zero ambient light or visible silhouette backlighting) allowing successful player navigation.

---

## Tuning Checklist

### 1. Parameter Matrix by Game Genre

| Parameter | Survival Horror Monster | Tactical Stealth Guard | Action RPG Mob |
| :--- | :--- | :--- | :--- |
| **Sight Radius** | `40 – 60 studs` | `70 – 100 studs` | `35 – 50 studs` |
| **FOV Angle** | `70° – 90°` | `110° – 130°` | `140° – 180°` |
| **Hearing Radius** | `30 – 50 studs` | `20 – 40 studs` | `15 – 25 studs` |
| **Perception Refresh Rate** | `0.1s (10 Hz)` | `0.15s (~6.6 Hz)` | `0.25s (4 Hz)` |
| **Threat Gain Rate** | `50 pts/sec` | `30 pts/sec` | `100 pts/sec (Fast)` |
| **Threat Decay Rate** | `15 pts/sec` | `10 pts/sec` | `40 pts/sec` |
| **Hysteresis Ratio** | `1.1x` | `1.3x` | `1.2x` |
| **Grace Period** | `0.6s – 1.0s` | `0.4s – 0.6s` | `0.0s – 0.2s` |
| **Max Leash Radius** | `150 studs (or map-wide)` | `80 studs` | `40 studs` |
| **Movement Speed Ratio** | `1.05x Player Speed` | `0.85x Player Speed` | `0.9x Player Speed` |

### 2. Difficulty Scaling Protocol
* **Step 1: Base Configuration Tuning**
  * Start with `SightRadius = 50`, `FOV = 90°`, and `Speed = PlayerSpeed * 0.9`. Test with basic playtesters.
* **Step 2: Adjust Grace Period Before Speed**
  * If the monster feels too easy, decrease the detection `GracePeriod` (e.g., from `0.8s` to `0.4s`) before increasing movement speed. Speed increases often create un-fun, unavoidable deaths.
* **Step 3: Line-of-Sight Occlusion Verification**
  * Verify that map cover objects (crates, pillars, walls) are tagged correctly and block raycasts properly. Ensure collision groups do not ignore LOS raycast channels.
* **Step 4: Sound Cue Calibration**
  * Set audio `RollOffMaxDistance` equal to `HearingRadius`. A player who can hear the monster's footsteps must be within the monster's maximum hearing range, creating reciprocal audio feedback.
* **Step 5: Dynamic Light Floor Final Audit**
  * Inspect the map under lowest graphics settings (`GraphicsMode = Manual`, `QualityLevel = Level 01`). Verify that no pathing area drops to total pitch-black zero luminance unless explicitly intended as an absolute instant-fail mechanic.
