# 代码 Skill 路由索引（code_router）

本批共 150 个代码 skill（文件夹名 = skill.yaml 的 name，均为下划线式）。按意图查下表调用，不要凭记忆猜名字。

## 写新功能 / 创建·生成
- 先定规格：spec_driven_development（addy，先规格后代码）、to_spec + to_tickets（matt，把对话变规格和票）、grill_with_docs（matt，边拷问边出 ADR/术语表）、feature_forge（Jeff，需求→EARS 规格+验收清单）
- 落地实现：implement / implement_spec（matt，按规格/票实现）、incremental_implementation（addy，增量实现）、subagent_driven_development（obra，子代理分工实现）、brainstorming（obra，动手前先探索意图与设计）
- 按技术栈找专家（Jeff 全栈矩阵）：python_pro、typescript_pro、javascript_pro、react_expert、nextjs_developer、vue_expert、django_expert、fastapi_expert、golang_pro、rust_engineer、java_architect、spring_boot_engineer、sql_pro、postgres_pro 等（名字格式：语言/框架 + _pro/_expert/_engineer/_architect，查 skill 列表确认）

## 优化性能 / 优化·重构
- performance_optimization（addy）：日常性能优化首选——前后端、查询与数据库、N+1、Core Web Vitals，先量后改
- code_optimizer（open-gsd/gsd-pi）：全仓深度优化审计——并行专科代理按模式猎 10+ 类性能反模式（DB/内存/复杂度/并发/包体积/死代码/IO/缓存/构建），刻意先不读代码避免锚定偏见。大仓全面体检用它，单点优化用 performance_optimization
- code_simplification（addy）：只降复杂度不改行为；improve_codebase_architecture（matt）：扫全仓找深化机会出 HTML 报告；legacy_modernizer（Jeff）：遗留系统现代化迁移；database_optimizer（Jeff）：数据库专项；deprecation_and_migration（addy）：弃用与迁移

## 代码审查 / 审查·质检
- code_review（matt）：双轴审查（编码规范轴 + 规格符合轴并行）
- code_review_and_quality（addy）：合并前多轴质量审查
- requesting_code_review / receiving_code_review（obra）：发起审查 / 处理审查意见的流程纪律
- code_reviewer、security_reviewer、secure_code_guardian（Jeff）：通用审查、安全审查、安全编码
- security_and_hardening（addy）：安全加固
- 中文审查：zh_chinese_code_review（分级标注 必须修复/建议修改/仅供参考 + 话术模板）

## 调试 / 调试
- systematic_debugging（obra）：通用系统化调试，先根因后修复
- diagnosing_bugs（matt）：硬 bug 与性能回归诊断环；debugging_and_error_recovery（addy）：测试挂/构建坏/行为不符
- debugging_wizard（Jeff）：报错堆栈解析、假设驱动定位
- art_of_debugging（stas00）：疑难杂症专项——崩溃/挂死/段错误/CUDA OOM/NaN/多机多卡，Unix/Python/PyTorch 配方

## 测试 / 测试·TDD
- test_driven_development（obra）：TDD 铁律版（无先失败的测试不写生产代码）
- addy_test_driven_development（addy）：红-绿-重构版（与 obra 版同名消歧，加 addy_ 前缀）
- tdd（matt）：测试先行 + 集成测试版
- test_master（Jeff）：测试专家；browser_testing_with_devtools（addy）：浏览器实测；playwright_expert（Jeff）
- verification_before_completion（obra）：声称完成前先验证

## 文档·架构
- documentation_and_adrs（addy）、api_and_interface_design（addy）、codebase_design（matt，深模块设计）、domain_modeling（matt）、architecture_designer / microservices_architect / cloud_architect / graphql_architect（Jeff）、code_documenter（Jeff）
- 中文文档：zh_chinese_documentation（中文排版指北）

## 全流程底座（obra/superpowers，英文原版）
writing_plans、executing_plans、dispatching_parallel_agents、using_git_worktrees、finishing_a_development_branch、writing_skills、using_superpowers（入口 meta）、diagnosing_superpowers（框架自诊断）

## 中文版关系（jnMetaCode/superpowers-zh，文件夹统一 zh_ 前缀）
- zh_ 前缀的 21 个是 obra/superpowers 的完整中文版 + 4 个中国原创：zh_chinese_code_review、zh_chinese_documentation、zh_chinese_commit_conventions、zh_chinese_git_workflow，另含 zh_mcp_builder、zh_workflow_runner 两个该仓特有项
- 同一意图只需用一版：中文沟通/中文团队规范优先 zh_ 版，英文原版以 obra 无前缀版为准；不要两版同时套同一流程

## 其他常用
- 计划拆分：planning_and_task_breakdown（addy）、wayfinder（matt，大块工作地图）、to_tickets（matt）
- Git/流程：git_workflow_and_versioning（addy）、pr（matt）、triage（matt）、setup_pre_commit（matt）、git_guardrails_claude_code（matt）
- CI/发布：ci_cd_and_automation、shipping_and_launch、observability_and_instrumentation（addy）
- 需求澄清：interview_me、idea_refine（addy）、prototype（matt，抛弃式原型验证设计）
