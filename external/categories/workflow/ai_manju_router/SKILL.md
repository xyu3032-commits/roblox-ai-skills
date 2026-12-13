# AI漫剧 Skill 路由索引

本地已装 32 个 AI 漫剧/短剧 skill（在 ~/workspace/custom-skills/，每个 skill.yaml 的 description 都带【漫剧·阶段】标签）。用户提出漫剧、短剧、小说改编、分镜、视频提示词类任务时，先按下面的意图表选定 skill，再读它的 SKILL.md 执行，不要凭记忆猜流程。

## 按意图直达

- 用户问“做漫剧/短剧装哪个 skill、用什么工具”时，用 `short_drama_skill_finder`（入口·选型，含 90+ 外部项目清单，本地没有的也能推荐）。

- 用户要“从零开一个漫剧/短剧项目、继续之前的项目、看进度”时，用总控：`short_drama`（zenstory 线，文件系统项目制）或 `short_drama_director`（漫剧老李线，动手前有六道选择题要问用户：赛道、素材来源、模型版本、画幅、交付形态、段缝衔接）。

- 用户给“一本小说/网文，先看看能不能改”时，用 `short_drama_novel_analyze`（前期·分析开发：章节索引、改编价值判定、分集候选）。

- 用户要“定方向、故事引擎、分集地图、创作简报”时，用 `short_drama_develop`（前期·分析开发）。

- 用户要“对标某部爆款、找参考情报”时，用 `sd_recon_engine`（前期·分析开发：产出《对标情报卡》）。

- 用户问“这场戏用什么镜头、怎么拍”但还没到分镜稿时，用 `sd_decision_engine`（前期·分析开发：导演决策选型）。

- 用户要“小说改成大纲、人物表、爽点表、分集梗概”时，用 `novel_outline`（大纲·人物，shuohao 线）。

- 用户要“拆角色、人物画像、角色设定图版面、音色”时，用 `novel_characters`（大纲·人物）。

- 用户要“写剧本、写一集、台词”时，按所在流水线选：shuohao 线用 `novel_script`（结构化场次+节拍流，带时长机检），zenstory 线用 `short_drama_write`（单集 Markdown 剧本），老李线用 `sd_script_engine`（六阶段编剧链+圆桌审稿）。

- 用户要“审稿、挑毛病、质检、查连续性”时，用 `short_drama_review`（审稿·质检，审全项目各环节）或 `sd_qc_engine`（成片质检、跨镜跨集一致性台账、声音设计）。

- 用户要“拆视觉资产、人物造型/场景/道具设定”时，用 `short_drama_assets`（资产·美术）或老李线的 `sd_asset_engine`（资产锁定、三清单、素材接线单）。

- 用户要“出场景和道具的美术设定集”时，用 `novel_art`（资产·美术，shuohao 线）。

- 用户要“真出角色参考图、三视图、锚点图”时，用 `character_refs`（资产·美术，唯一真出图的 skill，先出正面全身锚点再派生）。

- 用户要“图片提示词”时，用 `short_drama_image_prompts`（提示词）；要“视频提示词、配乐提示词”时，用 `short_drama_video_prompts`（提示词）。

- 用户要“分镜、分镜图、关键帧”时，按所在流水线选：shuohao 线用 `novel_storyboard`（段→分镜→分镜图三层），zenstory 线用 `short_drama_storyboard`（冻结关键帧），老李线文戏用 `sd_storyboard_engine`（分镜·调度）。

- 用户要“排站位、开场走位、调度”时，用 `novel_staging`（分镜·调度）。

- 用户要“打戏、武打、战斗分镜”时，一般打斗用 `sd_combat_engine`，玄幻仙侠斗法用 `sd_xuanhuan_engine`，真人写实格斗/追逐用 `sd_real_engine`（打戏·专项）。

- 用户要“把分镜变成能直接投喂 Seedance 的稿子”时，用 `sd_feed_engine`（出片·交付，交付前最后一关）。

- 用户要“真出图出视频、配音、生产”时，用 `short_drama_produce`（出片·交付，必须先经用户确认，调用 OpenAI/火山方舟/MiniMax 官方接口，需要用户自己的 API key）。

- 用户要“剪辑成片、镜序、字幕、交付规格”时，用 `short_drama_edit`（出片·交付）。

- 用户做“海外剧、出海短剧、非中文正文”时，用 `sd_overseas_engine`（赛道·专项，叠加在老李剧本线之上）；做“解说、历史人物志、科普叙事”时，用 `sd_jieshuo_engine`（赛道·专项）。

## 三条流水线（全流程任务按线走，不要混搭同名环节）

- shuohao 线（小说改编最顺）：`novel_outline` → `novel_characters` → `novel_art` → `novel_script` → `novel_staging` → `novel_storyboard`，需要真出角色图时插 `character_refs`。

- zenstory 线（项目制最全）：`short_drama` 总控 → `short_drama_novel_analyze` → `short_drama_develop` → `short_drama_write` → `short_drama_review` → `short_drama_assets` → `short_drama_image_prompts` → `short_drama_storyboard` → `short_drama_video_prompts` → `short_drama_produce` → `short_drama_edit`。

- 老李线（工业化投喂 Seedance）：`short_drama_director` 总控 → `sd_recon_engine` → `sd_script_engine` → `sd_decision_engine` → `sd_asset_engine` → `sd_storyboard_engine`（打戏换 `sd_combat_engine` 等专项） → `sd_feed_engine` → `sd_qc_engine`。

## 使用纪律

- 一次只加载当前阶段需要的 skill，不要把整套 32 个都读进来。

- 每个 skill 文件夹里的 SOURCE.md 记录上游仓库、版本和许可证；脚本是上游附带的，运行前先读一遍，涉及外部 API 的先向用户确认。

- 本索引与上游更新脱节时，以各 skill 的 SKILL.md 正文为准，并顺手修正本表。

## 上游·网文生成线（先有小说，再改漫剧）

- 本地另装有「网文工坊」整套 33 个 skill（分类标签【网文·阶段】，category 为 Writing），负责从零生成小说，先产出小说再交给上面的漫剧线改编，不要反过来用漫剧 skill 硬写小说正文。

- 用户说“我想写小说/不知道从哪开始”时，用网文线入口 `start` 导航（新建/继续/优化/投稿四个入口）。

- 用户要“自动生成世界观、先搭世界设定、力量体系、势力地理”时，用 `world`（世界观先行搭建：世界规则/力量体系/势力/地理/政治/经济/历史 + 世界状态追踪 + 写章前核对清单）；给主角设计外挂/系统时用 `goldfinger`。

- 网文线常用环节：选题 `idea`/`trends`/`title` → 世界观 `world` → 人设 `character`/`name` → 大纲 `outline` → 正文 `expand`（按细纲扩写）/`cowrite`（人机共写）/`spark`（灵感一键成稿） → 爽点 `shuangdian`、钩子 `hook`、台词 `dialogue`、情绪 `emotion` → 连载存档 `memory`、连贯检查 `continuity` → 审稿 `review`、去 AI 味 `deslop`/`human`、AI 味检测 `aidetect` → 投稿 `submission`。

- 小说写好后要改漫剧时，回到漫剧线：`short_drama_novel_analyze` 或 `novel_outline` 接手。
