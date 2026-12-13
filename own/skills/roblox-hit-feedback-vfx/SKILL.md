---
name: roblox-hit-feedback-vfx
description: 当开发者需要为动作、格斗或射击游戏构建打击反馈系统时使用，用于在保障服务端安全与移动端性能的前提下实现顿帧、震屏、闪光、音画同步与特效节流。
---

# Roblox 打击反馈与命中特效管线

## 触发条件

在 Roblox 体验开发中，当出现以下需求时执行本规范：
- 角色/实体受到近战打击、枪械命中、爆炸波及等伤害交互。
- 需实现高打击感反馈组件：受击闪白、顿帧（Hitstop）、阶梯式震屏（Screen Shake）、浮空受击方向指示（Damage Indicator）、伤害飘字、动态击退。
- 需要解决高频攻击导致的客户端粒子爆炸、Draw Call 过载、Fillrate（填充率）暴跌及多端卡顿问题。

## 操作步骤

### 步骤 1：服务端权威判定与通道分离

- **输入**：攻击者发起的交互请求（位置、目标标识符、技能/武器 ID）。
- **动作**：
  1. 服务端做有效性校验（距离、视线遮挡、冷却、状态机判定）。
  2. 结算数值后，将网络通信分流为两条信道：
     - **可靠信道（Reliable RemoteEvent）**：下发扣血数值与关键状态（死亡、破霸体），用于结算生命值与伤害飘字。
     - **非可靠信道（UnreliableRemoteEvent）**：下发纯表现数据（命中部位、击退冲量、攻击强度等级），广播给周围范围（如 100 螺柱内）的客户端。
- **输出**：服务端校验逻辑；客户端接收网络包事件分发器。
- **检查点**：网络面板（Ctrl+F7）观察高频攻击时 `Data Ping` 和收发包带宽，非关键视觉包丢弃不应影响血量同步。

### 步骤 2：客户端特效节流与资源预算控制（Throttle Layer）

- **输入**：客户端接收到的受击广播数据、受击目标 `Model`、命中强度等级。
- **动作**：
  1. 维护受击目标字典与时间戳记录表 `targetCooldowns[targetInstance]`。
  2. 若同一目标在 0.05 秒（散弹枪、多段切割等场景）内重复触发特效，仅保留伤害数值与微震，丢弃闪白与重度粒子。
  3. 执行移动端粒子与填充率硬预算：
     - 移动端单次受击粒子发射总数（`ParticleEmitter:Emit(count)`）最大限制为 5-8 颗。
     - 限制单场景同时存在的粒子发射器实例数，禁止在高频受击点重复 `Instance.new("ParticleEmitter")`，必须使用对象池（Object Pool）。
- **输出**：节流控制器模块 `FeedbackThrottle.lua`。
- **检查点**：同屏 10 人同时受击时，客户端每秒 `ParticleEmitter:Emit()` 调用次数受控，无脚本执行超时警告。

### 步骤 3：顿帧（Hitstop / Micro-Freeze）实现

- **输入**：命中等级（轻击 0.03s、中击 0.06s、重击/暴击 0.1s）。
- **动作**：
  1. 针对攻击者与受击者的本机客户端，获取其当前活跃的 `AnimationTrack`。
  2. 将攻击者与受击者的动画速度置零：`animTrack:AdjustSpeed(0)`。
  3. 若为重度命中，在客户端微调当前相机视场角（FieldOfView - 1~2度）作为视觉冲击。
  4. 使用 `task.delay(hitstopDuration, function() ... end)` 恢复动画原播放速度 `animTrack:AdjustSpeed(1)` 并复原 FOV。
- **输出**：局部顿帧控制器 `HitstopManager.lua`。
- **检查点**：不要在服务端 `task.wait()` 挂起整个进程；顿帧必须仅在客户端生效，且时长不可超过 0.12 秒，否则玩家会感知为网络延迟。

### 步骤 4：受击材质闪光与受击方向指示

- **输入**：受击角色 `Model`、伤害来源世界坐标。
- **动作**：
  1. **命中闪光（Hit Flash）**：
     - 复用挂载在 Character 下的 `Highlight` 实例（若不存在则获取对象池实例）。
     - 设置 `Highlight.FillColor = Color3.fromRGB(255, 255, 255)`，`Highlight.FillTransparency = 0.3`，`Highlight.OutlineTransparency = 1`。
     - 保持 0.04 秒后立刻将 `FillTransparency` 设回 1（避免超出 Roblox 全局 31 个可见 Highlight 限制）。
  2. **受击方向指示（Direction Indicator）**：
     - 若受击者为本机玩家，计算 `Camera.CFrame.LookVector` 与 `(AttackerPosition - VictimPosition).Unit` 的夹角。
     - 映射为屏幕 UI 的弧形指针旋转角度（`UI.Rotation`），通过 `TweenService` 实现透明度从 0 渐变为 1 再渐隐淡出。
- **输出**：闪烁与方向反馈组件。
- **检查点**：全场同屏受击时，处于活动状态的 `Highlight` 实例计数必须 < 31，超出部分降级为只改动基础零件 `Color` 或跳过。

### 步骤 5：分级震屏与物理击退感

- **输入**：打击强度枚举（Light, Medium, Heavy）、受击者 `HumanoidRootPart`、击退向量。
- **动作**：
  1. **震屏（Camera Shake）**：
     - 在 `RunService.RenderStepped` 管道中叠加相机偏移，禁止直接覆写 `Camera.CFrame`，采用弹簧模型（Spring）或 Perlin 噪声生成 CFrame 增量：
       ```lua
       local offsetCFrame = CFrame.Angles(pitchNoise, yawNoise, rollNoise) * CFrame.new(xOffset, yOffset, 0)
       workspace.CurrentCamera.CFrame = workspace.CurrentCamera.CFrame * offsetCFrame
       ```
     - 分级参数：轻（震幅 0.2，持续 0.1s）、中（震幅 0.5，持续 0.2s）、重（震幅 1.2，持续 0.35s）。
  2. **击退感（Knockback）**：
     - 受击者击退由其本地拥有者（Network Ownership）施加物理，或服务端使用 `BasePart:ApplyImpulse(impulseVector)`。
     - 击退初速度须附带向上的微仰角（如 Y 轴增加 15%~25% 冲量），打破地面摩擦力锁死，产生浮空或推后动势。
- **输出**：震屏弹簧模块 `CameraShaker.lua` 与物理冲击应用逻辑。
- **检查点**：玩家跳跃或移动中受击时，镜头无剧烈跳帧脱节；`LinearVelocity` 或 `ApplyImpulse` 不会引起角色网络重度位移回弹（Rubberbanding）。

### 步骤 6：音画微秒级对齐与空间化

- **输入**：打击材质（金属/血肉/护甲/木质）、三维打击点坐标。
- **动作**：
  1. 从预加载的音频缓存池获取打击音效 `Sound`。
  2. 随机调制音调：`sound.PlaybackSpeed = Random.new():NextNumber(0.92, 1.08)`，消除连击听觉疲劳。
  3. 将音效挂载于打击点生成的无碰撞微型 `Attachment` 上（0.5秒后回收至对象池），开启 3D 空间衰减（`RollOffMaxDistance` 设为 80~120 螺柱）。
  4. 播放同时发射粒子，确保粒子生命周期与音效起音点（Attack Phase）同一帧唤醒。
- **输出**：音效发生器 `HitAudioManager.lua`。
- **检查点**：高频连击（如转轮机枪、高速刺拳）时无音频破音、通道切断（Sound Throttling）现象。

## Roblox 平台坑

1. **Highlight 全局 31 个渲染上限**：
   Roblox 引擎限制同屏最多渲染 31 个 `Highlight`。一旦多目标同时受击，超出上限的 Highlight 会随机丢失或导致整体渲染穿帮。必须严格控制闪光持续时间（≤ 0.05s），或改用单部件材质颜色短暂切换。
2. **移动端填充率（Fillrate）与粒子数预算**：
   移动端对大面积半透明叠加极度敏感。粒子贴图尺寸不得超过 256x256，且禁止使用大尺寸（Size > 10 studs）的多层烟雾粒子重叠受击点。必须严格设定移动端预算：粒子发射量减半、关闭高开销光照粒子。
3. **CameraScript 竞争覆盖**：
   如果在 `RenderStepped` 中直接为 `Camera.CFrame` 赋值而未考虑默认摄像机控制脚本，会导致镜头严重抖动。必须在摄像机默认计算完成后通过叠加（Multiply）增量应用晃动，或在 `BindToRenderStep` 中将优先级设在 `Enum.RenderPriority.Camera.Value + 1`。
4. **网络物理所有权冲突**：
   受击者的 `NetworkOwnership` 属于其客户端。如果服务端直接强行修改 `AssemblyLinearVelocity`，会由于客户端回传物理状态产生“瞬移后退又拉扯回原位”的抖动。优选方案是服务端只同步击退速度指令，由受击者本地执行冲量或位移。
5. **真机判手感，离线渲染不算数**：
   Roblox Studio 模拟器拥有 PC 级的渲染速度与零延迟物理，震屏、顿帧与音效反馈在 Studio 表现顺滑不代表真机体验合格。移动端触控震屏、输入延迟、网络抖动与真实帧率骤降会彻底破坏打击节奏，所有打击反馈必须以真实移动设备实机测试数据为准。

## 验证方法

### 1. 设备与环境
- **低配移动端**：Android 设备（4GB RAM 或更低，如 Mali-G52 级 GPU）、iOS 设备（iPhone 11 级别）。
- **网络条件**：使用网络模拟工具设置 120ms~200ms Ping，模拟弱网丢包环境（丢包率 2%~5%）。

### 2. 测试场景
- **场景 A（单体爆发）**：重武器暴击命中单个假人，验证顿帧、最大震幅、闪光与击退轨迹。
- **场景 B（高频密集）**：散弹/多段攻击同时击中 8 个以上聚集的敌人，验证节流降级、粒子预算上限与 Highlight 丢弃保护。

### 3. 操作与执行步骤
1. 攻击者持散弹武器对假人群体持续射击 10 秒。
2. 观察控制台 Profiler（MicroProfiler：Ctrl+F6 / 移动端开发菜单开启）。
3. 检查受击敌人是否统一发生顿帧与粒子喷溅，记录 FPS 波动范围。
4. 在真机上通过触屏体验打击瞬间的视效节奏、镜头晃动与音画同步度。

### 4. 通过标准
- **性能基准**：低配移动端在多目标同时受击场景下，FPS 不得跌破 45 帧；MicroProfiler 中 `GPU` 耗时无明显阶梯式填充满（Fillrate 无剧烈尖峰）。
- **视觉逻辑**：同屏活动 `Highlight` 数量无论混战多么激烈均不超过 20 个；无粒子重叠产生的严重过曝或纯白方块。
- **网络弹性**：在 150ms 弱网下，击退平滑过渡，无角色瞬移回弹；飘字与血条一致扣减，无幽灵伤害飘字。
- **打击手感**：真机触控操作下，轻击顿挫紧凑，重击停顿（< 0.1s）后镜头微冲与物理飞出衔接连贯，音画在人眼感知中完全同帧。

### 5. 失败排查指引
- **现象：移动端一受击就骤降至 15~20 帧**
  - *排查*：检查受击粒子贴图分辨率与 `Size`。若粒子跨越全屏渲染，极速榨干移动端 Fillrate。将单次发射数量减为 3-5 颗，缩小粒子半径。
- **现象：高频攻击时敌人闪烁消失或变纯黑**
  - *排查*：检查 `Highlight` 实例生命周期。确认在 `task.delay` 回调中安全销毁或从 Model 解绑，禁止无限实例化累计超出 31 个硬上限。
- **现象：震屏导致镜头方向发生不可逆偏移（视角偏向地面或天空）**
  - *排查*：震屏噪声衰减逻辑未回零。弹簧模型必须包含阻尼回归计算，确保震动结束后增量绝对恢复为 `CFrame.identity`。
- **现象：击退在受击者视角有明显“瞬移-拉回”现象**
  - *排查*：检查物理施加权。若受击者为玩家，禁止服务端直接修改 `CFrame` 或 `Position`，改为服务端向受击者客户端发送 `ApplyImpulse` 事件，由物理持有者自身结算冲击。
