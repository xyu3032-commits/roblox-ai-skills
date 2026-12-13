---
name: roblox-screen-effects
description: 当开发者需要实现受伤红闪、低血量视效、毒雾侵蚀、水下环境、昼夜氛围转换或性能分级开关时使用，用于在 Roblox 项目中规范、克制地配置 Lighting 后处理特效并保证全画质流畅。
---

# Roblox 屏幕特效与后处理实现指南

## 触发条件
- 玩家受到攻击、处于低血量、中毒或进入水下区域时，需要动态切换或融合屏幕视觉特效。
- 需要实现基于时间或游戏玩法的昼夜光照氛围切换。
- 需要为恐怖游戏或强视觉风格项目添加屏幕特效，同时兼顾光敏癫痫警告与低配置设备的性能降级。

---

## 操作步骤

### 1. 集中管理与服务架构初始化
1. **步骤描述**：在 `ReplicatedStorage` 下建立特效配置文件夹，并在 `StarterPlayerScripts` 中编写统一的特效管理客户端脚本（`Client`）。
2. **输入动作**：
   - 编写 `ScreenEffectManager` 脚本，负责集中缓存 `Lighting` 服务下的特效实例引用。
   - 确保所有后处理特效实例（`ColorCorrectionEffect`、`BloomEffect`、`DepthOfFieldEffect`、`SunRaysEffect`、`BlurEffect`）作为子节点显式挂载在 `Lighting` 下，禁止运行时频繁创建销毁实例。
3. **输出**：建立可扩展的、单例架构的特效控制器。
4. **检查点**：打印 `Lighting` 子节点，确认所有后处理对象在客户端加载时即已就绪。

### 2. 克制配置基础后处理属性
1. **步骤描述**：根据 Roblox 引擎物理与视觉标准，为全局基础环境设置安全阈值，防止画面过曝或色彩失真。
2. **输入动作**：
   - 调整 `BloomEffect`：`Intensity` 控制在 `0.1` 至 `0.4` 之间，`Threshold` 设为 `0.9` 至 `1.2` 之间，避免高光大面积溢出。
   - 调整 `ColorCorrectionEffect`：`Saturation`（饱和度）和 `Contrast`（对比度）的单项改动绝对值保持在 `[-0.2, 0.3]` 区间内。
   - 配置 `DepthOfFieldEffect`：仅在剧情过场或高精度瞄准时启用，动态调整 `InFocusRadius` 和 `FarIntensity`。
3. **输出**：一组不刺眼、符合现代审美的基础全局滤镜参数。
4. **检查点**：在高画质（Graphics Level 21）和低画质（Graphics Level 1）下切换预览，确认没有出现大面积刺眼白斑。

### 3. 实现状态滤镜：受伤红闪与低血量脉动
1. **步骤描述**：通过 `TweenService` 或 `RunService` 动态驱动 `ColorCorrectionEffect` 的色彩偏移与 `BlurEffect` 的模糊度。
2. **输入动作**：
   - 受伤红闪：瞬间将 `ColorCorrectionEffect.TintColor` 改为偏红数值（如 `Color3.fromRGB(255, 180, 180)`），并在 `0.2` 秒内通过 `TweenService` 平滑恢复为纯白 `Color3.fromRGB(255, 255, 255)`。
   - 低血量状态：当生命值低于阈值时，启用 `BlurEffect`（`Size` 设为 `2` 至 `5`），并使用 `math.sin` 结合 `os.clock()` 让 `ColorCorrectionEffect.Saturation` 或 `TintColor` 呈现周期性脉动。
3. **输出**：具有沉浸感但不会引发玩家强烈不适的动态负面状态反馈。
4. **检查点**：触发受伤事件，确认红闪动画无卡顿，且离开低血量状态后滤镜完全归位不残留。

### 4. 实现环境状态滤镜：毒雾与水下沉浸
1. **步骤描述**：利用 `BlurEffect`、`ColorCorrectionEffect` 和 `Atmosphere` 模拟极端环境。
2. **输入动作**：
   - 毒雾区域：设置 `ColorCorrectionEffect.TintColor` 为荧光绿色（如 `Color3.fromRGB(180, 255, 180)`），同步调高 `BlurEffect.Size` 至 `8` 左右。
   - 水下区域：启用深蓝/青绿色的 `ColorCorrectionEffect.TintColor`，大幅调低 `SunRaysEffect.Intensity`，并配合 `Terrain` 的水体物理属性。
3. **输出**：空间感明确的区域特效切换逻辑。
4. **检查点**：角色进出特定区域时，效果平滑过渡，无突变或穿帮。

### 5. 昼夜氛围与时间交替平滑过渡
1. **步骤描述**：通过脚本渐变 `Lighting.ClockTime`、`Lighting.Brightness` 以及各后处理对象的属性，实现自然的昼夜更替。
2. **输入动作**：
   - 使用 `TweenService` 针对 `Lighting.ClockTime` 从白天（如 `14`）推移至夜晚（如 `0`）。
   - 在时间过渡期间，同步缩减 `SunRaysEffect.Intensity` 至 `0`，并增强夜晚专属的 `BloomEffect`。
3. **输出**：无缝的光影氛围时间流逝。
4. **检查点**：快进时间测试，确认阴影方向、天空盒（Sky）与后处理强度的协同变化没有逻辑冲突。

### 6. 性能分级与玩家个性化开关集成
1. **步骤描述**：实现画质分级降级策略，并强制提供光敏警告与特效弱化开关，满足恐怖游戏及无障碍需求。
2. **输入动作**：
   - 监听 `UserSettings():GetService("UserGameSettings").SavedQualityLevel` 或检测客户端帧率（`RunService.RenderStepped` 帧间隔）。
   - 当检测到低端设备或玩家在设置中勾选「减少闪烁/关闭屏幕特效」时，动态禁用 `BlurEffect`、`DepthOfFieldEffect` 并将高消耗的 `BloomEffect` 强度归零。
   - 恐怖游戏专项：在游戏启动或设置菜单中提供选项，确保极端闪烁特效（如雷电闪光、高频红闪）可被完全关闭，且保留最低可见度下限（Ambient 亮度不得长期为绝对黑色 `0,0,0`）。
3. **输出**：兼顾低配流畅度与合规性的选项控制系统。
4. **检查点**：在设置菜单中切换开关，确认所有全屏后处理能够即时卸载或停止渲染，且不报错。

---

## Roblox 平台坑
- **移动端与低端设备渲染开销**：`DepthOfFieldEffect` 和高强度 `BlurEffect` 在移动端和低端主机上会带来严重的 GPU 填充率开销，导致严重的帧率下降。必须在低画质下默认关闭或削弱。
- **Lighting 实例属性修改的复制延迟**：直接在服务器（Server）频繁修改后处理属性会导致客户端产生明显的网络延迟和视觉抖动。所有后处理动态效果**必须**在客户端（Client Script）本地计算和执行。
- **曝光冲突**：当 `Lighting.Technology` 设置为 Future 时，若 `ColorCorrectionEffect` 的亮度或曝光补偿过高，极易导致局部过曝雪白，需配合 `Lighting.ExposureCompensation` 仔细校准。
- **光敏性合规风险**：高频、强烈的全屏幕红白闪烁容易引发光敏性癫痫。Roblox 平台对违反无障碍或未提供闪烁关闭选项的游戏存在合规审核风险，必须严格遵守。

---

## 验证方法

### 设备场景步骤
1. **PC 高画质测试**：在 Roblox Studio 中将 `GraphicsMode` 设为 Automatic，手动将画质等级拉满（Level 21），进入 Play 模式触发各项特效，肉眼观察色彩融合度与过渡平滑度。
2. **移动端/低端模拟测试**：在 Studio 设备的模拟器中将画质降至最低（Level 1），触发受伤红闪与毒雾，观察是否有画面撕裂、严重卡顿或特效无法消除的情况。
3. **设置开关测试**：打开游戏内设置菜单，勾选“关闭屏幕特效”或“减少闪烁”，验证全屏模糊和剧烈红闪是否被成功移除，且游戏核心交互不受影响。

### 通过标准
- 所有后处理切换均在客户端平滑进行，无服务器同步带来的视觉延迟。
- 低画质或关闭特效选项后，帧率（FPS）保持稳定，无多余的冗余渲染管线开销。
- 恐怖游戏或强视觉刺激场景中包含明确的光敏警告，且核心闪烁/特效具备关闭通道。

### 失败排查
- **现象**：特效切换时画面出现闪烁或瞬间全黑。
  - **排查**：检查是否在客户端和服务端同时对同一个 `Lighting` 属性进行了并发修改，确保逻辑收敛至单一客户端脚本。
- **现象**：低配设备上开启毒雾或水下特效后帧率暴跌至 20 以下。
  - **排查**：检查 `BlurEffect.Size` 是否超出了安全范围（建议不超过 `10`），或未能在低画质下自动降级禁用深度场与强模糊。
