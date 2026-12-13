---
name: roblox-luau
description: Write, debug, or refactor Roblox Luau modules and scripts with strict types, clear interfaces, controlled asynchronous work, and explicit resource lifecycles. Use also for Parallel Luau, memory leaks, error recovery, vector and CFrame math, quaternions, spatial algorithms and procedural noise.
---

# Roblox Luau

Use this for language-level decisions, ModuleScript contracts, collections, and asynchronous lifecycle bugs. Open `roblox-architecture` for script placement, `roblox-security` for network input, or `roblox-performance` when measurements point to a hot path.

1. Find the real caller and execution context. Identify public inputs, outputs, errors, and lifetime before changing a module's internals.
2. Use `--!strict` for new owned modules. Let local inference carry obvious types. Export domain types at public boundaries, use tagged unions for mutually exclusive outcomes, and narrow unknown input before creating a typed value. Treat cast assertions as claims to justify.
3. Put pure calculations in small modules. Inject a clock or service where expiry and failure must be reproducible. Keep I/O and startup at explicit entry points. Make the dependency graph acyclic.
4. Choose an owner for each connection, task, instance, and registry entry. Check the owner after any yield, including cloud calls, asset loads, and `WaitForChild()`.
5. Trace failure propagation and cleanup. Preserve public behavior and initialization order through incidental refactors.

Open [types, collections, and scheduling](references/implementation.md) for runtime decoding, async failure handling, data structures, and a review checklist. Open [advanced Luau](references/advanced-luau.md) for state modeling with types, Parallel Luau, memory ownership, `buffer`, retry and API design. Tested pure modules, including a spring, are in [examples](../../../examples/README.md). Use `roblox-testing` for specs and QA tooling. Open [spatial math](references/spatial-math.md) for vectors, CFrames, quaternions, springs, spatial queries, partitioning and procedural noise.

Primary references checked 2026-11-29. [Luau type system](https://luau.org/types/) · [Luau syntax](https://luau.org/syntax/) · [Roblox task library](https://create.roblox.com/docs/reference/engine/libraries/task)
