# Code Skill Routing Index (code_router)

This batch contains 150 code skills (folder name = the `name` in `skill.yaml`, all in snake_case). Use the table below to select skills by intent; do not guess names from memory.

## Implementing New Features / Creating & Generating
- First define the spec: spec_driven_development (addy, spec before code), to_spec + to_tickets (matt, turn conversations into specs and tickets), grill_with_docs (matt, interrogate while producing ADRs/glossaries), feature_forge (Jeff, requirements → EARS specs + acceptance checklist)
- Implementation: implement / implement_spec (matt, implement according to spec/tickets), incremental_implementation (addy, incremental implementation), subagent_driven_development (obra, divide work among sub-agents), brainstorming (obra, explore intent and design before coding)
- Find experts by tech stack (Jeff’s full-stack matrix): python_pro, typescript_pro, javascript_pro, react_expert, nextjs_developer, vue_expert, django_expert, fastapi_expert, golang_pro, rust_engineer, java_architect, spring_boot_engineer, sql_pro, postgres_pro, etc. (name pattern: language/framework + _pro/_expert/_engineer/_architect; check the skill list to confirm)

## Performance Optimization / Optimization & Refactoring
- performance_optimization (addy): primary choice for routine performance work—frontend & backend, queries & databases, N+1, Core Web Vitals; measure first, then change
- code_optimizer (open-gsd/gsd-pi): deep, repo-wide optimization audit—parallel specialist agents hunt 10+ performance anti-pattern categories (DB/memory/complexity/concurrency/bundle size/dead code/IO/caching/build). Deliberately avoids reading code first to reduce anchoring bias. Use this for comprehensive health checks on large repos; use performance_optimization for targeted, single-point work
- code_simplification (addy): reduce complexity without changing behavior; improve_codebase_architecture (matt): scan the entire repo for improvement opportunities and generate an HTML report; legacy_modernizer (Jeff): modernize and migrate legacy systems; database_optimizer (Jeff): database-focused; deprecation_and_migration (addy): deprecations and migrations

## Code Review / Review & Quality Assurance
- code_review (matt): dual-axis review (coding standards axis + spec compliance axis in parallel)
- code_review_and_quality (addy): multi-axis quality review before merging
- requesting_code_review / receiving_code_review (obra): process discipline for initiating reviews / handling review feedback
- code_reviewer, security_reviewer, secure_code_guardian (Jeff): general review, security review, secure coding
- security_and_hardening (addy): security hardening
- Chinese-language review: zh_chinese_code_review (tiered annotations: must fix / should change / for reference only + phrasing templates)

## Debugging / Debugging
- systematic_debugging (obra): general systematic debugging, find root cause before fixing
- diagnosing_bugs (matt): diagnostic loops for hard bugs and performance regressions; debugging_and_error_recovery (addy): test failures/build breakages/incorrect behavior
- debugging_wizard (Jeff): error stack analysis, hypothesis-driven localization
- art_of_debugging (stas00): tough-issue specialization—crashes/hangs/segfaults/CUDA OOM/NaN/multi-node multi-GPU; Unix/Python/PyTorch recipes

## Testing / Testing & TDD
- test_driven_development (obra): strict TDD (no production code without a prior failing test)
- addy_test_driven_development (addy): red-green-refactor variant (disambiguation from obra’s tdd, prefixed with addy_)
- tdd (matt): test-first + integration-test oriented
- test_master (Jeff): testing expert; browser_testing_with_devtools (addy): in-browser manual testing; playwright_expert (Jeff)
- verification_before_completion (obra): verify before claiming completion

## Documentation & Architecture
- documentation_and_adrs (addy), api_and_interface_design (addy), codebase_design (matt, deep module-level design), domain_modeling (matt), architecture_designer / microservices_architect / cloud_architect / graphql_architect (Jeff), code_documenter (Jeff)
- Chinese-language docs: zh_chinese_documentation (Chinese typography and formatting guide)

## Full-Process Foundation (obra/superpowers, original English)
writing_plans, executing_plans, dispatching_parallel_agents, using_git_worktrees, finishing_a_development_branch, writing_skills, using_superpowers (meta entry point), diagnosing_superpowers (framework self-diagnostics)

## Chinese-Language Mapping (jnMetaCode/superpowers-zh, folders uniformly prefixed with zh_)
- The 21 zh_ prefixed skills are complete Chinese versions of obra/superpowers + 4 China-original skills: zh_chinese_code_review, zh_chinese_documentation, zh_chinese_commit_conventions, zh_chinese_git_workflow, plus two repository-specific entries: zh_mcp_builder, zh_workflow_runner
- For the same intent, use only one version: prefer zh_ versions for Chinese communication/Chinese team norms; use obra’s non-prefixed English originals as the reference in English. Do not apply both versions to the same workflow simultaneously

## Other Commonly Used Skills
- Planning & breakdown: planning_and_task_breakdown (addy), wayfinder (matt, mapping large work items), to_tickets (matt)
- Git/process: git_workflow_and_versioning (addy), pr (matt), triage (matt), setup_pre_commit (matt), git_guardrails_claude_code (matt)
- CI/release: ci_cd_and_automation, shipping_and_launch, observability_and_instrumentation (addy)
- Requirements clarification: interview_me, idea_refine (addy), prototype (matt, throwaway prototypes to validate designs)
