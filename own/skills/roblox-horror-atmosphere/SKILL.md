---
name: roblox-horror-atmosphere
description: 当在 Roblox 恐怖游戏中搭建或调优光影雾效、手电筒、环境与假方位音效、跳吓预算、幻觉系统、做旧贴图、怪物贴脸演出及普通人道具观感时使用，用于输出可直接落地的客户端/服务端氛围架构与 Studio 验收规范。
---

# Roblox 恐怖游戏氛围开发技能

本技能面向 Roblox 恐怖玩法，围绕**普通人主角视角**构建可控、可复用、低性能开销的氛围系统。所有运行时视觉/音效/幻觉演出均在客户端驱动，服务端仅做状态同步与预算校验；菜单类全屏界面仅保留在大厅（Lobby），局内严禁弹出复杂菜单 UI。

## 触发条件

满足以下任一条件时执行本技能：

- 新建或重构 Roblox 恐怖关卡的 `Lighting`、雾效（Atmosphere）、全局照明与手电筒系统。
- 编写环境声分层、假方位声（False Directional Audio）触发器或跳吓（Jumpscare）调度器与变体池。
- 实现受限频次的幻觉系统（标准普通档：10 分钟内最多触发 4 次）。
- 制作无血浆的做旧恐怖贴图材质规范、怪物贴脸近距离演出（Close-Up Encounter）或普通人日常/应急道具外观与手感表现。

## 操作步骤

### 1. 配置光影、雾效与手电筒可见下限

- **输入**：关卡场景区域配置、主角手电筒参数、环境底光下限要求。
- **动作**：在 `Lighting` 中配置 `Atmosphere` 与环境光参数，保留可辨识的最低可见度（严禁纯黑死黑，确保墙体轮廓、门框与地面走向在近距或弱环境光下仍可分辨）；在客户端 `LocalScript` 中控制手电筒 `SpotLight` 的亮度、锥角与轻微晃动，按局内状态切换开关（需查官方文档：Lighting Atmosphere 与 SpotLight 属性细节）。
- **输出**：`ReplicatedStorage/Modules/AtmosphereConfig.lua` 与客户端手电筒控制脚本。
- **检查点**：暗区与雾区是否存在完全不可辨识的 `0,0,0` 纯黑区域；手电筒开启/关闭切换是否无卡顿且不破坏局内无菜单 UI 原则。

```lua
-- ReplicatedStorage/Modules/AtmosphereConfig.lua
local AtmosphereConfig = {
	MinAmbientFloor = Color3.fromRGB(22, 24, 30), -- 可见下限，不全黑
	FogDensityNormal = 0.28,
	FogDensityTension = 0.45,
	Flashlight = {
		Brightness = 2.2,
		Angle = 52,
		Range = 36,
		SwayAmplitude = 0.015,
	},
}

return AtmosphereConfig
```

### 2. 搭建环境声层与假方位声系统

- **输入**：空间声源锚点、环境底噪素材、假方位声触发区域与冷却时间。
- **动作**：将音效拆分为常驻环境声层（风声、老旧管道、远处低频）与单次/短促事件层；在玩家侧前方或侧后方生成临时 `Part` 或 `Attachment` 播放“假方位声”（如脚步声、敲击声、低语），声源到达或触发后按短生命周期销毁，不绑定真实危险实体位置。
- **输出**：`ReplicatedStorage/Modules/AudioCueRegistry.lua` 与客户端空间音效播放器。
- **检查点**：多声源叠加时是否出现爆音或音量失控；假方位声是否与玩家真实威胁方位区分开，避免玩家形成机械条件反射。

### 3. 建立跳吓预算与变体调度器

- **输入**：单局时长、跳吓冷却窗口、可用跳吓变体列表（音效/光影闪现/物体坠落/遮挡物闪现）。
- **动作**：在客户端维护跳吓预算计数器与最小间隔计时器，强制轮换不同变体（禁止连续两次完全相同的跳吓套路）；高强度事件后插入平静缓冲期，防止感官疲劳。
- **输出**：`ReplicatedStorage/Modules/JumpscareBudget.lua` 与变体调度模块。
- **检查点**：短时间内是否出现连续高频跳吓；同一变体是否被无脑重复触发。

```lua
-- ReplicatedStorage/Modules/JumpscareBudget.lua
local JumpscareBudget = {
	MaxPerFiveMinutes = 2,
	MinIntervalSeconds = 45,
	Variants = { "AudioSpike", "LightFlicker", "PropDrop", "ShadowPeek" },
}

function JumpscareBudget.canTrigger(lastTriggerClock: number, recentCount: number, nowClock: number): boolean
	if (nowClock - lastTriggerClock) < JumpscareBudget.MinIntervalSeconds then
		return false
	end
	return recentCount < JumpscareBudget.MaxPerFiveMinutes
end

return JumpscareBudget
```

### 4. 实现普通档幻觉系统（10 分钟上限 4 次）

- **输入**：玩家当前理智/紧张状态、10 分钟滑动时间窗口内的已触发幻觉记录、幻觉表现类型（视觉残影、空间音效偏移、局部光影扭曲）。
- **动作**：在客户端幻觉控制器中严格执行**普通档预算：10 分钟内最多触发 4 次**；每次幻觉限时结束并清理临时特效/音效，确保不篡改真实碰撞体或核心关卡解谜状态；局内仅保留极简状态提示，不弹菜单 UI。
- **输出**：`ReplicatedStorage/Modules/HallucinationController.lua`（客户端执行）。
- **检查点**：统计任意连续 10 分钟窗口内幻觉触发次数是否严格 `<= 4`；幻觉结束后场景与玩家状态是否干净恢复。

```lua
-- ReplicatedStorage/Modules/HallucinationController.lua
local HallucinationController = {}
HallucinationController.WINDOW_SECONDS = 600
HallucinationController.MAX_PER_WINDOW_NORMAL = 4

local triggerTimestamps: { number } = {}

local function pruneOld(nowSec: number)
	local kept = {}
	for _, ts in ipairs(triggerTimestamps) do
		if (nowSec - ts) <= HallucinationController.WINDOW_SECONDS then
			table.insert(kept, ts)
		end
	end
	triggerTimestamps = kept
end

function HallucinationController.tryTrigger(nowSec: number, variantName: string): boolean
	pruneOld(nowSec)
	if #triggerTimestamps >= HallucinationController.MAX_PER_WINDOW_NORMAL then
		return false
	end
	table.insert(triggerTimestamps, nowSec)
	-- 在客户端执行非致命幻觉表现（如短促残影/局部声效），随后清理
	return true
end

return HallucinationController
```

### 5. 规范无血浆做旧贴图与材质表现

- **输入**：墙面、地面、家具、门窗与道具贴图资产清单及做旧规则。
- **动作**：使用霉斑、剥落漆面、水渍、灰尘、锈蚀、裂纹与陈旧污垢表现年代感与压迫感；**严禁使用血浆、断肢、内脏等血腥表现**；统一控制贴图分辨率与表面粗糙度（Roughness）/法线细节，兼顾氛围与渲染帧率。
- **输出**：美术贴图与材质命名/审查清单（嵌入项目规范文档或配置表）。
- **检查点**：全场景贴图与模型是否零血浆元素；潮湿/金属/木质表面在手电筒照射下反光是否自然不过曝。

### 6. 编排怪物贴脸演出与普通人道具观感

- **输入**：怪物贴脸触发距离、镜头/视角约束参数、普通人道具清单（如老旧手电、打火机、干电池、钥匙、笔记本、应急荧光棒等）。
- **动作**：
  - **怪物贴脸演出**：在近距离遭遇时控制镜头注视引导与短促压迫表现，避免长时间卡死玩家视角或破坏基础移动响应，演出结束后平滑交还控制权。
  - **普通人道具观感**：道具采用生活化、廉价或应急民用外观，**严禁战术装备风**（如军规战术背心、军用导轨枪械、特战夜视仪、特种部队电台等）；手持与检视动作体现普通人的生疏感、微抖与电量/耗材限制。
- **输出**：`ReplicatedStorage/Modules/EncounterConfig.lua` 与道具外观/手感配置。
- **检查点**：道具视觉与动作是否符合“普通人求生”而非“战术小队突击”；怪物贴脸演出是否顺畅且可正常衔接后续逃生/交互。

## Roblox 平台坑

- **纯黑导致迷路与挫败**：把环境光或雾效调到完全看不见结构，会导致玩家在复杂室内反复撞墙卡死；必须保留“可见下限不全黑”。
- **局内误塞大厅菜单 UI**：将暂停大菜单、设置面板或模式选择 UI 放在局内显示，会打断沉浸感并增加输入冲突；菜单 UI 只在大厅出现。
- **客户端与服务端状态混淆**：幻觉、假方位声、跳吓镜头微动属于强客户端体验，若全部走服务端广播或篡改服务端物理碰撞，易产生延迟与作弊/同步风险。
- **战术装备风格违和**：恐怖氛围依赖脆弱感与不确定性；一旦出现战术装备风道具，主角战力预期会被拉高，削弱恐怖张力。
- **高频特效与音效堆叠掉帧**：大量动态光源、高频粒子与未回收的 `Sound` 实例在低端移动设备上极易引发卡顿（需查官方文档：Roblox 移动端性能优化与 Sound 播放管理）。

## 验证方法

| 维度 | 验证内容 | 执行步骤 | 通过标准 | 失败排查 |
| :--- | :--- | :--- | :--- | :--- |
| **设备** | PC 与中低端移动设备帧率及触控/键鼠响应 | 在 Studio 模拟器及真机/低端性能档位下连续游玩 10 分钟 | 帧率波动可控，手电筒、移动与交互无明显掉帧或按键冲突 | 检查同时激活的动态光源数量、粒子发射率及未销毁的临时实例 |
| **场景** | 暗区可见下限、做旧贴图无血浆、大厅与局内 UI 分离 | 走遍最暗走廊、雾区与核心道具点；分别进入大厅与对局场景 | 暗区仍可辨识空间轮廓；无任何血浆贴图；仅大厅展示菜单 UI | 调高 `MinAmbientFloor` 或调整雾密曲线；审查贴图库并清理局内菜单 GUI |
| **步骤** | 光影雾手电、假方位声、跳吓变体、幻觉上限、怪物贴脸、普通人道具 | 触发完整遭遇流程并记录 10 分钟内幻觉与跳吓触发时间戳 | 10 分钟内幻觉 `<= 4` 次；跳吓变体不连续单调；贴脸演出可顺畅退出；道具无战术风 | 检查时间窗口清理逻辑、变体轮换权重与镜头/状态恢复回调 |
| **通过标准** | 综合氛围与规则符合度 | 对照本技能全部检查点逐项核对 | 全部检查点通过且无阻塞性报错 | 定位未达标模块并回退至对应操作步骤重新调优 |
| **失败排查** | 触发次数超限或手感异常定位 | 打印 `HallucinationController` 与 `JumpscareBudget` 时间戳日志及状态机切换日志 | 日志显示预算拦截生效且状态机闭环无残留 | 修复窗口计算边界、重复监听绑定或未清理的 Tween/Sound 引用 |
