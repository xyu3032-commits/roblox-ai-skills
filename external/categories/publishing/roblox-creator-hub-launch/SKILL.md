---
name: roblox-creator-hub-launch
description: 当准备将 Roblox 体验发布到 Creator Hub 或公开上线时使用，用于完成上线前元数据配置、合规审查、资产授权与版本发布流程。
---

# Roblox Creator Hub 体验上线与发布清单

本 Skill 用于指导 AI 助手或开发者在 Roblox Creator Hub（create.roblox.com）上完成体验（Experience）的公开上线准备、元数据合规校验、音频资产授权以及发布运维操作。

## 触发条件

- 体验开发完成，准备从 Roblox Studio 进行首次公开上线（Public Launch）。
- 体验需要更新商店页面的元数据（图标、封面、简介、年龄分级、社交链接）。
- 体验新增了音频或第三方资产，需要排查权限与加载问题。
- 需要执行体验的版本发布（Publish）、服务器重启（Restart Servers）或版本回滚（Rollback）。

## 操作步骤

### 步骤 1：基础元数据与本地化配置 (Basic Metadata & Localization)

- **输入**:
  - 体验名称 `Title`（最多 50 字符）。
  - 体验简介 `Description`（最多 1000 字符）。
  - 支持语言列表（如 English, Simplified Chinese, Traditional Chinese）。
- **动作**:
  1. 打开 Creator Hub，进入 `Dashboard` -> 选择目标 Experience -> `Configure` -> `Basic Settings`。
  2. 填写 `Title` 与 `Description`。
  3. 进入 `Localization` -> `Settings`，添加支持的目标语言，并开启 `Auto-Translation`（自动翻译）。
- **输出检查点**:
  - `Title` 与 `Description` 提交后未被系统敏感词过滤（未变成 `###`）。
  - 简介内不得直接包含任何外部 URL 网址（如 Discord、QQ 群号等），否则会导致审核拒绝或下架风险。

### 步骤 2：视觉资产上传与 CTR 优化 (Visual Assets & Thumbnails)

- **输入**:
  - 应用图标 `Experience Icon`：正方形图片，推荐尺寸 `512x512 px`（格式 PNG/JPG）。
  - 宣传封面 `Thumbnails`：16:9 图片，推荐尺寸 `1920x1080 px`，最多上传 10 张或 1 个宣传视频。
- **动作**:
  1. 在 Creator Hub 页面进入 `Places` -> 选择主 Place -> `Icon` 与 `Thumbnails`。
  2. 上传制作好的图标与封面图。
- **输出检查点**:
  - 图标拉伸正常，无严重失真。
  - 封面图中需包含 Roblox 经典方块角色（Blocky / Rthro Characters）与核心玩法交互场景，经数据验证此类型封面点击转化率（CTR）显著高于纯静态场景或非 Roblox 风格模型。

### 步骤 3：年龄推荐与 IARC 问卷填写 (Age Recommendation)

- **输入**: 体验中的内容特征（暴力强度、血腥表达、付费随机物品、赌博元素、粗俗语言等）。
- **动作**:
  1. 进入 Creator Hub -> `Audience` -> `Questionnaire`。
  2. 按实际情况回答所有合规问题（必须如实填写，系统将根据回答自动生成年龄标签：`All Ages` / `9+` / `13+` / `17+`）。
  3. 提交问卷并保存生成的 `Age Recommendation`。
- **输出检查点**:
  - 未完成问卷的体验将在部分国家/地区（如符合 IARC 规范的区域）被限制搜索与访问。
  - 若包含付费抽卡/随机物品，必须勾选相应选项。需查官方文档：`PolicyService.ArePaidRandomItemsRestricted` 以配合代码层合规。

### 步骤 4：服务器配置与设备支持 (Server Settings & Devices)

- **输入**:
  - 单服务器玩家上限 `Max Players`（如 10、20、50）。
  - 服务器填充策略 `Server Fill`（Roblox Optimizes / Fill Completely）。
  - 目标设备支持开关 `Supported Devices`（Computer, Phone, Tablet, Console, VR）。
- **动作**:
  1. 进入 `Places` -> 选择主 Place -> `Access Settings` 与 `Basic Settings`。
  2. 设置 `Max Players`。根据服务端性能测试（Memory/CPU 开销）设定合理的容量上限。
  3. 勾选支持的硬件设备类型。
- **输出检查点**:
  - 若开启 `Console`（主机平台如 Xbox/PlayStation）支持，必须确保体验内所有核心 UI 与操作已通过 `ContextActionService` 或 `GuiService.SelectedObject` 完成手柄适配，否则会导致 Console 平台审查被强制下架。

### 步骤 5：社交链接配置 (Social Links)

- **输入**: Discord 邀请链接、Twitter/X 账号、YouTube 频道或 Roblox Group 链接。
- **动作**:
  1. 进入 Creator Hub -> `Engagement` -> `Social Links`。
  2. 点击 `Add Link`，选择对应的平台类型（如 `Discord`）。
  3. 输入标题（Title）与完整的 URL 链接，指定目标受众年龄（通常为 13+）。
- **输出检查点**:
  - Discord 社区链接必须且只能填入此处的 `Social Links` 专用槽位，严格禁止将其直接写入体验简介（Description）或游戏内告示牌，违者会被平台文本过滤或收到安全警告。

### 步骤 6：音频资产授权校验 (Audio Asset Authorization)

- **输入**: 体验中引用的所有声音资产 ID (`rbxassetid://<ID>`)，尤其是通过 Open Cloud API 上传或跨账号引用的音频。
- **动作**:
  1. 登录 Creator Hub -> 进入 `Development Items` -> `Audio`，找到上传的音频资产。
  2. 进入音频配置页，检查 `Permissions`（权限）设置。
  3. 将当前体验的 `Universe ID` 写入授权列表（Grant Universe Use / Universe Access）。
- **输出检查点**:
  - 通过 Open Cloud API 批量上传的音频资产，默认仅所有者可听，必须授予 `Universe Use` 权限，否则体验在客户端运行时音频将无法加载并提示权限错误。

### 步骤 7：活动预告创建 (Events)

- **输入**: 活动标题、活动开始与结束时间（UTC 时间）、活动封面与说明。
- **动作**:
  1. 进入 Creator Hub -> `Engagement` -> `Events` -> `Create Event`。
  2. 配置活动细节并关联到当前 Experience。
- **输出检查点**:
  - 活动发布后，体验详情页会显示活动倒计时卡片，玩家可点击“提醒我（Notify Me）”。

### 步骤 8：打包保存、发布上线与服务器重启 (Publish & Server Lifecycle)

- **输入**: Roblox Studio 中的工程项目文件。
- **动作**:
  1. **保存（Save）**: 在 Studio 中点击 `File` -> `Save to Roblox`（仅保存代码与资源到云端历史记录，不影响线上运行版本）。
  2. **发布（Publish）**: 确认无误后，点击 `File` -> `Publish to Roblox`（将当前版本打包设为正式线上版本）。
  3. **重启服务器（Restart Servers）**: 如果需要让已有活跃服务器立即应用最新发布的代码，进入 Creator Hub -> `Places` -> 主 Place 右侧菜单 -> 点击 `Restart All Servers`。
  4. **公开体验**: 在 Creator Hub -> `Configure` -> `Privacy` 中将访问权限由 `Private` 改为 `Public`。
- **输出检查点**:
  - 新加入的玩家和新开的服务器能够运行最新的 Publish 版本代码。

---

## Roblox 平台坑

1. **Discord 链接误填简介触发封禁**:
   - 坑点：直接在体验简介（Description）或标题中写入 Discord 群链接（例如 `discord.gg/xyz`）。
   - 结果：会被 Roblox 自动文本过滤器处理为 `###`，重复多次尝试可能导致体验被屏蔽或账号收到警告处分。
   - 正确做法：必须通过 Creator Hub 的 `Social Links` 模块添加，并限制仅向 13 岁以上玩家展示。

2. **Open Cloud 上传音频无声（Access Denied）**:
   - 坑点：使用 Open Cloud API 上传 Audio 后直接在代码中使用该 ID，未在 Creator Hub 手动或通过 API 授予 Universe 权限。
   - 结果：开发者自己在 Studio 内听得到，但发布后在实机运行无声音，Developer Console 抛出 `Sound "rbxassetid://..." failed to load: Access denied`。
   - 正确做法：上线前在 Creator Hub 的资产权限中对目标 Universe 进行显式授权 (`Universe Use`)。

3. **混淆 Save to Roblox 与 Publish to Roblox**:
   - 坑点：开发者在 Studio 里点击了 `Save to Roblox` 并重启了服务器，认为已经更新了线上游戏。
   - 结果：线上依然运行旧版本代码。
   - 正确做法：明确区分“保存草稿”（Save）与“打包发布”（Publish），更新代码上线必须点击 `Publish to Roblox`。

4. **封面视觉缺乏 Roblox 标志性元素导致 CTR 偏低**:
   - 坑点：使用过分抽象的 UI 渲染图或纯文字宣传图作为主封面（Thumbnail）。
   - 结果：在 Roblox 首页/搜索页的点击率（CTR）极其低迷。
   - 正确做法：在主封面中展示具有辨识度的方块角色（Blocky Character）做出动态动作，搭配醒目的色彩对比。

5. **未适配 Console 便盲目勾选 Console 开关**:
   - 坑点：在设备支持列表中开启了 `Console`，但界面不支持 UI 导航（`GuiService.SelectedObject`）或未绑定手柄按键。
   - 结果：被玩家大量打低分（Dislike），严重时可能因为“不可游玩”被平台暂停 Console 访问权。

6. **版本回滚（Rollback）导致 DataStore 结构冲突**:
   - 坑点：线上出现严重 Bug 时，直接在 Creator Hub 的 `Version History` 恢复了以前的 Place 旧版本，但没有考虑数据结构变化。
   - 结果：旧版代码读取了新版代码写入的 DataStore 格式，导致解析失败或直接覆盖损毁玩家存档。
   - 正确做法：回滚代码时必须配合 DataStore 版本兼容逻辑（如版本号字段校验与降级处理）。需查官方文档：`DataStoreService`。

---

## 验证方法

### 测试环境与设备
- **测试设备**: PC 端 Roblox Client、移动端（iOS / Android）Roblox App。
- **测试账号**: 1 个具有 Developer 权限的开发账号，1 个无任何权限的普通测试账号（未满 13 岁及已满 13 岁账号各一个最佳）。

### 验证步骤与通过标准

#### 场景 1：元数据与社交链接挂载验证
1. 使用普通测试账号访问体验详情页（Web端及移动端 App）。
2. 检查 `Title`、`Description` 是否完整显示且无 `###` 屏蔽符号。
3. 检查 `Social Links` 槽位是否出现 Discord/Twitter 图标，且点击能正常跳转。
4. **通过标准**: 元数据完整，社交链接位于专属图标处，简介无敏感词屏蔽。

#### 场景 2：音频与资产权限实机测试
1. 启动体验（使用客户端进入真实服务器）。
2. 按 `F12` 打开 Developer Console（开发者控制台），切换到 `Log` -> `Client` 与 `Server` 标签页。
3. 在体验中触发各类背景音乐和特效音效。
4. **通过标准**: 控制台中未出现任何与 Audio/Asset 相关的 `Access Denied` 或 `Failed to Load` 报错，音效正常播放。

#### 场景 3：发布与服务器更新生效验证
1. 在 Studio 中修改某处代码（例如打印当前版本号 `print("v1.0.1")`）。
2. 执行 `Publish to Roblox`。
3. 在 Creator Hub 选择 `Restart All Servers`。
4. 重新通过客户端加入体验。
5. **通过标准**: 客户端控制台输出了新的版本日志（`v1.0.1`），旧服务器被自动清理并创建了新服务器。

### 失败排查

- **报错 `Sound failed to load: Access denied`**:
  - 排查步骤：复制音频 ID -> 打开 Creator Hub -> `Development Items` -> `Audio` -> 检查权限列表 -> 手动添加当前体验的 Universe ID 授权。

- **Discord 链接显示为 `###`**:
  - 排查步骤：查看是否将 Discord 网址写在了 Description 或 Name 中。从文本框中删除该网址，转至 `Engagement` -> `Social Links` 页面重新配置。

- **玩家进入体验后依然是旧版本**:
  - 排查步骤：
    1. 检查 Studio 中是否只执行了 `Save to Roblox` 而漏掉了 `Publish to Roblox`。
    2. 检查是否在 Creator Hub 点击了 `Restart All Servers`。如果有玩家保留在 VIP 服务器，需要确保 VIP 服务器也被一同重启。
