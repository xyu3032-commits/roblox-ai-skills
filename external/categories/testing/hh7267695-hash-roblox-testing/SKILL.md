---
name: roblox-testing
description: Design tests and QA tooling for Roblox games. Use for unit tests of pure Luau logic, gated QA cheat remotes, reproducing state-dependent bugs, multi-client playtests, and deciding what evidence a change needs. Not for profiling or security review.
---

# Roblox testing and QA

Use this when a change needs proof, a bug needs a fast reproduction, or a system has no way to reach its states quickly. Use `roblox-production-review` for independent signoff, `roblox-performance` for measurement and `roblox-security` for abuse review.

1. Classify each rule as pure (numbers, tables and strings in and out) or engine-bound (Instances, services, remotes, physics). Move pure rules into modules with no Roblox calls and inject time and randomness. Keep the engine shell thin.
2. Test the pure core first with the standalone Luau CLI or the project's runner. Put money math, migrations, drop and pity tables, validators and curves first, because silent errors there cost the most. [Working examples](../../../examples/README.md)
3. For engine-bound behavior, give every system a way to reach its states in seconds: a QA command that calls the real system API, gated on the server by `RunService:IsStudio()` or an allowlist. Hiding the UI is not a gate.
4. Reproduce reported bugs through that tooling, add one bounded log at the suspect boundary, fix the root cause, then add the cheapest permanent guard: an assertion, a validator or a spec.
5. Playtest multiplayer features with two or more clients in both join orders, leave and rejoin mid-interaction, and a far walk-away and return when streaming is enabled.
6. Report evidence by level from [quality gates](../../../quality/gates.md). A spec that was written but not run is Authored. Name the runner, version and output for anything claimed as passing.

Open [test patterns](references/test-patterns.md) for the pure-core split, QA remotes, runner choices, test data rules and the multiplayer matrix. If the connected Studio lists its own unit-test skill, read it before writing tests that run inside Studio.
