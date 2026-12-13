---
name: gh_batch_router
description: 2026-11-30 从 GitHub 装入的 skill 索引：prompt_master（给 AI 工具写词）+ alirezarezvani/claude-skills 的编程类 151 个（资深工程师矩阵、Playwright 测试、安全审查、云/DevOps、AI/Agent 工程、数据/ML）。找这批 skill 时先查这张表，不要凭记忆猜名字。anthropics 官方仓与 unslop 按用户令未装；四个索引仓只存档在 ~/workspace/gh_skills_src/。
---

# GitHub 批次 Skill 路由索引（gh_batch_router）

本批共 152 个（2026-11-30 装入；来源、取舍与冲突清单见 `~/workspace/gh_skills_src/INSTALL_REPORT.md`）：

- **prompt_master ×1**（nidhinjs/prompt-master）——用户点名的「生图写词」那个
- **alirezarezvani/claude-skills 编程类 ×151**——只取 engineering / engineering-team 两大类 + 2 个散装开发类（saas_scaffolder、spec_to_repo）；商务/财务/合规/营销/管理类 268 个未装，.gemini 平台镜像 67 个未装
- **未装**：anthropics/skills 官方仓、heydamir/unslop（用户令）；ComposioHQ / VoltAgent / travisvn / libukai 四个索引仓只克隆存档在 `~/workspace/gh_skills_src/`，不算装入

## 写词 / 提示词
- prompt_master：给任何 AI 工具（生图、视频、LLM、编程代理）写/改/优化提示词；仅在明确要求写词时触发
- senior_prompt_engineer：提示词质量改进与评测（评测集、RAG 打分）；prompt_governance：生产提示词的版本管理/注册表/A-B/回归检查
- llm_cost_optimizer：LLM 功能成本优化（选模型、提示缓存、token 账）

## 资深工程师矩阵（senior_*，按栈选人）
- senior_frontend（React/Next/TS/Tailwind）、senior_backend（REST/GraphQL、鉴权、微服务、PG）、senior_fullstack（选栈+全栈审计）
- senior_devops（CI/CD、IaC、容器）、senior_qa（React/Next 测试：Jest/RTL/MSW）、senior_security（STRIDE 威胁建模）、senior_secops（应用安全修复/CVE）
- senior_data_engineer（Airflow/Spark/dbt/Kafka）、senior_data_scientist（实验设计/A-B/因果推断）、senior_ml_engineer（ML 上线/MLOps/漂移监控）、senior_computer_vision（检测/分割/训练优化）
- senior_architect：架构决策与书面论证（单体 vs 微服务、选库）
- 专项：boost_asio_pro（C++ Boost.Asio 网络）、embedded_iot_mentor（ESP32/STM32/固件/PCB/MQTT）、snowflake_development（Snowflake SQL/Cortex）、sql_database_assistant（SQL 调优/EXPLAIN/索引）、stripe_integration_expert（Stripe 订阅/结账/webhook）

## 写新功能 / 架构设计
- spec_to_repo：一句话需求/规格 → 完整可跑的仓库（多栈）；saas_scaffolder：Next.js SaaS 脚手架（鉴权+数据库+Stripe+仪表盘）
- spec_driven_workflow：先规格后代码（验收标准驱动）；agent_designer / agent_workflow_designer：多代理系统与 LLM 管线设计
- api_design_reviewer：REST 端点变更评审；database_designer / database_schema_designer：库表设计/ERD/迁移规划
- migration_architect：零停机迁移规划；monorepo_navigator：Turborepo/Nx/pnpm 工作区；feature_flags_architect：特性开关全生命周期
- tech_stack_evaluator：框架/技术栈对比打分；epic_design：电影感落地页/滚动叙事设计；game_universe_studio：浏览器游戏原型（Canvas/WebGL/Three.js）

## 测试 / 质量
- Playwright 全家桶（playwright-pro）：pw（总入口）、pw_init（初始化）、generate（写测试）、fix（修 flaky）、migrate（Cypress/Selenium 迁移）、coverage（覆盖缺口）、pw_review（测试评审）、report（结果汇总）、browserstack（跨浏览器矩阵）、testrail（TestRail 同步）
- tdd_guide：多框架 TDD（Jest/Pytest/JUnit/Vitest/Mocha）；red_green_proof：把疑似 bug 变成实锤；api_test_suite_builder：API/集成/契约测试
- a11y_audit：无障碍审计（WCAG 2.2）；performance_profiler：慢接口/内存泄漏/包体积剖析
- agent_regression_evals：agent/提示词/模型变更前的回归评测；skill_tester：skill 发布前测试

## 审查 / 安全
- adversarial_reviewer：敌意人格合并前审查；named_persona_adversarial_review：具名人格架构/UX 审查；pr_review_expert：逐文件 PR 审查+合并裁决
- ai_security：AI/LLM 系统安全评估（注入/越狱/模型反演）；cloud_security：三大云安全错配检查；security_pen_testing：授权渗透（OWASP）；red_team：红队攻击路径；threat_detection：威胁狩猎/IOC 扫描
- incident_response：安全事件响应（SEV 分级/取证）；skill_security_auditor：装第三方 skill 前先审它；strict_api / zero_hallucination_coder：防编造 API 的严谨编码
- karpathy_coder：查过度工程的 diff；dependency_auditor：依赖 CVE/许可证审计；env_secrets_manager / secrets_vault_manager：.env 审计与密钥库（Vault/云 KMS）

## 云 / DevOps / 基础设施
- aws_solution_architect / azure_cloud_architect / gcp_cloud_architect：三大云架构设计与估价；cloud_finops：云账单成本分析
- ci_cd_pipeline_builder：按仓库栈生成 CI/CD；docker_development：Dockerfile/compose；helm_chart_builder：Helm 图表；kubernetes_operator：K8s 算子/CRD；terraform_patterns：Terraform 模块与 IaC 安全
- slo_architect：SLO/错误预算；observability_designer：指标/日志/链路/仪表盘；incident_commander：生产事故指挥与复盘；runbook_generator：运维手册；chaos_engineering：混沌实验
- git_worktree_manager：多分支/多代理并行 worktree；mobile_release：iOS/Android 上架发布；changelog_generator：从提交生成 CHANGELOG 并定版号

## AI / Agent 工程
- AgentHub 多代理竞赛系：agenthub、hub_init、hub_run、hub_status、spawn、board、eval、merge（多代理同题竞赛、择优合并）
- autoresearch 系：autoresearch_agent、ar_run、ar_loop、ar_resume、ar_status、setup（自动实验迭代：改→评→留/弃）
- self-improving-agent 系：self_improving_agent、remember、extract、memory_review、memory_status、promote（把经验沉淀成持久知识）
- agent_memory / memory_engineering：agent 记忆设计；agent_harness：目标驱动到验证收尾；agent_run_forensics：追溯 agent 历史运行；hivemind：把粗活外包给免费 worker
- mcp_server_builder：把 API 包成 MCP 服务器；mcp_oauth_triage：MCP 鉴权失效排查；workflow_builder：Claude Code Workflow 脚本
- coding_agent_rollout：给团队推广编程代理；skillopt_sleep：夜间自改进；write_a_skill / book_to_skill：造新 skill / 把书与文档变成 skill

## 数据 / ML
- data_quality_auditor：数据集质量画像；statistical_analyst：显著性检验/置信区间/样本量；deep_learning_book：Goodfellow《深度学习》导学；spinning_up_deep_rl：深度强化学习（PPO/VPG）
- senior_data_engineer / senior_data_scientist / senior_ml_engineer / senior_computer_vision（见资深矩阵）

## 流程 / 协作 / 杂项
- grill_me：把方案拷问到共识；handoff：会话交接文档；human_gate / ship_gate：人工签核 / 上线前门禁；self_eval：双轴诚实自评
- codebase_onboarding：陌生仓库导览；code_tour：CodeTour 步进讲解；readme_polish：README 打磨；commit_craft：干净提交切分（拦截误提交密钥）
- i18n_localization：多语言文案与翻译文件；email_template_builder：事务邮件模板（React Email）；browser_automation：浏览器自动化/抓取；universal_scraping_architect：爬虫架构；full_page_screenshot：整页长截图；demo_video：从截图做演示视频/GIF
- google_workspace_cli / ms365_tenant_manager：Google Workspace / 微软 365 命令行管理
- interview_system_designer：招聘面试体系设计；engineering_skills / engineering_advanced_skills：本批内部的二次路由（拿不准时先问它们）
- caveman：极简回复模式；behuman：像真人一样直接温暖地回复；claude_coach：教用户用好 Claude；tc_tracker / tech_debt_tracker：技术变更与技术债台账；focused_fix：整模块端到端修复；collab_proof / skill_retro：协作复盘 / skill 使用体检；security_guidance：安全钩子调校；llm_wiki：Obsidian 第二大脑维护
