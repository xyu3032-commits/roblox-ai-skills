---
name: ai-playtest-bots
description: Implement automated playtest bots, headless testing harnesses, and smoke-test suites to detect regressions, physics failures, and remote contract breaks before publishing.
---

## When to Use

Apply this skill whenever you need reproducible, automated verification of Roblox game systems without relying on manual multi-client testing sessions.

- **Pre-Publish Smoke Testing:** Validating core game loops (spawning, purchasing, round transitions, inventory equipping) in automated CI/CD pipelines (GitHub Actions via `run-in-roblox` or Lune) before pushing builds to staging or production places.
- **Remote Contract Verification:** Stressing client-to-server `RemoteEvent` and `RemoteFunction` boundaries to ensure missing, out-of-order, or malformed payloads do not cause uncaught server-side exceptions or desynchronized game state.
- **Load and Soak Testing:** Simulating 20 to 50 concurrent synthetic players in a live or local server environment to profile server heartbeats, memory usage, network send/receive rates, and physics step degradation under peak concurrency.
- **Economy and Persistence Regression:** Verifying that `DataStoreService` data migration schemas, session locking, and purchase flows (`MarketplaceService.ProcessReceipt`) execute correctly without deadlocks or budget exhaustion.
- **StreamingEnabled Verification:** Testing whether client-side logic degrades or throws nil-index exceptions when target geometry or character models are streamed out via opportunistic streaming.

Do not use this skill for high-level subjective user experience assessments (e.g., "is the combat fun?") or subjective visual polish passes. Use it to catch crashes, state desynchronization, memory leaks, networking bottlenecks, and logic regressions.

---

## Core Principles

### 1. Decouple Engine Primitives from Business Logic
Roblox security architecture prevents the creation of genuine `Player` instances from Lua code (`Instance.new("Player")` will throw an error). If your gameplay systems directly index properties of a raw `Player` instance (such as `player.UserId` or `player.Character`), automated harnesses cannot test those systems without a real, authenticated client connection. 

Write all core gameplay logic against an interface or abstraction layer (e.g., an `Agent` or `PlayerSession` record). Production code passes an adapter wrapping the genuine `Player` instance; test harnesses pass a `SyntheticPlayer` table containing identical methods and state signals.

### 2. Dual-Tier Harness Architecture: Headless vs. In-Engine
Effective testing requires two distinct environments:
- **Tier 1: Headless Luau Runtime (Lune / Lemur).** Runs strictly out-of-engine in milliseconds. Validates pure Luau domain logic, inventory algorithms, math libraries, data migration decoders, and deterministic state reducers. Uses mock implementations of Roblox global functions and services (`DataStoreService`, `HttpService`).
- **Tier 2: In-Engine Headless Simulation (`run-in-roblox` / Roblox Studio CLI).** Spins up an actual headless Roblox datamodel instance. Validates physics, `PathfindingService`, spatial queries (`workspace:GetPartsInPart`), `RunService` event lifecycles, and replicated `RemoteEvent` behaviors.

### 3. Hermetic State and Mock Isolation
Tests must never write to real production DataStores or external HTTP endpoints. Tests must run within hermetic environments:
- Mock `DataStoreService` calls using an in-memory dictionary with built-in throttles and budget queues that mirror Roblox limits (e.g., `60 + numPlayers * 10` write requests per minute, 6-second cooldown per key).
- Isolate all server tick listeners (`RunService.Heartbeat`, `RunService.Stepped`) behind clean teardown hooks so dangling connections do not run across sequential test boundaries or leak memory.

### 4. Hard Timeouts and Explicit Failure Signatures
Automated tests running without human oversight will hang indefinitely if an awaited remote call, `task.wait()`, or signal never fires. Every asynchronous interaction in a test harness must be wrapped in a race against an explicit timeout (typically 5 to 15 seconds). Unhandled exceptions on the server must trip `ScriptContext.Error` listeners, abort the run, write structured output to `TestService` or stdout, and exit with an error code to block deployment.

### 5. Telemetry over Visual Confirmation
Because headless smoke tests run without a GPU viewport, assertions cannot rely on what is rendered. Bot agents must emit structured heartbeat telemetry containing:
- Primary coordinates (`Vector3`) and Humanoid states (`Enum.HumanoidStateType`).
- Round lifecycle state IDs and client-side view states.
- Client and server memory usage (`Stats:GetTotalMemoryUsageMb()`).
- DataStore budget balances (`DataStoreService:GetRequestBudgetForRequestType()`).

---

## Workflow

### Step 1: Architect the Player Abstraction Layer
Decouple your server-side controllers from the concrete `Player` engine instance. Wrap access to players inside a session representation that can be fulfilled by either a real Roblox player or an automated bot agent.

```lua
-- ReplicatedStorage/Source/Common/PlayerInterface.luau
export type PlayerInterface = {
	UserId: number,
	Name: string,
	Character: Model?,
	CharacterAdded: RBXScriptSignal,
	SendRemote: (self: PlayerInterface, remoteName: string, ...any) -> (),
	Kick: (self: PlayerInterface, reason: string) -> (),
	IsBot: boolean,
}

return {}
```

Create a production adapter:
```lua
-- ServerScriptService/Source/Adapters/RealPlayerAdapter.luau
local PlayerInterface = require(game:GetService("ReplicatedStorage").Source.Common.PlayerInterface)

local RealPlayerAdapter = {}
RealPlayerAdapter.__index = RealPlayerAdapter

function RealPlayerAdapter.new(player: Player): PlayerInterface.PlayerInterface
	local self = setmetatable({}, RealPlayerAdapter)
	self.RawPlayer = player
	self.UserId = player.UserId
	self.Name = player.Name
	self.Character = player.Character
	self.CharacterAdded = player.CharacterAdded
	self.IsBot = false
	
	player:GetPropertyChangedSignal("Character"):Connect(function()
		self.Character = player.Character
	end)
	
	return (self :: any) :: PlayerInterface.PlayerInterface
end

function RealPlayerAdapter:SendRemote(remoteName: string, ...: any)
	local remotesFolder = game:GetService("ReplicatedStorage"):WaitForChild("Remotes")
	local remote = remotesFolder:FindFirstChild(remoteName) :: RemoteEvent
	if remote then
		remote:FireClient(self.RawPlayer, ...)
	end
end

function RealPlayerAdapter:Kick(reason: string)
	self.RawPlayer:Kick(reason)
end

return RealPlayerAdapter
```

### Step 2: Implement the In-Memory Mock DataStore Harness
Provide a mock implementation of `DataStoreService` to execute persistence and session-locking smoke tests in CI environments without burning network calls or hitting production rate limits.

```lua
-- ServerScriptService/Source/Testing/Mocks/MockDataStoreService.luau
local MockDataStoreService = {}
MockDataStoreService.__index = MockDataStoreService

local stores = {}
local budgets = {
	[Enum.DataStoreRequestType.GetAsync] = 100,
	[Enum.DataStoreRequestType.SetIncrementAsync] = 100,
	[Enum.DataStoreRequestType.UpdateAsync] = 100,
}

local MockDataStore = {}
MockDataStore.__index = MockDataStore

function MockDataStore.new(name: string)
	local self = setmetatable({}, MockDataStore)
	self.Name = name
	self.Data = {}
	self.Versions = {}
	self.LastWrite = {}
	return self
end

function MockDataStore:GetAsync(key: string): (any, DataStoreKeyInfo?)
	if budgets[Enum.DataStoreRequestType.GetAsync] <= 0 then
		error("DataStore request dropped: GetAsync budget exhausted")
	end
	budgets[Enum.DataStoreRequestType.GetAsync] -= 1
	return self.Data[key], nil
end

function MockDataStore:SetAsync(key: string, value: any, userIds: {number}?, options: DataStoreSetOptions?)
	local now = os.clock()
	if self.LastWrite[key] and (now - self.LastWrite[key]) < 6 then
		error(`DataStore request throttled: Key '{key}' written to within 6 seconds.`)
	end
	self.LastWrite[key] = now
	self.Data[key] = value
	return "version_1"
end

function MockDataStore:UpdateAsync(key: string, transformFunction: (any, DataStoreKeyInfo?) -> (any, {number}?, any)): any
	local current = self.Data[key]
	local newValue, userIds, metadata = transformFunction(current, nil)
	if newValue == nil then
		return current
	end
	self.Data[key] = newValue
	self.LastWrite[key] = os.clock()
	return newValue
end

function MockDataStoreService:GetDataStore(name: string): any
	if not stores[name] then
		stores[name] = MockDataStore.new(name)
	end
	return stores[name]
end

function MockDataStoreService:GetRequestBudgetForRequestType(requestType: Enum.DataStoreRequestType): number
	return budgets[requestType] or 100
end

return MockDataStoreService
```

### Step 3: Construct the Server-Side Simulated Player (Bot Controller)
A simulated player injects into the session management systems, drives an actual character rig in the workspace, simulates client networking calls via direct event invocations, and evaluates server responses.

```lua
-- ServerScriptService/Source/Testing/Harness/SimulatedPlayer.luau
local PathfindingService = game:GetService("PathfindingService")
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")

local SimulatedPlayer = {}
SimulatedPlayer.__index = SimulatedPlayer

function SimulatedPlayer.new(userId: number, name: string)
	local self = setmetatable({}, SimulatedPlayer)
	self.UserId = userId
	self.Name = name
	self.IsBot = true
	self.Inbox = {}
	self.Character = nil
	self.CharacterAddedBindable = Instance.new("BindableEvent")
	self.CharacterAdded = self.CharacterAddedBindable.Event
	self._connections = {}
	return self
end

function SimulatedPlayer:SpawnCharacter(spawnCFrame: CFrame): Model
	local rig = Instance.new("Model")
	rig.Name = self.Name
	
	local humanoid = Instance.new("Humanoid")
	humanoid.Name = "Humanoid"
	humanoid.Parent = rig
	
	local rootPart = Instance.new("Part")
	rootPart.Name = "HumanoidRootPart"
	rootPart.Size = Vector3.new(2, 2, 1)
	rootPart.CFrame = spawnCFrame
	rootPart.CanCollide = true
	rootPart.Anchored = false
	rootPart.Parent = rig
	
	rig.PrimaryPart = rootPart
	rig.Parent = workspace
	
	self.Character = rig
	self.CharacterAddedBindable:Fire(rig)
	return rig
end

function SimulatedPlayer:SendRemote(remoteName: string, ...: any)
	table.insert(self.Inbox, {
		Remote = remoteName,
		Payload = {...},
		Timestamp = os.clock(),
	})
end

function SimulatedPlayer:InvokeServerRemote(remoteEvent: RemoteEvent, ...: any)
	-- Simulates inbound network packet from client to server
	remoteEvent:FireServer(...)
end

function SimulatedPlayer:MoveToAsync(targetPosition: Vector3, timeoutSeconds: number): boolean
	local timeout = timeoutSeconds or 10
	local character = self.Character
	if not character or not character.PrimaryPart then
		return false
	end
	
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return false
	end

	local path = PathfindingService:CreatePath({
		AgentRadius = 2,
		AgentHeight = 5,
		AgentCanJump = true,
	})
	
	local success, _ = pcall(function()
		path:ComputeAsync(character.PrimaryPart.Position, targetPosition)
	end)
	
	if not success or path.Status ~= Enum.PathStatus.Success then
		humanoid:MoveTo(targetPosition)
		return true
	end
	
	local waypoints = path:GetWaypoints()
	for _, waypoint in ipairs(waypoints) do
		if waypoint.Action == Enum.PathWaypointAction.Jump then
			humanoid.Jump = true
		end
		
		humanoid:MoveTo(waypoint.Position)
		local reached = false
		local moveConn
		local startTime = os.clock()
		
		moveConn = humanoid.MoveToFinished:Connect(function(status)
			reached = status
		end)
		
		while not reached and (os.clock() - startTime) < timeout do
			RunService.Heartbeat:Wait()
		end
		
		moveConn:Disconnect()
		if not reached then
			return false
		end
	end
	
	return true
end

function SimulatedPlayer:Destroy()
	for _, conn in ipairs(self._connections) do
		conn:Disconnect()
	end
	self.CharacterAddedBindable:Destroy()
	if self.Character then
		self.Character:Destroy()
	end
end

return SimulatedPlayer
```

### Step 4: Implement the Smoke Test Scenario Runner
Create a declarative scenario runner. Every test step must feature non-blocking await mechanisms, strict timeout guards, assertions, and granular telemetry reports.

```lua
-- ServerScriptService/Source/Testing/Harness/ScenarioRunner.luau
local TestService = game:GetService("TestService")

local ScenarioRunner = {}
ScenarioRunner.__index = ScenarioRunner

type StepDefinition = {
	Name: string,
	Timeout: number,
	Action: () -> (),
	Assertion: () -> (boolean, string),
}

function ScenarioRunner.new(scenarioName: string)
	local self = setmetatable({}, ScenarioRunner)
	self.ScenarioName = scenarioName
	self.Steps = {} :: {StepDefinition}
	return self
end

function ScenarioRunner:AddStep(name: string, timeoutSeconds: number, action: () -> (), assertion: () -> (boolean, string))
	table.insert(self.Steps, {
		Name = name,
		Timeout = timeoutSeconds,
		Action = action,
		Assertion = assertion,
	})
end

function ScenarioRunner:Run(): boolean
	TestService:Message(`[SMOKE_TEST] START: {self.ScenarioName}`)
	local allPassed = true
	
	for index, step in ipairs(self.Steps) do
		local stepStart = os.clock()
		TestService:Message(`[SMOKE_TEST] Step {index}/{#self.Steps}: {step.Name}`)
		
		local actionSuccess, actionErr = pcall(step.Action)
		if not actionSuccess then
			TestService:Error(`[SMOKE_TEST] Step {index} action raised exception: {tostring(actionErr)}`)
			allPassed = false
			break
		end
		
		local assertionPassed = false
		local failureReason = "Timeout"
		
		while (os.clock() - stepStart) < step.Timeout do
			local success, result, reason = pcall(step.Assertion)
			if success and result then
				assertionPassed = true
				break
			elseif success and not result then
				failureReason = reason or "Assertion returned false"
			elseif not success then
				failureReason = `Assertion crashed: {tostring(result)}`
			end
			task.wait(0.1)
		end
		
		local duration = math.floor((os.clock() - stepStart) * 1000)
		if assertionPassed then
			TestService:Message(`[SMOKE_TEST] Step {index} PASS ({duration}ms)`)
		else
			TestService:Error(`[SMOKE_TEST] Step {index} FAIL ({duration}ms) -> {failureReason}`)
			allPassed = false
			break
		end
	end
	
	if allPassed then
		TestService:Message(`[SMOKE_TEST] RESULT: {self.ScenarioName} PASSED`)
	else
		TestService:Error(`[SMOKE_TEST] RESULT: {self.ScenarioName} FAILED`)
	end
	
	return allPassed
end

return ScenarioRunner
```

### Step 5: Compose Concrete Smoke Test Suites
Bind scenarios together to test complete cross-system features: joining, spawning a character, traveling to a store, initiating a purchase, and verifying inventory persistence.

```lua
-- ServerScriptService/Source/Testing/Suites/CoreGameplaySmokeTest.server.luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TestService = game:GetService("TestService")

local SimulatedPlayer = require(script.Parent.Parent.Harness.SimulatedPlayer)
local ScenarioRunner = require(script.Parent.Parent.Harness.ScenarioRunner)

-- Wait for systems to settle
task.wait(2)

local suite = ScenarioRunner.new("Core_Gameplay_And_Store_Flow")
local bot = SimulatedPlayer.new(99990001, "TestBot_Alpha")

local purchaseRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("RequestItemPurchase") :: RemoteEvent
local inventoryStateRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("InventoryUpdated") :: RemoteEvent

local receivedInventoryUpdate = false
local observedItemCount = 0

inventoryStateRemote.OnServerEvent:Connect(function(sender, payload)
	if sender.UserId == bot.UserId then
		receivedInventoryUpdate = true
		observedItemCount = payload.TotalItems or 0
	end
end)

suite:AddStep(
	"Spawn simulated bot in game arena",
	5,
	function()
		bot:SpawnCharacter(CFrame.new(0, 5, 0))
	end,
	function()
		local char = bot.Character
		if char and char.PrimaryPart and char.PrimaryPart.Position.Y > 0 then
			return true, ""
		end
		return false, "Character RootPart not positioned correctly"
	end
)

suite:AddStep(
	"Navigate to Shop Trigger Zone",
	10,
	function()
		task.spawn(function()
			bot:MoveToAsync(Vector3.new(20, 0, 20), 8)
		end)
	end,
	function()
		local root = bot.Character and bot.Character.PrimaryPart
		if not root then return false, "No root part" end
		local distance = (root.Position - Vector3.new(20, 0, 20)).Magnitude
		if distance <= 4 then
			return true, ""
		end
		return false, `Bot distance is {distance}; expected <= 4`
	end
)

suite:AddStep(
	"Trigger Purchase via Remote Contract",
	5,
	function()
		receivedInventoryUpdate = false
		-- Pass the bot's raw identity directly or route through normal client-event path
		bot:InvokeServerRemote(purchaseRemote, "iron_sword_01")
	end,
	function()
		if receivedInventoryUpdate and observedItemCount > 0 then
			return true, ""
		end
		return false, `Waiting for inventory replication event (Received: {receivedInventoryUpdate})`
	end
)

local passed = suite:Run()
bot:Destroy()

if not passed then
	error("CoreGameplaySmokeTest failed verification assertions.")
end
```

### Step 6: Hook Execution into CI via Headless Runners
For CI/CD (GitHub Actions), run the place file containing the suite using `run-in-roblox`. Create an orchestrator script that listens for completion and exits cleanly.

```yaml
# .github/workflows/smoke-test.yml
name: Smoke Tests
on: [push, pull_request]

jobs:
  run-smoke-tests:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Install Tools (Aftman)
        uses: ok-nick/setup-aftman@v0.4.2

      - name: Build Test Place
        run: rojo build test-place.project.json --output Build/TestPlace.rbxl

      - name: Execute Headless Tests in Roblox Engine
        run: |
          run-in-roblox --place Build/TestPlace.rbxl --script Scripts/CI/RunSmokeSuite.luau
```

Create the CI runner harness entry script:
```lua
-- Scripts/CI/RunSmokeSuite.luau
local ScriptContext = game:GetService("ScriptContext")
local TestService = game:GetService("TestService")

local hasErrors = false

ScriptContext.Error:Connect(function(message, stackTrace)
	print("[FATAL ENGINE ERROR]:", message)
	print(stackTrace)
	hasErrors = true
end)

-- Allow test scripts under ServerScriptService to run to completion
local maxWaitSeconds = 60
local startTime = os.clock()

while (os.clock() - startTime) < maxWaitSeconds do
	task.wait(1)
	-- Signal written by test runner when complete
	if _G.SMOKE_TESTS_COMPLETED then
		break
	end
end

if not _G.SMOKE_TESTS_COMPLETED then
	TestService:Error("[TIMEOUT] Smoke test suite failed to complete within limit.")
	os.exit(1)
end

if hasErrors or _G.SMOKE_TESTS_FAILED then
	TestService:Error("[FAILURE] Smoke tests completed with errors.")
	os.exit(1)
end

TestService:Message("[SUCCESS] All smoke test scenarios passed without unhandled exceptions.")
os.exit(0)
```

---

## Prompt Templates

### Template 1: Generate a Headless Engine-Agnostic Smoke Test
Use this template to generate unit-level and domain-level smoke tests for pure Luau systems that run inside Lune or Lemur.

```text
Act as a Principal Roblox Systems Engineer. Write a headless, engine-agnostic smoke test suite in Luau for the following system:

[SYSTEM CONTEXT / SYSTEM LUAU MODULE]

Requirements:
1. Provide a zero-dependency mock environment for necessary Roblox globals (task.wait, task.spawn, os.clock, and any basic Instance proxies needed).
2. Mock DataStoreService behavior including a 6-second cooldown on consecutive SetAsync/UpdateAsync calls to identical keys and custom failure injection.
3. Test 3 distinct scenarios:
   a. Happy-path initialization and data read/write.
   b. Handling corrupted, empty, or outdated data schema payloads.
   c. Deadlock prevention when network/DataStore requests throw runtime errors or timeouts.
4. Implement a custom assertion engine with deep structural equality checking for tables and detailed failure messages.
5. Do not use external libraries. Output pure, clean, readable Luau code with explicit types.
```

### Template 2: Build an In-Engine Stress and Soak Bot Controller
Use this template to generate a multi-agent playtest bot capable of simulating concurrent load in a live game or local Studio test.

```text
Act as a Principal Roblox Infrastructure Engineer. Create a production-ready Playtest Bot Harness designed to run inside ServerScriptService in a real Roblox engine instance.

Game Architecture Specs:
- Movement: [e.g., standard Humanoid / NavMesh Pathfinding / Custom physics hovercraft]
- Interaction Points: [e.g., TouchTransmitters, ProximityPrompts, RemoteEvents for shop purchases]
- Target Concurrency: [e.g., 20 simultaneous bot agents]

Provide:
1. A BotController module that spawns custom non-Player character models (R15 or R6 rigs) with randomized archetypes (e.g., Aggressive Explorer, Buyer, Idle Drop-out).
2. Explicit state-machine behaviors for the bots (Patrolling via PathfindingService, inter-bot distance management, invoking Remotes at realistic human intervals between 150ms and 800ms).
3. Telemetry tracking that captures server frame budget (RunService.Heartbeat intervals), physics stepping duration, and memory footprint (Stats:GetTotalMemoryUsageMb()).
4. An automated tear-down sequence that safely cleans up all physics constraints, rigs, and signal connections to prevent memory leaks during prolonged soak runs.
```

---

## Pitfalls

### 1. The Concrete Player Instance Trap
**The Failure:** Test systems attempt to create fake players using `Instance.new("Player")` or attempt to write to read-only engine properties like `player.UserId` or `player.Character`.
**The Consequence:** Luau runtime terminates with `Argument 1 missing or nil` or `Cannot create an instance of type Player from Lua`.
**The Solution:** Wrap player references in an adapter interface. Code should operate against a `Session` or `PlayerHandle` table that surfaces properties like `UserId`, `Character`, and an abstract `SendRemote(...)` method. In production, pass the real player wrapped in a `RealPlayerAdapter`; in tests, pass a `SimulatedPlayer`.

### 2. Remote Timing and Replication Race Conditions
**The Failure:** Tests instantiate a server system and immediately fire a client remote within the exact same frame or millisecond.
**The Consequence:** Client listener bindings (`OnServerEvent`) registered during system initialization have not yet attached or resumed, resulting in dropped packets, missed signals, and false-positive test timeouts.
**The Solution:** Never assume immediate binding. Establish a deterministic initialization lifecycle. Systems must expose an explicit `IsReady()` signal, or the test harness must perform a handshaking ping/pong remote call prior to executing assertions.

### 3. DataStore Limits and Throttling Cascades in CI
**The Failure:** Smoke tests execute against real Roblox test places with live cloud `DataStoreService` enabled, spamming keys with rapid mutations during setup, execution, and teardown.
**The Consequence:** DataStore requests throw 429 / 502 HTTP errors or hit engine request throttling (`60 + 10 * NumPlayers` limit). The test suite fails not from logic regressions, but from API budget starvation.
**The Solution:** Enforce complete mocking of `DataStoreService` in automated suites. If testing the live Open Cloud persistence pipeline, serialize tests using an asynchronous queue that respects the 6-second-per-key write cooldown and dynamically tracks remaining request budgets.

### 4. StreamingEnabled Nil References
**The Failure:** Bot logic assumes `workspace.Map.Interactables.ShopCounter` or other character assets exist in memory permanently, using direct indexing: `workspace.Map.Interactables.ShopCounter.ProximityPrompt`.
**The Consequence:** With `StreamingEnabled` turned on, parts outside the local streaming radius are unstreamed. Bot scripts crash with index nil errors when trying to locate waypoints or interactables.
**The Solution:** Force simulated bots to navigate using server-side coordinates directly, or replicate `Player.ReplicationFocus` behavior on simulated entities. Always verify spatial queries using streaming-safe methods like `workspace:WaitForChild()` or by calling `player:RequestStreamAroundAsync(targetVector)`.

### 5. Memory Leaks Causing False Soak-Test Failures
**The Failure:** Re-running test suites across multiple simulated rounds fails to disconnect anonymous functions attached to `RunService.Heartbeat`, `RunService.Stepped`, or `RemoteEvent.OnServerEvent`.
**The Consequence:** Memory usage continuously climbs across sequential tests. Old closures continue responding to simulated events, causing multiple competing state updates and sporadic assertion failures.
**The Solution:** Structure every test and bot