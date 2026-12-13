---
name: roblox-physics-ownership
description: Explains how to build, assign, and verify Roblox physics assemblies and network ownership, and when to use it while diagnosing jitter, flinging, sleeping, budget pressure, or parts falling through the world.
---

## When to Use

Use this skill when implementing or debugging any Roblox system that moves unanchored `BasePart` instances through physical simulation. Typical examples include vehicles, boats, trains, elevators, moving platforms, carried objects, physics puzzles, projectiles, ragdolls, doors, tools, debris, and player interactions with simulated props.

Use it when an assembly:

- Looks smooth for one player and delayed or jittery for everyone else.
- Flings characters or objects when a weld, constraint, seat, or collision occurs.
- Falls through floors, terrain, or moving platforms.
- Stops responding because it has gone to sleep.
- Uses too many unanchored parts or causes server frame time spikes.
- Behaves differently in Play Solo, a local server, a live server, and on a physical device.
- Has ownership that changes unexpectedly when players approach, sit in a vehicle, leave, or lose network connection.
- Needs client responsiveness while still requiring server validation for gameplay outcomes.
- Requires collision groups that allow some objects to overlap while keeping other collisions active.

The target audience is an AI coding agent working on a real Roblox game in Luau. Inspect the existing place structure, constraints, collision groups, ownership code, and server/client split before changing behavior. Preserve the project’s established architecture when it is sound. Make ownership decisions per physical assembly, because network ownership applies to an assembly rather than to each part independently.

## Core Principles

### 1. Treat a rigid assembly as the unit of physics ownership

An assembly is a connected set of parts that Roblox simulates together. Welds, `WeldConstraint` instances, motor joints, and other physical connections can place parts in the same assembly. The assembly has one root, available through the `AssemblyRootPart` property.

Assign ownership through the assembly root:

```lua
local root = model.PrimaryPart or model:FindFirstChildWhichIsA("BasePart")
if root and root:CanSetNetworkOwnership() then
    root:SetNetworkOwner(player)
end
```

`Model.PrimaryPart` is a model organization property. It does not itself determine the physics assembly root. Use `AssemblyRootPart` when the assembly already exists, and use `PrimaryPart` only when the model has been intentionally configured around that part.

A part connected to an anchored part belongs to an anchored assembly for simulation purposes. Anchored assemblies cannot be assigned to a client for normal network ownership. Check for accidental anchored descendants when an ownership call fails or an object refuses to move.

Build the assembly first, parent it into the data model, set its final anchored state, and then assign ownership. If the assembly changes later because a weld is created or destroyed, inspect and reapply the ownership decision to the new assembly root.

### 2. Choose ownership from responsiveness and trust requirements

Server ownership is appropriate for objects whose physical result affects shared game state, competitive outcomes, security, or economy. The server runs the simulation and replicates the result to clients. Server-owned physics can appear delayed because clients receive replicated physical state after network and simulation processing. High-speed server-owned objects can look uneven to players, especially with latency or server load.

Client ownership is appropriate for interactions that must feel immediate to the player who controls them, such as a player driving a vehicle, pushing a held object, or controlling a local physical tool. A client-owned assembly is generally smooth for that owner because the owner performs its simulation locally and sends the result to the server.

Client ownership is not a security boundary. A malicious client can manipulate an owned assembly, report impossible movement, apply excessive impulses, or create outcomes that the game never intended. Validate important outcomes server-side. The server should check distance, speed, acceleration, cooldowns, allowed state transitions, collision context, destination bounds, and reward conditions. For a vehicle, for example, the server can allow client ownership for responsiveness while checking that the vehicle remains within a permitted speed, route, and distance from the player.

Use `SetNetworkOwner(nil)` for explicit server ownership. Use `SetNetworkOwnershipAuto()` when Roblox should select an owner automatically based on its ownership rules. Automatic ownership is convenient for ordinary props, but it can produce ownership changes that complicate debugging. Use explicit ownership for important interactive assemblies and update it at clear lifecycle points.

Do not call ownership APIs every frame. Ownership changes are state transitions. Set ownership when an object is spawned, claimed, entered, exited, released, or transferred. Repeated ownership calls can create unnecessary work and hide the cause of handoff jitter.

### 3. Keep ownership decisions on the server

The server should decide who owns an assembly. Server scripts can call `SetNetworkOwner(player)`, `SetNetworkOwner(nil)`, and `SetNetworkOwnershipAuto()` when the assembly permits it.

A client can request control through a `RemoteEvent`, but the server must validate the request before assigning ownership. Check all of the following when relevant:

- The requesting player is allowed to interact with the object.
- The player is close enough to claim it.
- The object is in a state that permits control.
- The object is not already reserved by another player.
- The request is not being repeated faster than the game allows.
- The assembly is unanchored and can accept network ownership.
- The requested player is still connected and has an active character.

Use a server-side state variable such as `controllerUserId` to record the intended controller. `BasePart:GetNetworkOwner()` is useful for diagnostics, but it is not a replacement for game authorization. A valid network owner may still be moving the object in an invalid way.

### 4. Separate physical simulation from gameplay authority

Physics produces positions, velocities, contacts, and constraint responses. Gameplay code decides whether those results count.

For example, a client-owned ball may physically reach a goal. The server should confirm the ball’s server-observed position, its distance from the goal, its velocity range, and any required round state before awarding points. A client-owned vehicle may reach a checkpoint, but the server should validate the route and checkpoint order.

Use server-side spatial queries when a physical result matters. `Workspace:Raycast()`, `Workspace:GetPartBoundsInBox()`, and `Workspace:GetPartsInPart()` can support validation when used with appropriate `RaycastParams` or `OverlapParams`. Do not use a client-reported `Touched` event as the sole authority for damage, currency, scoring, or progression.

### 5. Understand sleeping as an optimization

Roblox can put an assembly to sleep when its motion and forces are sufficiently small. A sleeping assembly is not broken. It may stop consuming active simulation work until a collision, force, constraint change, or other physical event wakes it.

Do not continuously write `AssemblyLinearVelocity`, `AssemblyAngularVelocity`, `CFrame`, or `PivotTo()` every frame to prevent sleeping. Constant writes can keep an assembly active, fight the solver, and produce jitter. Apply an impulse, update a force or constraint, or make a single controlled transform change when the state actually changes.

For a vehicle or machine that must remain responsive, use physical constraints such as `VectorForce`, `LinearVelocity`, `AlignPosition`, `AlignOrientation`, `HingeConstraint`, or `SpringConstraint` according to the intended behavior. Configure these objects once and update their target values at the appropriate physics step.

When diagnosing an apparently frozen object, inspect:

- `AssemblyLinearVelocity`.
- `AssemblyAngularVelocity`.
- Whether the object is anchored.
- Whether a constraint is enabled and correctly attached.
- Whether a force is still applied.
- Whether another part is blocking the assembly.
- Whether the object is outside the player’s streamed area.
- Whether the object is sleeping normally.

A low velocity that remains near zero for at least several simulation frames is evidence of rest. A velocity that changes briefly and then returns to zero can indicate that a constraint, collision, or gameplay script is cancelling the intended motion.

### 6. Schedule physics work around the physics step

Use `RunService.PreSimulation` for code that prepares forces, constraint targets, or other inputs for the upcoming physics step. Use `RunService.PostSimulation` when you need to inspect the result of that step. `RunService.Heartbeat` runs after physics and is suitable for general frame-based server work, but do not use it to fight the solver by assigning transforms continuously.

A useful pattern is:

1. Read input or gameplay state.
2. Convert that state into a target force, velocity, or constraint value.
3. Apply the target during `PreSimulation`.
4. Observe the resulting position and velocity during `PostSimulation`.
5. Validate important results on the server.

Use render-step code only for visual presentation that does not change the authoritative physical state. Manually moving a physical part from a render callback can create disagreement between the visual transform and the physics transform.

### 7. Collision groups control contact filtering

`BasePart.CollisionGroup` determines which collision group a part belongs to. The server should configure groups with `PhysicsService:RegisterCollisionGroup()` and `PhysicsService:CollisionGroupSetCollidable()`.

A collision group can prevent physical contact between categories while allowing each category to collide with the environment. For example, player characters may pass through one another while still colliding with map geometry. A vehicle body can ignore decorative trigger parts while still colliding with barriers.

Collision groups do not make an object massless, disable gravity, transfer ownership, or wake an assembly. `CanCollide` still matters. A part with `CanCollide = false` will not provide a solid surface. `CanTouch` affects touch events. A collision group may also affect touch behavior when `Workspace.TouchesUseCollisionGroups` is enabled, so verify the project’s setting before relying on touch signals.

Set collision groups on every relevant physical part, including cloned descendants. Setting the group on a model does not automatically configure its descendants. Apply the group after cloning and whenever new physical parts are added.

### 8. Budget unanchored physics deliberately

Every unanchored physical part adds potential broad-phase, contact, constraint, replication, and solver work. The cost depends on geometry, contacts, constraints, velocities, ownership, and how many assemblies are active at once. There is no single universal “safe part count” for every experience.

Use project budgets as starting limits and measure them under representative load:

- Keep static map geometry anchored.
- Keep decorative objects anchored or nonphysical.
- Use one physical assembly for an interactive prop when possible.
- Aim for 5 to 30 physical parts per ordinary interactive assembly.
- Treat assemblies over 50 physical parts as candidates for profiling and simplification.
- Treat assemblies over 100 physical parts as exceptional and justify them with a measured need.
- For a typical 20-player server, begin with a target of no more than 200 actively moving server-owned assemblies and 500 unanchored physical parts during normal gameplay.
- Keep a separate budget for client-owned vehicles and held objects. A starting target is one actively controlled vehicle or tool assembly per player, with additional owned assemblies requiring a clear interaction reason.
- Do not count an assembly as “cheap” only because it is sleeping; collisions, waking events, and replication can make its cost change quickly.
- Remove, anchor, or pool temporary debris within a fixed lifetime. A practical debris lifetime is 5 to 15 seconds unless the object is gameplay-relevant.
- Use a server-side cap for spawned physical props. When the cap is reached, recycle the oldest inactive object or reject the spawn.

These values are engineering targets, not Roblox platform limits. Confirm them with the MicroProfiler, server frame time, client frame time, and tests on the lowest supported device. Reduce contact count and assembly complexity before raising the budget.

### 9. Improve stability through geometry and mass distribution

Jitter often comes from a solver problem rather than network ownership alone. Check the physical shape and mass distribution before changing ownership.

Use these starting rules:

- Avoid several overlapping collision boxes inside the same assembly.
- Prefer simple collision geometry for fast moving bodies.
- Keep adjacent connected body masses within roughly a 10:1 ratio during initial tuning.
- Avoid very thin floors and tiny parts under high-speed bodies.
- Give a vehicle a stable center of mass and a collision body that matches its intended footprint.
- Remove unnecessary collidable handles, decorative meshes, and invisible parts.
- Disable collision on internal parts that should not collide with each other.
- Use `Massless = true` only when the mass behavior is intentional and the part is connected to a suitable root. Massless parts still have collision and visual cost.
- Use `CustomPhysicalProperties` carefully. Large density differences can cause difficult contacts and unexpected impulses.
- Avoid repeatedly teleporting an assembly into overlapping geometry.

`Workspace.PhysicsSteppingMethod` and solver settings affect stability and behavior. Inspect them in the project’s `Workspace` configuration and Studio settings before drawing conclusions from a single test. Compare changes using the same scene, player count, device class, and network conditions. `Workspace.SolverIterationCount` can affect how thoroughly constraints and contacts are solved; increasing it may improve a difficult assembly while increasing computation cost. Change solver settings only after measuring the failure and its frame-time impact.

## Workflow

1. **Classify the physical object.**  
   Determine whether it is an anchored map object, a server-authoritative prop, a player-controlled assembly, a temporary effect, or a gameplay-critical object. Record whether it must feel immediate for one player and whether a dishonest client could gain an advantage.

2. **Find the complete assembly.**  
   Inspect the model’s descendants, joints, constraints, anchored state, `AssemblyRootPart`, collision groups, and physical properties. Check for accidental anchored parts and disconnected decorative pieces. Count unanchored parts and identify whether several visible objects should be merged into one simpler collision body.

3. **Define the server authority boundary.**  
   List the outcomes that must be validated by the server: damage, scoring, item pickup, checkpoint completion, vehicle ownership, teleportation, destruction, and rewards. Decide which physical motion may be client-owned and which results require server checks.

4. **Choose the default owner.**  
   Use explicit server ownership for competitive objects, shared hazards, critical projectiles, and objects that must behave consistently for all players. Use explicit client ownership for a player-controlled assembly when responsiveness matters and the server can validate the resulting state. Use automatic ownership for ordinary low-risk props when ownership handoffs are acceptable.

5. **Create and configure the assembly before assignment.**  
   Parent the final model, create its welds or constraints, set anchored state, assign collision groups, and configure physical properties. Then identify the final `AssemblyRootPart`. Do not assign ownership to a temporary part before the assembly is complete.

6. **Assign ownership on lifecycle transitions.**  
   On spawn, claim, release, seat entry, seat exit, destruction, and player removal, set the intended owner. Use `SetNetworkOwner(nil)` for server ownership and `SetNetworkOwnershipAuto()` for automatic ownership. Check `CanSetNetworkOwnership()` before assigning and log a clear reason when the check fails.

7. **Implement motion through physics inputs.**  
   Use constraints, forces, impulses, or controlled velocity targets. Apply them in `RunService.PreSimulation` when timing matters. Avoid per-frame `CFrame` or `PivotTo()` writes to a physically simulated assembly unless the object is intentionally being kinematically repositioned.

8. **Add server validation.**  
   Validate the owner’s requests and the assembly’s observed state. Start with practical bounds such as a maximum interaction distance, a maximum speed, a maximum acceleration, and a maximum time between state transitions. Set values from the game design and physical scale; use a small tolerance for network delay rather than accepting unlimited movement.

9. **Instrument the failure.**  
   Log the assembly name, root part, owner, anchored state, collision group, position, linear velocity, angular velocity, and relevant state transitions. Record when ownership changes and when constraints are enabled or disabled. Capture the server and client observations separately.

10. **Reproduce under controlled conditions.**  
    Test with one server and one client, several clients, network emulation, a low-end device, and a player joining or leaving during interaction. Reproduce the same collision, ownership handoff, or high-speed movement at least several times before changing settings.

11. **Separate the likely causes.**  
    For jitter, compare server ownership and client ownership while keeping all other settings fixed. For flinging, disable constraints and collision groups one at a time. For falling through the world, verify both collision configuration and whether the floor exists on the server and the client. For performance, remove whole categories of unanchored parts and compare frame time.

12. **Tune one class of change at a time.**  
    Adjust collision geometry, mass distribution, ownership, stepping, solver iteration count, and motion limits separately. Keep a record of the old value, new value, reproduction steps, and measured result. Recheck server validation after every ownership change.

## Luau Patterns

### Explicit ownership with a server fallback

Run this from a server script after the assembly has been built and parented.

```lua
local function setAssemblyOwner(root: BasePart, owner: Player?)
	if not root:IsDescendantOf(workspace) then
		return false
	end

	if not root:CanSetNetworkOwnership() then
		return false
	end

	root:SetNetworkOwner(owner)
	return true
end

local root = vehicle:FindFirstChild("Chassis") :: BasePart?
if root then
	setAssemblyOwner(root, player)
end
```

Pass `nil` to `SetNetworkOwner` when the server should simulate the assembly. Do not assume that a part named `PrimaryPart` is the actual root; use the known physical root or inspect `AssemblyRootPart`.

### Releasing an assembly when a player leaves

Ownership should not remain tied to a player who has left.

```lua
local Players = game:GetService("Players")

Players.PlayerRemoving:Connect(function(player)
	for _, vehicle in ipairs(workspace.Vehicles:GetChildren()) do
		local root = vehicle:FindFirstChild("Chassis") :: BasePart?
		if root and root:GetNetworkOwner() == player and root:CanSetNetworkOwnership() then
			root:SetNetworkOwner(nil)
		end
	end
end)
```

For larger games, keep a registry of owned assemblies instead of scanning every vehicle on every `PlayerRemoving` event. Clear the registry when an assembly is destroyed.

### Configuring collision groups

Register and configure collision groups once in a server script, then apply the group to each physical descendant.

```lua
local PhysicsService = game:GetService("PhysicsService")

PhysicsService:RegisterCollisionGroup("PlayerBody")
PhysicsService:RegisterCollisionGroup("PlayerBody")
PhysicsService:CollisionGroupSetCollidable("PlayerBody", "PlayerBody", false)

local function setGroup(model: Model, groupName: string)
	for _, descendant in ipairs(model:GetDescendants()) do
		if descendant:IsA("BasePart") then
			descendant.CollisionGroup = groupName
		end
	end
end
```

Register each group only once in the actual game. If startup code can run more than once, check the project’s registered group state before registering or centralize registration in one server initialization script. The repeated line above is intentionally not a pattern to copy; a production script should register each named group once.

A safer complete initialization shape is:

```lua
local PhysicsService = game:GetService("PhysicsService")

local function ensureGroup(name: string)
	if not PhysicsService:IsCollisionGroupRegistered(name) then
		PhysicsService:RegisterCollisionGroup(name)
	end
end

ensureGroup("PlayerBody")
PhysicsService:CollisionGroupSetCollidable("PlayerBody", "PlayerBody", false)
```

### Applying control before the physics step

Use a physical constraint or force and update its target during `PreSimulation`.

```lua
local RunService = game:GetService("RunService")

local driveForce = chassis:WaitForChild("DriveForce") :: VectorForce
local throttle = 0

RunService.PreSimulation:Connect(function()
	local forward = chassis.CFrame.LookVector
	driveForce.Force = forward * throttle * 1500
end)
```

The force scale must be tuned to the assembly’s mass and the intended acceleration. Avoid writing `chassis.CFrame` in this loop. If the assembly is client-owned, the controlling client can update its local control state responsively, while the server still validates speed and position.

### Inspecting an assembly during diagnosis

```lua
local function describe(root: BasePart)
	local owner = root:GetNetworkOwner()
	return {
		name = root:GetFullName(),
		owner = owner and owner.UserId or "Server",
		anchored = root.Anchored,
		velocity = root.AssemblyLinearVelocity,
		angularVelocity = root.AssemblyAngularVelocity,
		root = root.AssemblyRootPart and root.AssemblyRootPart:GetFullName() or "nil",
	}
end

print(describe(vehicle.Chassis))
```

Use this information in a temporary server diagnostic. Remove high-frequency logging after the issue is understood because printing every physics step can distort performance measurements.

## Platform Pitfalls

- **Ownership is per assembly.** Calling `SetNetworkOwner()` on one decorative part does not give that part independent simulation if it is welded into a larger assembly. Find the actual assembly root and assign ownership there.

- **Anchored descendants block the intended behavior.** A hidden anchored part welded into a vehicle can make the entire assembly behave as anchored. Search every descendant when ownership cannot be set.

- **Server-owned motion replicates with delay.** A server-owned projectile or vehicle can be physically correct while appearing delayed on clients. Measure server and client positions separately before treating visual delay as a simulation error.

- **Client ownership can be exploited.** A client-owned assembly can be smooth and responsive for its owner while producing manipulated results. Keep important validation on the server and cap accepted speed, distance, acceleration, and state changes.

- **Automatic ownership can change during play.** Nearby players, seats, streaming state, and connection changes can alter who simulates an automatically owned assembly. Use explicit ownership when predictable behavior matters, and log every deliberate transition.

- **Ownership handoffs can produce a visible snap.** Changing owner during active motion can expose different simulation states. Transfer ownership at a controlled state transition, avoid simultaneous transform writes from server and client, and allow the new owner to receive the current physical state before applying a new command.

- **Collision groups do not replace `CanCollide`.** A floor with `CanCollide = false` cannot stop a falling object even if its collision group is configured correctly. Check the floor, the falling part, and the group matrix.

- **Touch events are not collision proof.** `Touched` depends on touch configuration and physical contact. It can fire differently when collision groups, `CanTouch`, or streaming state changes. Use server-side spatial validation for important outcomes.

- **Thin and fast geometry can tunnel.** A fast object can move through a thin surface between physics steps, particularly when the collision geometry is small or the object is teleported. Increase floor thickness, reduce speed, use suitable physical collision shapes, and validate the path with server raycasts when the result matters. Do not assume a raycast alone recreates full physics.

- **Overlapping parts can create flinging.** Initial overlap, intersecting collision boxes, a large mass difference, or a constraint that demands an impossible pose can generate very large impulses. Spawn objects outside solid geometry, disable internal collisions, and inspect the first frame in which velocity becomes abnormal.

- **Repeated transform writes fight the solver.** Setting `CFrame`, `Position`, or `PivotTo()` every frame while constraints or forces are active creates competing authorities. Choose either intentional kinematic movement or physical simulation for a given state and transition between them deliberately.

- **Unbounded debris consumes the budget.** Destroy or recycle temporary unanchored objects. A map with hundreds of loose parts can work in a simple test and fail when several players create contacts simultaneously.

- **Massless does not mean free.** A `Massless` part can still collide, replicate, and increase assembly complexity. Use it for intentional visual or structural pieces and disable unnecessary collision.

- **Constraint topology matters.** A constraint with an incorrect attachment orientation or excessive force can produce oscillation and flinging. Verify attachment parents, axes, limits, responsiveness, and target values before changing network ownership.

- **Workspace physics settings affect results.** `Workspace.PhysicsSteppingMethod` and solver settings influence stability, contact resolution, and CPU cost. A change that fixes jitter in one load condition can increase server work or create a different result under another condition. Record and test the setting with representative load.

- **Streaming can hide the cause.** A client may not currently have a floor, obstacle, or distant part loaded. The server can still simulate the complete world while that client displays incomplete local geometry. Test the server state and streamed client state separately.

- **Streaming does not provide authority.** A client’s missing streamed geometry does not make a client-reported hit or pickup valid. Validate the result using server-owned state and server spatial queries.

- **Fallen parts are often a symptom.** Check `Workspace.FallenPartsDestroyHeight` when parts disappear below the map, but first find why they crossed the world boundary. A low destroy height can make debugging harder because the evidence is removed quickly.

- **Character ownership has special expectations.** Roblox normally handles character simulation with client responsiveness in mind. Avoid taking ownership of character assemblies casually. If a game requires unusual character physics, isolate the change and validate movement, seats, humanoid states, and network security together.

## Verification

Verify ownership and physics in Studio with a server and at least one client. Play Solo is useful for basic assembly construction, but it does not reproduce the same ownership and replication conditions as a multi-client session.

Use the following verification sequence:

1. **Verify the assembly structure.**  
   In a server diagnostic, print the root’s `AssemblyRootPart`, `Anchored` value, `AssemblyLinearVelocity`, `AssemblyAngularVelocity`, and `GetNetworkOwner()` result. Confirm that the expected parts are connected and that no hidden anchored part is present.

2. **Verify the ownership lifecycle.**  
   Spawn the object, claim it, release it, sit in it if applicable, leave the game, and repeat with another player. Confirm that ownership changes only at intended transitions. After the owning player leaves, confirm that the server receives ownership with `SetNetworkOwner(nil)` or the intended automatic behavior.

3. **Verify server and client observations.**  
   Observe the object from the owner, a non-owner client, and the server. For a client-owned assembly, the owner should receive smooth local motion. Other clients may receive replicated motion with different visual timing. For a server-owned assembly, compare the visible delay under controlled latency and confirm that the server remains authoritative.

4. **Verify collision groups independently.**  
   Create a small matrix of expected contacts: player with player, player with map, vehicle with player, vehicle with barrier, trigger with object, and floor with object. Check `CanCollide`, `CanTouch`, `CollisionGroup`, and the configured `PhysicsService` relationships. Test both physical contact and touch events because they may follow different settings.

5. **Verify sleeping and waking.**  
   Let the assembly settle for several seconds. Confirm that low velocities remain near zero and that the assembly wakes when a force, collision, or control input is applied. Do not treat a quiet assembly as failed until you confirm that the intended wake input reaches the correct constraint or force.

6. **Verify high-speed contact.**  
   Test the fastest supported movement against floors, walls, ramps, and other assemblies. Use sufficiently thick collision geometry and inspect whether the server sees the same contact. If an object crosses a surface, record its speed, collision shape, floor thickness, and the physics stepping configuration.

7. **Verify ownership under latency.**  
   Use Studio’s network emulation tools with representative latency and packet loss. Test at values such as 100 ms and 200 ms round-trip latency when those conditions are relevant to the game. Confirm that the owner’s controls remain usable, other clients receive acceptable motion, and server validation does not accept impossible states.

8. **Verify device performance.**  
   Test a supported low-end mobile device and a desktop device. Observe server frame time, client frame time, memory, and the number of active unanchored assemblies during the busiest scene. Use the MicroProfiler and Developer Console to identify physics or script spikes. Record the same metrics before and after changes to part count, collision geometry, ownership, stepping, or solver settings.

9. **Verify server authority with invalid requests.**  
   Attempt requests from a client that is too far away, lacks permission, moves the assembly beyond its speed limit, repeats a claim too quickly, or reports a false reward condition. The server should reject the invalid gameplay result even if the client owns the physical assembly.

10. **Verify map and streaming boundaries.**  
    Test near the edge of the streamed area, under moving platforms, and around long-distance objects. Confirm that the server has the expected floor and that clients do not interpret missing streamed geometry as a valid collision or pickup.

A fix is credible when the original reproduction is resolved across the server, owner client, non-owner client, and supported device conditions. Record the test conditions, the owner at the time of failure, the assembly part count, the collision configuration, the velocity range, and the relevant `Workspace` physics settings.

## Tuning Checklist

- Is the object’s behavior classified as server-authoritative, client-responsive, or low-risk automatic?
- Is ownership assigned on the server through the actual `AssemblyRootPart`?
- Is the assembly fully built before ownership is assigned?
- Are all parts that should be connected actually connected?
- Is any hidden descendant anchored?
- Does `CanSetNetworkOwnership()` return true before assignment?
- Is ownership changed only on spawn, claim, release, seat transitions, destruction, or player removal?
- Does a departing player’s assembly return to the server or the intended automatic owner?
- Are important outcomes validated server-side?
- Are speed, acceleration, distance, cooldown, and state transition limits defined?
- Is the owner’s local responsiveness being achieved through physical inputs or constraints rather than repeated transform teleports?
- Are force and constraint updates scheduled at `PreSimulation` when step timing matters?
- Are results inspected at `PostSimulation` or `Heartbeat` without fighting the solver?
- Are static map parts anchored?
- Are temporary unanchored parts capped, pooled, or destroyed within a defined lifetime?
- Does the ordinary interactive assembly stay near 5 to 30 physical parts?
- Are assemblies above 50 parts profiled?
- Are connected part masses within a manageable range, beginning with roughly a 10:1 adjacent mass ratio?
- Are internal decorative collisions disabled?
- Are collision groups registered once and applied to every relevant descendant?
- Are `CanCollide`, `CanTouch`, and `Workspace.TouchesUseCollisionGroups` configured for the intended behavior?
- Is the floor thick enough for the fastest supported object?
- Are initial spawns free of overlapping solid geometry?
- Are constraint attachments, axes, limits, and force magnitudes correct?
- Is an assembly being pushed awake by unnecessary per-frame property writes?
- Is sleeping being distinguished from a broken force or constraint?
- Have `Workspace.PhysicsSteppingMethod` and solver settings been recorded and tested under the same load?
- Has the behavior been checked with one client, multiple clients, network emulation, and a supported low-end device?
- Does the server reject impossible client-owned outcomes?
- Have server frame time, client frame time, active assembly count, and the original failure rate been measured before and after tuning?
