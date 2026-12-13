---
name: roblox-rpg-quest-system
description: 当开发者需要在 Roblox 项目中构建包含主线/支线/日常任务、状态机控制、幂等奖励发放、组队进度共享及地图追踪功能的完整 RPG 任务系统时使用，用于提供模块化代码架构与防止数据并发异常的规范指南。
---

# Roblox RPG 任务系统实现指南

## 触发条件
- 开发者需要在 Roblox 项目中从零构建或重构 RPG 任务机制。
- 项目需要处理玩家任务数据持久化、组队共享击杀/采集进度、地图目标指引以及防止网络刷重领奖励的安全防护。

## 操作步骤

### 步骤 1：定义任务数据结构与配置 (`ReplicatedStorage/Configs/QuestConfig.lua`)
- **输入**：任务类型（Main/Side/Daily）、前置条件、目标计数、奖励定义。
- **动作**：创建 ModuleScript，导出强类型的任务配置表。
- **输出**：提供静态任务配置供服务端与客户端共用。
- **检查点**：配置表包含唯一的 `QuestId`，且奖励结构清晰。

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
		Title = "初步试炼",
		Description = "与村长交谈并击败 5 只野狼",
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

### 步骤 2：建立持久化数据模型与版本化键值 (`ServerScriptService/QuestData.lua`)
- **输入**：Player 对象。
- **动作**：使用 `DataStoreService` 管理数据，采用 `v1_` 键前缀确保架构升级安全。
- **输出**：提供玩家任务状态读取与保存接口。
- **检查点**：每个玩家包含 `ActiveQuests`、`CompletedQuests` 和用于防重的 `ProcessedRequests`。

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
			ProcessedRequests = {}  -- { [RequestId] = true } 幂等标记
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

### 步骤 3：实现接取-推进-交付状态机与幂等奖励发放 (`ServerScriptService/QuestService.lua`)
- **输入**：客户端触发的 `RemoteFunction` / `RemoteEvent` 请求。
- **动作**：服务端强校验玩家资格，执行接取/推进/交付状态流转，通过唯一 `requestId` 防重复发放奖励。NPC 付游戏现金形成经济闭环。
- **输出**：更新玩家任务状态并准确发放 Cash/Exp 奖励。
- **检查点**：即便客户端重复发送交付请求，同一 `requestId` 仅发放一次奖励。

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
		return false, "Duplicate RequestId" -- 幂等拒绝
	end
	
	local questState = data.ActiveQuests[questId]
	if not questState or questState.State ~= QuestState.ReadyToHandIn then
		return false, "Quest Not Ready"
	end
	
	-- 标记请求，防止重放攻击
	data.ProcessedRequests[requestId] = os.time()
	
	-- 移出进行中，放入已完成
	data.ActiveQuests[questId] = nil
	data.CompletedQuests[questId] = os.time()
	
	-- 经济闭环：NPC 结算游戏现金与经验
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local cash = leaderstats:FindFirstChild("Cash")
		if cash then cash.Value += config.Rewards.Cash end
	end
	
	return true, "Success"
end

return QuestService
```

### 步骤 4：组队进度共享逻辑 (`ServerScriptService/PartyService.lua`)
- **输入**：队员触发的目标计数变更事件（如击杀怪物）。
- **动作**：校验击杀者队伍，遍历同队且在指定范围内的队友，同步推进任务进度。
- **输出**：全队符合条件的成员同步增加任务目标进度。
- **检查点**：超出 100 Studs 范围的队友不会收到共享进度。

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
		-- 调用 QuestService.AdvanceQuestTarget(member, targetId, amount)
	end
end

function PartyService.GetParty(player: Player)
	-- 需查官方文档：<Array/Table Management or Custom Party Structs>
	return nil 
end

return PartyService
```

### 步骤 5：客户端任务追踪 UI 与地图指引（Beam / BillboardGui）(`StarterPlayer/StarterPlayerScripts/QuestClient.lua`)
- **输入**：服务端同步的任务更新数据。
- **动作**：更新 UI List，创建/更新指向目标 NPC 的 `Beam` 指引线和目标头顶 `BillboardGui` 标记。
- **输出**：玩家屏幕实时更新任务目标，场景中出现光束路线。
- **检查点**：当任务完成或放弃时，自动销毁 3D 空间中的 `Beam` 与 `Attachment` 实例，避免内存泄漏。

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

## Roblox 平台坑

1. **StreamingEnabled 导致的 3D 实例丢失**
   - *坑点*：开启 `Workspace.StreamingEnabled` 后，远端 NPC 或目标物体在客户端可能未加载（为 `nil`），直接访问其 `HumanoidRootPart` 会导致脚本挂起或抛错。
   - *解法*：在客户端寻找目标 NPC 前使用 `Workspace:WaitForChild()` 或 `LocalPlayer:RequestStreamAroundAsync()` 预加载区域，并对 3D Marker 增加 `nil` 防御校验。

2. **DataStoreService 频繁写入触发频次限制 (Rate Limits)**
   - *坑点*：每当任务进度更新（如打怪计数 1/10 -> 2/10）就调用 `SetAsync`，会迅速超出 API 限额（每分钟 60 + 玩家数 * 10 次）。
   - *解法*：任务进度更新仅保存在服务端内存 `Cache` 中，仅在玩家离开游戏 (`Players.PlayerRemoving`)、服务关闭 (`BindToClose`) 或定时器（如每 5 分钟）批量统一刷入 DataStore。

3. **客户端网络高延迟导致多次交付（Double-Claim Exploit）**
   - *坑点*：玩家在网络卡顿时连续点击“完成任务”，多次并发触发 `RemoteFunction`，若服务端无锁或无幂等处理，会导致重复发放奖励 Cash。
   - *解法*：客户端生成全局唯一 GUID 作为 `requestId`（使用 `HttpService:GenerateGUID(false)`），服务端维护已处理 `requestId` 集合并使用分布式锁机制；若 `requestId` 已存在则直接丢弃。

4. **Beam 挂载导致内存泄漏**
   - *坑点*：切换任务或角色重置 (`CharacterAdded`) 时未清理创建在旧角色或场景 NPC 上的 `Attachment` / `Beam`。
   - *解法*：在角色死亡、任务状态变更、玩家断开连接时，显式调用清理函数并将其设置为 `nil`。

---

## 验证方法

### 设备与场景设置
- **设备**：Roblox Studio 模拟环境、2 位玩家多人联机测试模式（Local Server 2 Players）。
- **场景**：挂载有 `QuestService` 的服务端脚本，包含一个 NPC Model (`VillageElder`) 及怪物 Model (`Wolf`)。

### 测试步骤
1. **接取测试**：Player1 靠近 NPC，触发交互，检查 Client 任务列表是否显示 `[主线] 初步试炼 (0/5)`。
2. **组队进度共享测试**：Player1 与 Player2 组队，Player1 在距 Player2 30 Studs 处击杀 1 只野狼。
3. **远距离进度校验**：Player2 移动至 150 Studs 外，Player1 再次击杀 1 只野狼。
4. **防刷/幂等性测试**：使用 Command Bar 模拟客户端，使用**相同的** `requestId` 在 0.1 秒内连续向服务端发起 5 次 `ClaimReward` 请求。
5. **断线持久化测试**：Player1 退出游戏，Studio 停止运行后重新启动并进入游戏。

### 通过标准
- **步骤 1**：UI 成功渲染，NPC 目标头上显示 `BillboardGui` 问号，且客户端与 PlayerRootPart 间生成黄色 `Beam`。
- **步骤 2**：Player1 与 Player2 的任务进度同时变为 `(1/5)`。
- **步骤 3**：Player1 进度变为 `(2/5)`，远处的 Player2 进度保持 `(1/5)` 不变。
- **步骤 4**：服务端仅通过第 1 次请求，返回 `Success`，后 4 次请求均返回 `Duplicate RequestId`，玩家 `leaderstats.Cash` 仅增加一次 100 Cash。
- **步骤 5**：重新进入游戏后，`ActiveQuests` 状态与进度准确恢复，DataStore 无报错。

### 失败排查
- **数据未能持久化**：检查 `DataStoreService` 是否在 API Requests 开启状态（Studio Settings -> Security -> Enable API Services）。
- **Beam 指向位置错乱**：检查 `Attachment` 是否正确挂载在 `HumanoidRootPart` 上，且未因 Streaming 卸载而被提前销毁。
- **重复领奖拦截失败**：检查 `requestId` 是否由客户端单次生成并传递，或者服务端内存 `Cache` 是否在写入 DataStore 前被重置。
