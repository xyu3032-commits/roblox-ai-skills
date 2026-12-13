---
name: roblox-rpg-quest-system
description: Use when a developer needs to build a complete RPG quest system in a Roblox project, including main/side/daily quests, state machine control, idempotent reward grants, shared party progress, and map tracking. Provides guidelines for a modular code architecture and preventing data concurrency issues.
---

# Roblox RPG Quest System Implementation Guide

## Trigger Conditions
- The developer needs to build or refactor an RPG quest system from scratch in a Roblox project.
- The project needs to handle persistent player quest data, shared party kill/collection progress, map objective guidance, and security protections against network exploits that claim rewards repeatedly.

## Procedure

### Step 1: Define the Quest Data Structure and Configuration (`ReplicatedStorage/Configs/QuestConfig.lua`)
- **Input**: Quest type (Main/Side/Daily), prerequisites, target counts, and reward definitions.
- **Action**: Create a ModuleScript that exports a strongly typed quest configuration table.
- **Output**: Provide static quest configuration shared by the server and client.
- **Checkpoint**: The configuration table contains a unique `QuestId`, and the reward structure is clear.

```lua
local QuestConfig = {}

export type QuestReward = {
	Cash: number,
	Exp: number,
	Items: { [string]: number }?
}

export type QuestTarget = {
	Type: "Kill" | "Collect" | "Talk",
	TargetId: string,
	RequiredAmount: number
}

export type QuestDef = {
	QuestId: string,
	Type: "Main" | "Side" | "Daily",
	Title: string,
	Description: string,
	MinLevel: number,
	PrerequisiteQuestId: string?,
	Targets: { QuestTarget },
	Rewards: QuestReward,
	NpcName: string
}

QuestConfig.Quests = {
	["Q_MAIN_01"] = {
		QuestId = "Q_MAIN_01",
		Type = "Main",
		Title = "First Trial",
		Description = "Talk to the village elder and defeat 5 wolves",
		MinLevel = 1,
		PrerequisiteQuestId = nil,
		Targets = {
			{ Type = "Kill", TargetId = "Wolf", RequiredAmount = 5 }
		},
		Rewards = { Cash = 100, Exp = 200 },
		NpcName = "VillageElder"
	}
}

return QuestConfig
```

### Step 2: Establish a Persistent Data Model and Versioned Keys (`ServerScriptService/QuestData.lua`)
- **Input**: Player object.
- **Action**: Use `DataStoreService` to manage data, with a `v1_` key prefix to ensure safe schema upgrades.
- **Output**: Provide interfaces for reading and saving player quest state.
- **Checkpoint**: Each player has `ActiveQuests`, `CompletedQuests`, and `ProcessedRequests` for deduplication.

```lua
local DataStoreService = game:GetService("DataStoreService")
local QuestDataStore = DataStoreService:GetDataStore("RPG_QuestSystem_v1")

local QuestData = {}
local KEY_PREFIX = "v1_Player_"

function QuestData.LoadPlayerData(player: Player)
	local key = KEY_PREFIX .. player.UserId
	local success, result = pcall(function()
		return QuestDataStore:GetAsync(key)
	end)
	
	if success and result then
		return result
	else
		return {
			ActiveQuests = {},      -- { [QuestId]: { TargetsProgress = { [1] = 0 }, State = "InProgress" } }
			CompletedQuests = {},   -- { [QuestId] = timestamp }
			ProcessedRequests = {}  -- { [RequestId] = true } idempotency markers
		}
	end
end

function QuestData.SavePlayerData(player: Player, data: table)
	local key = KEY_PREFIX .. player.UserId
	local success, err = pcall(function()
		QuestDataStore:UpdateAsync(key, function(oldData)
			return data
		end)
	end)
	if not success then
		warn("DataStore Save Failed for " .. player.UserId .. ": " .. tostring(err))
	end
end

return QuestData
```

### Step 3: Implement the Accept-Progress-Hand-In State Machine and Idempotent Reward Grants (`ServerScriptService/QuestService.lua`)
- **Input**: Client-triggered `RemoteFunction` / `RemoteEvent` requests.
- **Action**: The server strictly validates player eligibility and handles accept/progress/hand-in state transitions. Use a unique `requestId` to prevent duplicate reward grants. NPCs pay in-game cash to create a closed economic loop.
- **Output**: Update player quest state and grant Cash/Exp rewards accurately.
- **Checkpoint**: Even if the client sends the hand-in request repeatedly, the same `requestId` grants rewards only once.

```lua
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local QuestConfig = require(ReplicatedStorage.Configs.QuestConfig)
local QuestData = require(script.Parent.QuestData)

local QuestService = {}
local Cache = {} -- { [UserId]: PlayerData }

local QuestState = {
	NotStarted = "NotStarted",
	InProgress = "InProgress",
	ReadyToHandIn = "ReadyToHandIn",
	Completed = "Completed"
}

function QuestService.AcceptQuest(player: Player, questId: string): boolean
	local data = Cache[player.UserId]
	local config = QuestConfig.Quests[questId]
	if not config or data.ActiveQuests[questId] or data.CompletedQuests[questId] then
		return false
	end
	
	data.ActiveQuests[questId] = {
		State = QuestState.InProgress,
		Progress = {0}
	}
	return true
end

function QuestService.ClaimReward(player: Player, questId: string, requestId: string): (boolean, string)
	local data = Cache[player.UserId]
	local config = QuestConfig.Quests[questId]
	
	if not data or not config then return false, "Invalid Quest" end
	if data.ProcessedRequests[requestId] then
		return false, "Duplicate RequestId" -- reject idempotently
	end
	
	local questState = data.ActiveQuests[questId]
	if not questState or questState.State ~= QuestState.ReadyToHandIn then
		return false, "Quest Not Ready"
	end
	
	-- Mark the request to prevent replay attacks
	data.ProcessedRequests[requestId] = os.time()
	
	-- Move the quest from active to completed
	data.ActiveQuests[questId] = nil
	data.CompletedQuests[questId] = os.time()
	
	-- Closed economic loop: the NPC pays out in-game cash and experience
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local cash = leaderstats:FindFirstChild("Cash")
		if cash then cash.Value += config.Rewards.Cash end
	end
	
	return true, "Success"
end

return QuestService
```

### Step 4: Shared Party Progress Logic (`ServerScriptService/PartyService.lua`)
- **Input**: An objective count change event triggered by a party member (such as killing a monster).
- **Action**: Validate the killer's party, then iterate through party members within the specified range and update their quest progress.
- **Output**: All eligible party members receive the same increase in quest objective progress.
- **Checkpoint**: Party members more than 100 Studs away do not receive shared progress.

```lua
local PartyService = {}

function PartyService.ShareProgress(killer: Player, targetId: string, amount: number)
	local killerParty = PartyService.GetParty(killer)
	local maxShareDistance = 100
	
	local eligiblePlayers = { killer }
	if killerParty then
		for _, member in ipairs(killerParty.Members) do
			if member ~= killer and member.Character and killer.Character then
				local dist = (member.Character.PrimaryPart.Position - killer.Character.PrimaryPart.Position).Magnitude
				if dist <= maxShareDistance then
					table.insert(eligiblePlayers, member)
				end
			end
		end
	end
	
	for _, member in ipairs(eligiblePlayers) do
		-- Call QuestService.AdvanceQuestTarget(member, targetId, amount)
	end
end

function PartyService.GetParty(player: Player)
	-- Consult the official documentation: <Array/Table Management or Custom Party Structs>
	return nil 
end

return PartyService
```

### Step 5: Client Quest Tracking UI and Map Guidance (Beam / BillboardGui) (`StarterPlayer/StarterPlayerScripts/QuestClient.lua`)
- **Input**: Quest update data synchronized by the server.
- **Action**: Update the UI List, create or update a `Beam` guide line pointing to the target NPC, and add a `BillboardGui` marker above the target.
- **Output**: Quest objectives update on the player's screen in real time, and a beam route appears in the scene.
- **Checkpoint**: When a quest is completed or abandoned, automatically destroy the `Beam` and `Attachment` instances in 3D space to prevent memory leaks.

```lua
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local LocalPlayer = Players.LocalPlayer

local currentBeam: Beam? = nil
local currentAttachment1: Attachment? = nil

local function RemoveTracker()
	if currentBeam then currentBeam:Destroy() currentBeam = nil end
	if currentAttachment1 then currentAttachment1:Destroy() currentAttachment1 = nil end
end

local function TrackNpc(targetNpcModel: Model)
	RemoveTracker()
	if not targetNpcModel or not targetNpcModel:FindFirstChild("HumanoidRootPart") then return end
	
	local char = LocalPlayer.Character or LocalPlayer.CharacterAdded:Wait()
	local hrp = char:WaitForChild("HumanoidRootPart")
	
	local att0 = hrp:FindFirstChild("RootRigAttachment") or Instance.new("Attachment", hrp)
	local att1 = Instance.new("Attachment")
	att1.Parent = targetNpcModel.HumanoidRootPart
	
	local beam = Instance.new("Beam")
	beam.Attachment0 = att0
	beam.Attachment1 = att1
	beam.FaceCamera = true
	beam.Width0 = 0.5
	beam.Width1 = 0.5
	beam.Color = ColorSequence.new(Color3.fromRGB(255, 215, 0))
	beam.Parent = hrp
	
	currentBeam = beam
	currentAttachment1 = att1
end
```

---

## Roblox Platform Pitfalls

1. **3D Instances Missing Due to StreamingEnabled**
   - *Pitfall*: When `Workspace.StreamingEnabled` is enabled, remote NPCs or target objects may not be loaded on the client (and may be `nil`). Accessing their `HumanoidRootPart` directly can cause the script to hang or throw an error.
   - *Solution*: Use `Workspace:WaitForChild()` or `LocalPlayer:RequestStreamAroundAsync()` to preload the area before searching for the target NPC on the client, and add `nil` checks for 3D markers.

2. **Frequent DataStoreService Writes Trigger Rate Limits**
   - *Pitfall*: Calling `SetAsync` every time quest progress updates (for example, kill count changing from 1/10 to 2/10) can quickly exceed API limits (60 + player count * 10 requests per minute).
   - *Solution*: Keep quest progress updates only in the server's in-memory `Cache`. Batch and flush them to the DataStore when the player leaves the game (`Players.PlayerRemoving`), the server shuts down (`BindToClose`), or on a timer (such as every 5 minutes).

3. **High Client Network Latency Causes Multiple Hand-Ins (Double-Claim Exploit)**
   - *Pitfall*: When the network is lagging, a player may click “Complete Quest” repeatedly, triggering concurrent `RemoteFunction` calls. Without server-side locking or idempotency handling, Cash rewards may be granted repeatedly.
   - *Solution*: The client generates a globally unique GUID as the `requestId` (using `HttpService:GenerateGUID(false)`). The server maintains a set of processed `requestId` values and uses a distributed lock mechanism; if a `requestId` already exists, discard the request immediately.

4. **Memory Leaks Caused by Beam Attachments**
   - *Pitfall*: When switching quests or resetting a character (`CharacterAdded`), `Attachment` / `Beam` instances created on the old character or scene NPC may not be cleaned up.
   - *Solution*: Explicitly call a cleanup function when the character dies, quest state changes, or the player disconnects, and set the references to `nil`.

---

## Verification Method

### Device and Scene Setup
- **Device**: Roblox Studio simulation environment, 2-player multiplayer test mode (Local Server 2 Players).
- **Scene**: A server script with `QuestService` attached, containing an NPC Model (`VillageElder`) and a monster Model (`Wolf`).

### Test Steps
1. **Quest Acceptance Test**: Player1 approaches the NPC and triggers an interaction. Check that the Client quest list displays `[Main] First Trial (0/5)`.
2. **Shared Party Progress Test**: Player1 and Player2 form a party. Player1 kills 1 wolf within 30 Studs of Player2.
3. **Long-Distance Progress Check**: Player2 moves to more than 150 Studs away, and Player1 kills 1 more wolf.
4. **Exploit Prevention/Idempotency Test**: Use the Command Bar to simulate a client and send 5 `ClaimReward` requests to the server within 0.1 seconds using the **same** `requestId`.
5. **Disconnect Persistence Test**: Player1 leaves the game. After Studio stops running, restart it and rejoin the game.

### Pass Criteria
- **Step 1**: The UI renders successfully, a `BillboardGui` question mark appears above the NPC target, and a yellow `Beam` is created between the client and PlayerRootPart.
- **Step 2**: Player1 and Player2's quest progress both update to `(1/5)`.
- **Step 3**: Player1's progress updates to `(2/5)`, while Player2's progress at a distance remains unchanged at `(1/5)`.
- **Step 4**: The server accepts only the first request, which returns `Success`. The next 4 requests return `Duplicate RequestId`, and the player's `leaderstats.Cash` increases by 100 Cash only once.
- **Step 5**: After rejoining the game, `ActiveQuests` state and progress are restored correctly, and the DataStore reports no errors.

### Troubleshooting
- **Data Not Persisting**: Check whether API Requests are enabled for `DataStoreService` (Studio Settings -> Security -> Enable API Services).
- **Beam Points to the Wrong Location**: Check that the `Attachment` is correctly attached to `HumanoidRootPart` and was not destroyed prematurely due to Streaming unloading it.
- **Duplicate Reward Claims Not Blocked**: Check whether the `requestId` is generated once by the client and passed along, or whether the server's in-memory `Cache` was reset before writing to the DataStore.
