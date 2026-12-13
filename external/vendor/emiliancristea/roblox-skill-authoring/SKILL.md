---
name: roblox-skill-authoring
description: Create, adapt, audit, or update project-scoped Codex skills for Roblox workflows in this workspace. Use when the user asks for a Roblox skill, reusable Roblox workflow, Studio MCP adapter, skill suite, or changes to an existing skill under the Roblox workspace; keep every created skill scoped to the nearest .roblox-root tree.
---

# Roblox Skill Authoring

## Scope boundary

1. Walk upward from the current working directory until finding `.roblox-root`.
2. Treat that directory as `ROBLOX_ROOT`.
3. Create or update skills only under `ROBLOX_ROOT/.agents/skills/<skill-name>`.
4. Stop if no `.roblox-root` is found. Do not fall back to a global skill directory.
5. Never add the skill to `$CODEX_HOME/skills` or `$HOME/.agents/skills` unless the user explicitly changes the requested scope.

This location makes the skill discoverable from `ROBLOX_ROOT` and its descendants while keeping it unavailable to unrelated projects.

## Required workflow

1. Invoke the built-in `$skill-creator` skill and follow its complete creation or update workflow.
2. For an adaptation of a Roblox-authored Studio skill, invoke the Roblox Studio MCP `skill` tool first and retrieve the named `rbx-*` guide.
3. Define concrete trigger examples and exclusions. Infer them from an existing official guide when they are already clear.
4. Use the skill creator's `init_skill.py` for every new skill. Do not hand-scaffold a new skill.
5. Keep `SKILL.md` concise and imperative. Put detailed API material or examples in directly linked `references/` files.
6. Generate `agents/openai.yaml` with `display_name`, `short_description`, and a `default_prompt` that explicitly names `$<skill-name>`.
7. Declare the `Roblox_Studio` MCP dependency when the workflow uses Studio tools or Roblox-authored runtime guidance.
8. Run `quick_validate.py` on every skill and fix all failures.
9. Check for unresolved template placeholders, broken relative links, invalid names, duplicate skill names, and stale UI metadata.
10. Verify discovery from the Roblox root and at least one descendant. Confirm the skill is not discovered from an unrelated directory when a practical discovery command is available.

## Adapter design

Prefer a thin adapter over copying a large Roblox-authored guide:

- Retrieve the matching official guide at task time with the Studio MCP `skill` tool.
- Add Codex-specific sequencing, scope, safety, evidence, and reporting rules in `SKILL.md`.
- Bundle a compact fallback reference for temporary MCP outages.
- Use the exact MCP server name and exposed tool names; never invent an endpoint from prose in the official guide.
- Preserve the official guide's trigger boundaries. For example, unit testing must not silently expand into general playtesting.

Read [references/adapter-pattern.md](references/adapter-pattern.md) when adapting another Roblox Studio guide.

## Naming and quality

- Use lowercase hyphen-case names, normally prefixed with `roblox-`.
- Keep names under 64 characters and folder names identical to frontmatter names.
- Put all trigger language in the frontmatter description.
- Include only essential files: `SKILL.md`, recommended `agents/openai.yaml`, and genuinely useful resources.
- Do not add README, changelog, installation, or process-report files inside a skill.
- Do not claim a skill works until validation passes.
