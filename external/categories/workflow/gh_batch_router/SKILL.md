---
name: gh_batch_router
description: Skill index loaded from GitHub on 2026-11-30: prompt_master (prompt crafting for AI tools) + 151 coding skills from alirezarezvani/claude-skills (senior engineer matrix, Playwright testing, security review, cloud/DevOps, AI/Agent engineering, data/ML). Check this table first when searching for skills in this batch; do not guess names from memory. The official anthropics repo and unslop were not installed per user instruction; four index repos are archived only in ~/workspace/gh_skills_src/.
---

# GitHub Batch Skill Routing Index (gh_batch_router)

Total of 152 skills in this batch (installed on 2026-11-30; see `~/workspace/gh_skills_src/INSTALL_REPORT.md` for sources, trade-offs, and conflict lists):

- **prompt_master ×1** (nidhinjs/prompt-master) — The "image generation prompt writing" skill requested by the user
- **alirezarezvani/claude-skills programming category ×151** — Includes only the two major categories `engineering` / `engineering-team` + 2 standalone development skills (`saas_scaffolder`, `spec_to_repo`); 268 business/finance/compliance/marketing/management skills and 67 `.gemini` platform mirror skills were not installed
- **Not installed**: Official `anthropics/skills` repository and `heydamir/unslop` (per user instruction); four index repositories (ComposioHQ / VoltAgent / travisvn / libukai) are cloned and archived only in `~/workspace/gh_skills_src/` and are not counted as installed

## Prompt Writing / Prompts
- prompt_master: Write/edit/optimize prompts for any AI tools (image gen, video, LLM, coding agents); trigger only when explicitly requested to write prompts
- senior_prompt_engineer: Prompt quality improvement and evaluation (eval sets, RAG scoring); prompt_governance: Production prompt versioning/registry/A-B testing/regression checks
- llm_cost_optimizer: LLM feature cost optimization (model selection, prompt caching, token accounting)

## Senior Engineer Matrix (senior_*, Select by Stack)
- senior_frontend (React/Next/TS/Tailwind), senior_backend (REST/GraphQL, auth, microservices, PG), senior_fullstack (stack selection + full-stack audit)
- senior_devops (CI/CD, IaC, containers), senior_qa (React/Next testing: Jest/RTL/MSW), senior_security (STRIDE threat modeling), senior_secops (app security fixes/CVE)
- senior_data_engineer (Airflow/Spark/dbt/Kafka), senior_data_scientist (experiment design/A-B/causal inference), senior_ml_engineer (ML deployment/MLOps/drift monitoring), senior_computer_vision (detection/segmentation/training optimization)
- senior_architect: Architecture decisions and written justification (monolith vs microservices, library selection)
- Specialized: boost_asio_pro (C++ Boost.Asio networking), embedded_iot_mentor (ESP32/STM32/firmware/PCB/MQTT), snowflake_development (Snowflake SQL/Cortex), sql_database_assistant (SQL tuning/EXPLAIN/indexing), stripe_integration_expert (Stripe subscriptions/checkout/webhooks)

## New Feature Development / Architecture Design
- spec_to_repo: One-sentence requirement/spec → complete runnable repository (multi-stack); saas_scaffolder: Next.js SaaS scaffolding (auth + database + Stripe + dashboard)
- spec_driven_workflow: Spec-first coding (acceptance criteria driven); agent_designer / agent_workflow_designer: Multi-agent systems and LLM pipeline design
- api_design_reviewer: REST endpoint change review; database_designer / database_schema_designer: Database schema design/ERD/migration planning
- migration_architect: Zero-downtime migration planning; monorepo_navigator: Turborepo/Nx/pnpm workspace; feature_flags_architect: Feature flag full lifecycle
- tech_stack_evaluator: Framework/tech stack comparison scoring; epic_design: Cinematic landing page/scrollytelling design; game_universe_studio: Browser game prototyping (Canvas/WebGL/Three.js)

## Testing / Quality
- Playwright Suite (playwright-pro): pw (main entry point), pw_init (initialization), generate (write tests), fix (fix flaky tests), migrate (Cypress/Selenium migration), coverage (coverage gaps), pw_review (test review), report (result summary), browserstack (cross-browser matrix), testrail (TestRail sync)
- tdd_guide: Multi-framework TDD (Jest/Pytest/JUnit/Vitest/Mocha); red_green_proof: Turn suspected bugs into solid proof; api_test_suite_builder: API/integration/contract testing
- a11y_audit: Accessibility audit (WCAG 2.2); performance_profiler: Slow endpoints/memory leaks/bundle size profiling
- agent_regression_evals: Regression evaluations before agent/prompt/model changes; skill_tester: Testing skills prior to publishing

## Review / Security
- adversarial_reviewer: Adversarial persona review prior to merge; named_persona_adversarial_review: Named persona architecture/UX review; pr_review_expert: File-by-file PR review + merge decision
- ai_security: AI/LLM system security assessment (injection/jailbreak/model inversion); cloud_security: Top 3 cloud providers misconfiguration checks; security_pen_testing: Authorized penetration testing (OWASP); red_team: Red team attack path; threat_detection: Threat hunting/IOC scanning
- incident_response: Security incident response (SEV triage/forensics); skill_security_auditor: Audit third-party skills before installing; strict_api / zero_hallucination_coder: Rigorous coding to prevent API hallucination
- karpathy_coder: Inspect diffs for over-engineering; dependency_auditor: Dependency CVE/license audit; env_secrets_manager / secrets_vault_manager: .env audit and secrets vault (Vault/Cloud KMS)

## Cloud / DevOps / Infrastructure
- aws_solution_architect / azure_cloud_architect / gcp_cloud_architect: Architecture design and cost estimation for the top 3 cloud providers; cloud_finops: Cloud bill cost analysis
- ci_cd_pipeline_builder: Generate CI/CD based on repository stack; docker_development: Dockerfile/compose; helm_chart_builder: Helm charts; kubernetes_operator: K8s operators/CRD; terraform_patterns: Terraform modules and IaC security
- slo_architect: SLO/error budgets; observability_designer: Metrics/logs/traces/dashboards; incident_commander: Production incident management and post-mortem; runbook_generator: Runbooks; chaos_engineering: Chaos experiments
- git_worktree_manager: Multi-branch/multi-agent parallel worktrees; mobile_release: iOS/Android app store release; changelog_generator: Generate CHANGELOG from commits and bump version numbers

## AI / Agent Engineering
- AgentHub multi-agent competition suite: agenthub, hub_init, hub_run, hub_status, spawn, board, eval, merge (multi-agent competition on the same task, best-of-breed merge)
- autoresearch suite: autoresearch_agent, ar_run, ar_loop, ar_resume, ar_status, setup (automated experiment iteration: modify -> evaluate -> keep/discard)
- self-improving-agent suite: self_improving_agent, remember, extract, memory_review, memory_status, promote (distill experience into persistent knowledge)
- agent_memory / memory_engineering: Agent memory design; agent_harness: Goal-driven execution through verification wrap-up; agent_run_forensics: Trace historical agent runs; hivemind: Offload tedious tasks to free workers
- mcp_server_builder: Package APIs into MCP servers; mcp_oauth_triage: MCP auth failure troubleshooting; workflow_builder: Claude Code Workflow scripts
- coding_agent_rollout: Roll out coding agents to teams; skillopt_sleep: Overnight self-improvement; write_a_skill / book_to_skill: Create new skills / convert books and docs into skills

## Data / ML
- data_quality_auditor: Dataset quality profiling; statistical_analyst: Significance testing/confidence intervals/sample size; deep_learning_book: Study guide for Goodfellow's *Deep Learning*; spinning_up_deep_rl: Deep reinforcement learning (PPO/VPG)
- senior_data_engineer / senior_data_scientist / senior_ml_engineer / senior_computer_vision (see Senior Matrix)

## Process / Collaboration / Miscellaneous
- grill_me: Grill the proposal until consensus is reached; handoff: Session handoff documentation; human_gate / ship_gate: Human sign-off / pre-release gate; self_eval: Dual-axis honest self-evaluation
- codebase_onboarding: Tour unfamiliar repositories; code_tour: Step-by-step CodeTour walkthrough; readme_polish: README polishing; commit_craft: Clean commit splitting (interceptor for accidentally committed secrets)
- i18n_localization: Multilingual copy and translation files; email_template_builder: Transactional email templates (React Email); browser_automation: Browser automation/scraping; universal_scraping_architect: Web scraper architecture; full_page_screenshot: Full-page long screenshot; demo_video: Generate demo video/GIF from screenshots
- google_workspace_cli / ms365_tenant_manager: Google Workspace / Microsoft 365 CLI management
- interview_system_designer: Recruitment interview system design; engineering_skills / engineering_advanced_skills: Secondary routing inside this batch (consult them first when unsure)
- caveman: Minimalist response mode; behuman: Respond directly and warmly like a real human; claude_coach: Guide users to use Claude effectively; tc_tracker / tech_debt_tracker: Technical changes and technical debt ledger; focused_fix: End-to-end full module fix; collab_proof / skill_retro: Collaboration retrospective / skill usage checkup; security_guidance: Security hook tuning; llm_wiki: Obsidian second brain maintenance
