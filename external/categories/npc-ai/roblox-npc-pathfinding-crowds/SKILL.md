---
name: roblox-npc-pathfinding-crowds
description: Implements scalable NPC navigation and crowd movement in Roblox using PathfindingService, path budgeting, kinematic steering, and obstacle handling.
---

## When to Use

Use this skill when designing non-player characters (NPCs) that must navigate dynamic, complex, or crowded environments on the Roblox platform. 

### Decision Matrix: Choosing Navigation Architecture

| Scenario | Recommended Approach | Performance Target |
| :--- | :--- | :--- |
| **1–15 Intelligent Agents** (e.g., boss enemies, tactical shooters, stealth guards) | Full `PathfindingService` with path smoothing, dynamic replanning, and Humanoid physics | Server step < 2 ms |
| **16–60 Medium-Density NPCs** (e.g., zombie waves, village inhabitants, dungeon mobs) | Centralized, budgeted `PathfindingService` queue, shared corridor paths, and kinematic local avoidance | Server step < 4 ms |
| **60–250+ Large Crowds** (e.g., RTS units, stadium crowds, swarm runners) | Spatial hash vector fields / flow fields, context steering, zero `PathfindingService` per agent, stripped non-Humanoid assemblies | Client/Server step < 3 ms |
| **Open Line-of-Sight Chasers** (e.g., dogs, open-field melee units) | Direct Raycast verification + Steering Behaviors (Seek, Arrive, Separate). Bypass NavMesh entirely | Negligible CPU cost |

### Core Decision Rules

1. **Do not use `PathfindingService:ComputeAsync()` per frame or per NPC.** Computing paths synchronously or without a global rate limiter will exhaust worker threads and cause server heartbeat drops.
2. **Do not rely on the Roblox physics engine for crowd separation.** Putting 50 Humanoids in close proximity with default collision geometries causes an explosion in narrow-phase contact constraints, destroying frame rates.
3. **If an NPC has unbroken raycast line-of-sight to its target across flat terrain, skip NavMesh pathfinding completely.** Transition to a local steering controller (Seek/Arrive).
4. **If an NPC is further than 150 studs from any player and not interacting with the game state, put its navigation to sleep.** Throttle its logic to 1 Hz or suspend simulation entirely.

---

## Core Principles

### 1. PathfindingService is a Macro Solver, Not a Local Controller
`PathfindingService` generates a coarse chain of `PathWaypoint` instances across the global static NavMesh. It is blind to fast-moving dynamic obstacles, transient agents, and rapid player movement. 
* Use `PathfindingService` strictly to determine the **topological corridor** (which doorway to take, which staircase to climb).
* Use **local steering behaviors** (raycast whiskers, kinematic separation forces) to handle dynamic obstacles and peer agents along that corridor.

### 2. The Heavy Cost of Humanoid Physics
The default Roblox `Humanoid` is an expensive multi-state physics simulation. It continuously evaluates internal raycasts for floor detection, manages ragdoll constraints, calculates limb motor states, and fires physics events.
* For crowds of 20+, disable unnecessary Humanoid states using `Humanoid:SetStateEnabled()`:
  * `Enum.HumanoidStateType.Climbing` = false
  * `Enum.HumanoidStateType.Swimming` = false
  * `Enum.HumanoidStateType.Ragdoll` = false
  * `Enum.HumanoidStateType.FallingDown` = false
  * `Enum.HumanoidStateType.Flying` = false
* For crowds of 60+, discard the `Humanoid` entirely. Build custom kinematic assemblies using `AnimationController` for skeletal animation and move the `RootPart` via `AssemblyLinearVelocity` or manual CFrame updates in `RunService.PreSimulation`.

### 3. Asynchronous Compute Budgeting
`Path:ComputeAsync()` runs asynchronously off the main thread, but Roblox caps internal pathfinding worker capacity. Uncontrolled calls queue up, causing latency spikes where compute requests take seconds to return.
* Enforce a hard global ceiling: **maximum 5 to 8 `ComputeAsync` calls per server frame**.
* Buffer requests in a priority queue sorted by distance to the nearest active player and agent importance.

### 4. Stale Paths and Dynamic Replanning Triggers
A path becomes stale the moment:
* A `PathfindingModifier` or Part blocks a waypoint ahead.
* The target moves further than a threshold distance (e.g., 8–12 studs) from the destination waypoint.
* The NPC's actual position drifts significantly off the waypoint path.
* Dynamic doors open or close along the path.

Instead of recomputing the full path continuously, listen to `Path.Blocked` and check line-of-sight. When blocked, attempt a short, local detour raycast before throwing away the path.

### 5. Kinematic Separation Over Rigid Collisions
Roblox Assemblies configured with physical collisions push against each other through rigid-body contact penalties. In crowds, this results in jittering, launching into the air, and severe physics lag.
* Set NPC-to-NPC collision to **Disabled** using `CollisionGroups`.
* Enforce separation mathematically using a lightweight **2D Spatial Hash Grid** and apply soft radial push vectors during movement integration.

---

## Workflow

### Step 1: Geometry and NavMesh Setup
1. Define clear navigation boundaries. Set `CanPathfind = false` on small props, foliage, fine decorative trim, and debris that NPCs should ignore.
2. Place `PathfindingModifier` instances inside special zones:
   * **Doors/Gates:** Add a modifier with a custom `ModifierId` (e.g., `"Door"`). When closed, set its path cost high (e.g., `Cost = 100`) or set `PassThrough = false`. When open, set `Cost = 1` or `PassThrough = true`.
   * **Hazard zones (lava, water, traps):** Set `Cost = 50` so paths naturally route around them unless no alternative exists.
3. Define consistent agent dimensions in your central configuration:
   ```luau
   local AGENT_PARAMS = {
       AgentRadius = 2.5,
       AgentHeight = 5.0,
       AgentCanJump = true,
       AgentCanClimb = false,
       WaypointSpacing = 6.0,
       Costs = {
           Door = 1.0,
           Hazard = 50.0,
       }
   }
   ```

### Step 2: Establish the Central Pathfinding Queue
Never allow individual NPC scripts to independently call `ComputeAsync`. 
1. Create a `NavigationManager` module on the server.
2. Initialize an internal priority queue.
3. Every frame in `RunService.PostSimulation` (or a dedicated tick loop), pop up to `MAX_COMPUTES_PER_TICK` (default: 3–5) from the queue.
4. Return results via Luau promises or internal thread resumption.

### Step 3: Path Computation and Failure Handling
When handling `Path:ComputeAsync()`:
1. Always wrap in `pcall`. Network interruptions, invalid coordinates (NaN or off-bounds), or internal engine timeouts will throw runtime exceptions.
2. Inspect `Path.Status`:
   * `Enum.PathStatus.Success`: Extract waypoints using `Path:GetWaypoints()`.
   * `Enum.PathStatus.NoPath`: Fallback immediately. Do not thrash-recompute. Enter an idle state, step toward the target using raycast fallback, or wait 1.5–3.0 seconds.
3. Strip or smooth unnecessary waypoints. When two non-adjacent waypoints have clear line-of-sight, drop the intermediate waypoints to eliminate jagged zig-zagging.

### Step 4: Waypoint Consumption and Traversal Loop
1. Set the initial waypoint index to `2` (index `1` is the agent's current location).
2. Command the agent toward the waypoint:
   * **Humanoid:** Call `Humanoid:MoveTo(waypoint.Position)`. If `waypoint.Action == Enum.PathWaypointAction.Jump`, set `Humanoid.Jump = true`.
   * **Kinematic Model:** Compute direction vector `(waypoint.Position - currentPosition).Unit` and assign `RootPart.AssemblyLinearVelocity`.
3. Monitor progress using distance thresholds. Advance to the next waypoint when the agent is within `WaypointRadius` (typically 2.0–3.5 studs) of the target waypoint. **Do not rely solely on `Humanoid.MoveToFinished:Wait()`**, as it contains an 8-second internal timeout that freezes movement if an agent hangs on an edge.
4. Implement stuck detection: If the agent travels less than 0.5 studs over 0.5 seconds while attempting to move, trigger an evasive jump, side-step, or immediate path recomputation.

### Step 5: Dynamic Local Obstacle Avoidance
While navigating between waypoints, project 3 forward raycasts (whiskers):
* Center ray: agent diameter forward.
* Left ray: 30 degrees outward, 75% length.
* Right ray: 30 degrees outward, 75% length.

If a whisker hits a dynamic obstacle (a crate, a player, or a vehicle not baked into NavMesh), generate a steering correction vector perpendicular to the hit surface normal and blend it into the movement vector.

### Step 6: Kinematic Crowd Separation
1. Register all active NPC positions into a **Spatial Hash Grid** updated every frame or every other frame (30 Hz).
2. When calculating an NPC's frame velocity:
   * Query nearby agents in the same or adjacent hash cells.
   * For each neighbor within `SeparationDistance` (e.g., 4 studs), calculate a repulsive vector inversely proportional to the distance.
   * Accumulate these vectors into a `separationForce`.
   * Blend: `FinalVelocity = (PathDirection * MoveSpeed) + (separationForce * SeparationWeight)`.

### Step 7: LOD (Level of Detail) & Culling
Classify agents into distance bands relative to all active players:
* **Tier 1 (< 60 studs):** Full simulation. Local avoidance active. Path validation at 4 Hz. Kinematic separation at 30 Hz.
* **Tier 2 (60–150 studs):** Medium simulation. Local whiskers disabled. Waypoint navigation only. Kinematic separation at 10 Hz.
* **Tier 3 (> 150 studs):** Dormant simulation. Path calculations halted. Agents freeze, or update position via simple raycast lerp at 0.5 Hz.

---

## Luau Patterns

### Pattern 1: Centralized Budgeted Path Scheduler
This module queues path requests across all game NPCs, preventing thread starvation and rate-limit penalties while safely handling `ComputeAsync` failures.

```luau
--!strict
local PathfindingService = game:GetService("PathfindingService")
local RunService = game:GetService("RunService")

type PathCallback = (success: boolean, waypoints: {PathWaypoint}?) -> ()

type PathRequest = {
    AgentParams: {[string]: any},
    StartPosition: Vector3,
    TargetPosition: Vector3,
    Callback: PathCallback,
    Priority: number, -- Lower number = higher priority
}

local PathScheduler = {}
PathScheduler.__index = PathScheduler

local MAX_COMPUTES_PER_FRAME = 4
local queue: {PathRequest} = {}

function PathScheduler.RequestPath(
    startPos: Vector3,
    targetPos: Vector3,
    agentParams: {[string]: any},
    priority: number,
    callback: PathCallback
)
    table.insert(queue, {
        AgentParams = agentParams,
        StartPosition = startPos,
        TargetPosition = targetPos,
        Callback = callback,
        Priority = priority,
    })

    -- Keep queue sorted by priority ascending
    table.sort(queue, function(a, b)
        return a.Priority < b.Priority
    end)
end

local function processQueue()
    local processedThisFrame = 0

    while #queue > 0 and processedThisFrame < MAX_COMPUTES_PER_FRAME do
        local request = table.remove(queue, 1) :: PathRequest
        processedThisFrame += 1

        task.spawn(function()
            local path = PathfindingService:CreatePath(request.AgentParams)
            local success, err = pcall(function()
                path:ComputeAsync(request.StartPosition, request.TargetPosition)
            end)

            if not success or path.Status ~= Enum.PathStatus.Success then
                request.Callback(false, nil)
                return
            end

            local waypoints = path:GetWaypoints()
            request.Callback(true, waypoints)
        end)
    end
end

RunService.PostSimulation:Connect(processQueue)

return PathScheduler
```

### Pattern 2: Resilient Waypoint Runner with Stuck Detection
Controls an individual agent along a path, bypassing the fragile 8-second `MoveToFinished` lock and reacting to blocked waypoints.

```luau
--!strict
local RunService = game:GetService("RunService")

export type RunnerConfig = {
    Humanoid: Humanoid,
    RootPart: BasePart,
    WaypointRadius: number,
    StuckTimeout: number,
    StuckDistanceThreshold: number,
}

local WaypointRunner = {}
WaypointRunner.__index = WaypointRunner

function WaypointRunner.new(config: RunnerConfig)
    return setmetatable({
        _humanoid = config.Humanoid,
        _rootPart = config.RootPart,
        _waypointRadius = config.WaypointRadius or 2.5,
        _stuckTimeout = config.StuckTimeout or 0.6,
        _stuckDist = config.StuckDistanceThreshold or 0.4,
        _isRunning = false,
        _currentCancelToken = 0,
    }, WaypointRunner)
end

function WaypointRunner:FollowPath(waypoints: {PathWaypoint}, onComplete: (reached: boolean) -> ())
    self._currentCancelToken += 1
    local token = self._currentCancelToken
    self._isRunning = true

    task.spawn(function()
        local currentIdx = 2 -- Skip starting point
        local lastPosition = self._rootPart.Position
        local lastProgressTime = os.clock()

        while self._isRunning and token == self._currentCancelToken and currentIdx <= #waypoints do
            local targetWaypoint = waypoints[currentIdx]
            local agentPos = self._rootPart.Position
            local flatDistance = (Vector3.new(targetWaypoint.Position.X, 0, targetWaypoint.Position.Z) 
                - Vector3.new(agentPos.X, 0, agentPos.Z)).Magnitude

            -- Check if waypoint reached
            if flatDistance <= self._waypointRadius then
                currentIdx += 1
                lastPosition = agentPos
                lastProgressTime = os.clock()
                continue
            end

            -- Stuck Detection Logic
            local distMoved = (agentPos - lastPosition).Magnitude
            if distMoved > self._stuckDist then
                lastPosition = agentPos
                lastProgressTime = os.clock()
            else
                if (os.clock() - lastProgressTime) > self._stuckTimeout then
                    -- Agent is stuck against an unbaked obstacle or geometry corner
                    self._isRunning = false
                    self._humanoid:Move(Vector3.zero)
                    onComplete(false)
                    return
                end
            end

            -- Execute action
            if targetWaypoint.Action == Enum.PathWaypointAction.Jump then
                self._humanoid.Jump = true
            end

            self._humanoid:MoveTo(targetWaypoint.Position)
            RunService.Heartbeat:Wait()
        end

        if token == self._currentCancelToken then
            self._isRunning = false
            self._humanoid:Move(Vector3.zero)
            onComplete(currentIdx > #waypoints)
        end
    end)
end

function WaypointRunner:Stop()
    self._isRunning = false
    self._currentCancelToken += 1
    self._humanoid:Move(Vector3.zero)
end

return WaypointRunner
```

### Pattern 3: High-Performance 2D Spatial Hash Grid for Crowd Separation
Bypasses the Roblox physics solver by calculating kinematic repulsive steering forces across dozens of agents in $O(N)$ expected time.

```luau
--!strict
export type AgentData = {
    Id: number,
    RootPart: BasePart,
    Radius: number,
}

local SpatialGrid = {}
SpatialGrid.__index = SpatialGrid

function SpatialGrid.new(cellSize: number)
    return setmetatable({
        _cellSize = cellSize,
        _grid = {} :: {[string]: {AgentData}},
        _agents = {} :: {AgentData},
    }, SpatialGrid)
end

local function getCellKey(x: number, z: number, cellSize: number): string
    local cx = math.floor(x / cellSize)
    local cz = math.floor(z / cellSize)
    return cx .. ":" .. cz
end

function SpatialGrid:Clear()
    table.clear(self._grid)
    table.clear(self._agents)
end

function SpatialGrid:Insert(agent: AgentData)
    table.insert(self._agents, agent)
    local pos = agent.RootPart.Position
    local key = getCellKey(pos.X, pos.Z, self._cellSize)

    local bucket = self._grid[key]
    if not bucket then
        bucket = {}
        self._grid[key] = bucket
    end
    table.insert(bucket, agent)
end

function SpatialGrid:ComputeSeparationForce(agent: AgentData, maxSeparationDistance: number): Vector3
    local pos = agent.RootPart.Position
    local agentX, agentZ = pos.X, pos.Z
    local separationForce = Vector3.zero

    local minCellX = math.floor((agentX - maxSeparationDistance) / self._cellSize)
    local maxCellX = math.floor((agentX + maxSeparationDistance) / self._cellSize)
    local minCellZ = math.floor((agentZ - maxSeparationDistance) / self._cellSize)
    local maxCellZ = math.floor((agentZ + maxSeparationDistance) / self._cellSize)

    for cx = minCellX, maxCellX do
        for cz = minCellZ, maxCellZ do
            local key = cx .. ":" .. cz
            local bucket = self._grid[key]
            if bucket then
                for _, other in ipairs(bucket) do
                    if other.Id ~= agent.Id then
                        local otherPos = other.RootPart.Position
                        local diff = Vector3.new(agentX - otherPos.X, 0, agentZ - otherPos.Z)
                        local dist = diff.Magnitude
                        local combinedRadius = agent.Radius + other.Radius

                        if dist > 0 and dist < combinedRadius then
                            -- Push force increases proportionally as agents overlap
                            local overlapRatio = 1 - (dist / combinedRadius)
                            separationForce += diff.Unit * (overlapRatio * 15.0)
                        end
                    end
                end
            end
        end
    end

    return separationForce
end

return SpatialGrid
```

---

## Platform Pitfalls

### 1. The `MoveToFinished` Deadlock Trap
Roblox's `Humanoid.MoveToFinished:Wait()` fires when the Humanoid reaches its destination or after an internal **8.0-second timeout**, whichever comes first. 
* If an NPC gets wedged against dynamic geometry or an unbaked corner, your execution thread freezes for 8 full seconds.
* **Mitigation:** Never yield on `MoveToFinished:Wait()` inside navigation loops. Sample distance in `RunService.Heartbeat` or an equivalent polling loop, paired with explicit stuck detection as implemented in Pattern 2.

### 2. Network Ownership Rubberbanding
If an NPC model's network ownership defaults to automatic assignment, the Roblox engine transfers ownership back and forth between the server and nearby clients based on proximity. This causes severe stuttering, directional snapping, and sudden teleportation.
* **Rule:** Explicitly assign network ownership of all NPC root parts to the server when spawning:
  ```luau
  primaryPart:SetNetworkOwner(nil)
  ```
* For client-side visual crowds (e.g., swarms, fish), do not create physical parts on the server. Replicate positions or compute entirely on the client.

### 3. StreamingEnabled NavMesh Inconsistencies
When `StreamingEnabled` is active, geometry outside a player's streaming radius is not loaded on their client. On the server, all non-streamed areas exist, but if server-side streaming is enabled or if regions are dynamically created:
* Paths computed over unloaded geometry fail with `Enum.PathStatus.NoPath`.
* Ensure that NavMesh geometry covering patrol loops is fully loaded and initialized on the server before dispatching navigation queries.

### 4. Excessive Collision Pairs in Crowds ($O(N^2)$ Solver Cost)
When 40 NPCs, each with 6 to 15 collision parts, walk near each other, the narrow-phase collision pipeline must evaluate hundreds of prospective contact manifolds every step.
* Create a dedicated `CollisionGroup` for NPCs (e.g., `"NPC"`).
* Call `PhysicsService:CollisionGroupSetCollidable("NPC", "NPC", false)`.
* Handle neighbor pushing exclusively via mathematical separation (Pattern 3). This single adjustment routinely reduces physics engine time by 60–80%.

### 5. Waypoint Trapping on Jumping
`PathfindingService` frequently marks waypoints with `Action = Enum.PathWaypointAction.Jump` over small curbs or near wall intersections. If the NPC jumps, air resistance and lost floor traction can cause it to miss the horizontal waypoint tolerance, landing behind it and triggering an endless loop of jumping backward and forward.
* **Fix:** When a jump waypoint is encountered, enforce a forward velocity impulse and do not attempt to recompute the path until the agent has landed (`Humanoid.FloorMaterial ~= Enum.Material.Air`).

---

## Verification

To confirm your navigation architecture scales correctly and avoids platform-specific traps, execute these diagnostics in Roblox Studio and local test servers:

### 1. Visualizing Pathfinding & Smoothing
Enable visual verification in Studio by rendering adornments for calculated paths:
```luau
local function drawDebugPath(waypoints: {PathWaypoint})
    local folder = workspace:FindFirstChild("PathDebug") or Instance.new("Folder")
    folder.Name = "PathDebug"
    folder:ClearAllChildren()
    folder.Parent = workspace

    for i, wp in ipairs(waypoints) do
        local part = Instance.new("Part")
        part.Size = Vector3.new(0.6, 0.6, 0.6)
        part.Position = wp.Position
        part.Anchored = true
        part.CanCollide = false
        part.Color = (wp.Action == Enum.PathWaypointAction.Jump) and Color3.fromRGB(255, 0, 0) or Color3.fromRGB(0, 255, 0)
        part.Parent = folder
    end
end
```
* Verify that waypoints follow clean, direct lines through open doorways.
* Check that corner waypoints cut tightly without entering geometry boundaries.

### 2. Microprofiler Verification
Open the Microprofiler in Studio (`Ctrl + F6` or `Cmd + F6`). Run a test session with 30+ active NPCs.
* Search for the label `PathfindingService` or user tags wrapped in `debug.profilebegin("NavigationStep")`.
* **Healthy Target:** Total server navigation and crowd update time must remain **< 3.0 ms per frame**.
* **Problem Flag:** Spikes labeled `PhysicsStepped` or `worldStep` exceeding 6.0 ms indicate that physical collisions between NPCs are active instead of being filtered into collision groups.

### 3. Path Queue Latency Verification
Log the latency of your `PathScheduler`:
```luau
local start = os.clock()
PathScheduler.RequestPath(startPos, endPos, params, 1, function(success, waypoints)
    local elapsed = (os.clock() - start) * 1000
    if elapsed > 100 then
        warn(string.format("[NAV WARNING] Compute queue took %.2f ms to fulfill!", elapsed))
    end
end)
```
* If queue latency routinely exceeds 150 ms, lower the priority recompute frequency or increase `MAX_COMPUTES_PER_FRAME` (if frame budget allows).

---

## Tuning Checklist

Use these production-tested defaults as the baseline for tuning your navigation stack:

- [ ] **Agent Parameters:**
  - `AgentRadius`: Set to the model's actual bounding radius + 0.5 studs cushion (e.g., standard R15 = `2.5` studs).
  - `AgentHeight`: Bounding box height (standard R15 = `5.0` studs).
  - `AgentCanJump`: Set to `false` unless vertical map elements strictly require it (disabling jumping eliminates 80% of edge-hang glitches).
  - `WaypointSpacing`: Default to `6.0` to `8.0` studs. Lower values (< 4.0) saturate memory and waypoint loops; higher values (> 10.0) cause agents to clip walls when rounding corners.

- [ ] **Scheduler Limits:**
  - `MAX_COMPUTES_PER_FRAME`: Set between `3` and `6` computes per frame on the server.
  - Path Recompute Cooldown: Enforce a minimum cooldown of `0.75` to `1.5` seconds per individual agent before it is permitted to re-enter the path queue.

- [ ] **Separation & Steering Constants:**
  - `SpatialGrid.CellSize`: Match your maximum separation influence (e.g., `6.0` to `8.0` studs).
  - `SeparationDistance`: Model diameter + `1.0` stud (e.g., `4.0` studs for standard humanoids).
  - `SeparationWeight`: `10.0` to `20.0` studs/second push velocity at maximum overlap.

- [ ] **Stuck Detection:**
  - `StuckDistanceThreshold`: `0.5` studs.
  - `StuckTimeout`: `0.5` to `0.8` seconds of failure to progress.

- [ ] **Physics Optimization:**
  - NPC-to-NPC collision disabled via `PhysicsService:CollisionGroupSetCollidable()`.
  - Network ownership locked to server: `RootPart:SetNetworkOwner(nil)`.
  - Unused Humanoid states explicitly disabled via `Humanoid:SetStateEnabled()`.
  - Decorative parts inside NPC models set to `CanCollide = false`, `CanTouch = false`, and `CanQuery = false`.
