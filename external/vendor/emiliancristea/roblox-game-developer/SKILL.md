---
name: roblox-game-developer
description: Implement or refactor substantial Roblox game features and systems, including Luau architecture, gameplay loops, client-server networking, persistent data, economy, UI integration, audio, assets, and end-to-end verification. Use for production implementation work; prefer the specialized project skills for game/system design, prototypes, gameplay playtests, numerical balance, release-readiness audits, asset workflows, docs lookup, device UI QA, profiling, scene analysis, unit tests, or skill authoring.
---

# Roblox Game Developer

## Required first read

Read [references/upstream-audit.md](references/upstream-audit.md) before using any bundled script, resource, template, asset ID, platform claim, performance target, monetization example, or code snippet. The bundled library is a large upstream idea bank, not verified production code.

## Route specialized work

Use the narrowest project skill alongside this one:

| Need | Skill |
| --- | --- |
| Define a concept, core loop, system map, mechanic contract, GDD, or design review | `$roblox-game-design` |
| Test a risky idea with an isolated proof of concept or graybox | `$roblox-prototyping` |
| Plan, run, reproduce, or analyze manual gameplay QA and playtests | `$roblox-playtesting` |
| Model combat, economy, progression, loot, rewards, or monetization balance | `$roblox-game-balance` |
| Audit launch, publishing, milestone, or release-candidate readiness | `$roblox-release-readiness` |
| Source, generate, validate, import, catalog, or audit audio, visual, model, character, or themed assets | `$roblox-asset-library` |
| Verify an API, policy, platform behavior, or current limit | `$roblox-docs` |
| Test responsive UI, devices, safe areas, or orientations | `$roblox-device-testing` |
| Analyze MicroProfiler captures and frame-time spikes | `$roblox-performance-profiling` |
| Analyze rendering, memory, composition, or unparented instances | `$roblox-scene-analysis` |
| Add, run, or debug Luau unit tests | `$roblox-unit-testing` |
| Create or update another project-local Roblox skill | `$roblox-skill-authoring` |

Invoke every applicable skill before its corresponding actions.

## Select and understand the target

1. Read the applicable `AGENTS.md` and inspect the current project's structure, conventions, tests, and source-of-truth files.
2. Call `list_roblox_studios` before changing Studio. If multiple instances are connected, select the place clearly matching the user request; ask when ambiguous.
3. Use `get_studio_state`, `search_game_tree`, `script_search`, `script_grep`, `script_read`, and `inspect_instance` to understand the live place before editing.
4. Preserve existing architecture and naming unless the requested change requires a migration.
5. Confirm authoritative requirements for ambiguous game rules, economy behavior, persistence semantics, or client/server ownership.

If the game rule itself is ambiguous, stop implementation guessing and use `$roblox-game-design`. If the rule is known but its viability is uncertain, use `$roblox-prototyping` before production work.

## Implementation workflow

1. Define the player-visible outcome, invariants, trust boundary, persistence impact, and verification plan.
2. Choose explicit client, server, and shared-module responsibilities. Keep the server authoritative for rewards, inventory, combat results, purchases, and persistent state.
3. Verify unfamiliar or unstable Roblox APIs with `$roblox-docs` before writing code.
4. Read existing scripts before editing. Use `multi_edit` for atomic Studio script changes and preserve runnable state.
5. Implement the smallest coherent feature. Avoid dropping a generic manager into a place when a focused module fits the existing architecture.
6. Add deterministic unit coverage for contract-heavy ModuleScripts and use focused Play-mode checks for integration behavior.
7. Check the console, exercise failure paths, and verify the player-visible result. Use device, profiler, or scene-analysis skills when their evidence is relevant.
8. Stop Play and restore temporary Studio state after verification.
9. Report changed systems, tests and play checks, evidence, remaining risks, and any external configuration still required.

## Security and data gates

- Treat every client payload as untrusted. Validate type, shape, range, state, ownership, permission, and rate on the server. Rate limiting is not authorization.
- Do not write default data after a failed load; distinguish not-found from transient failure so existing data cannot be overwritten.
- Design persistence for concurrency, retries, idempotency, shutdown limits, schema migration, and session ownership. Prefer atomic updates where required.
- Process purchases and grants on the server with idempotent receipt handling. Never trust a client purchase-success signal.
- Do not log secrets, private player data, purchase payloads, or full untrusted tables.
- Verify current Roblox policy before implementing gambling-like mechanics, paid random items, trading, advertising, age-sensitive features, or monetization aimed at minors.

## Bundled upstream library

Use these only after the required audit read:

- `scripts/`: conceptual manager examples for data, remotes, game flow, UI, and audio. Rewrite and test relevant ideas; never insert a whole module verbatim.
- `resources/`: broad ideation and troubleshooting material. For `resources/asset_library.md`, use `$roblox-asset-library`; verify every API, asset ID, benchmark, and optimization claim before relying on it.
- `templates/`: drafting aids for game design, technical specifications, testing, marketing, and project documentation. Remove generic targets and placeholders; replace them with project evidence.

Do not call these resources production-ready. Their upstream MIT license is preserved in [LICENSE](LICENSE).

## Additional adapted workflow source

Selected studio-production patterns were adapted from the MIT-licensed `Claude-Code-Game-Studios` repository. Read [references/game-studio-adaptation.md](references/game-studio-adaptation.md) when auditing provenance or extending this suite. The original license is preserved in [licenses/Claude-Code-Game-Studios-LICENSE.txt](licenses/Claude-Code-Game-Studios-LICENSE.txt).

## Quality bar

- Prefer project-specific modules over one-size-fits-all frameworks.
- Keep hot paths allocation-aware, but profile before optimizing.
- Clean up events, tasks, instances, and temporary Studio state deterministically.
- Make UI responsive and validate it in runtime across relevant devices.
- Use verified, licensed assets only; inspect inserted models for scripts and unexpected descendants.
- Keep final claims evidence-backed. A green local check does not prove publishing, policy, or external dashboard configuration is complete.
