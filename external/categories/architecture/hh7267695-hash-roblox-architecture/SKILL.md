---
name: roblox-architecture
description: Structure Roblox projects and gameplay systems around client, server, and shared ownership. Use for DataModel placement, bootstrap, streaming, lifecycle, service boundaries, and project-scale choices.
---

# Roblox architecture

Use when creating a system, moving code across the DataModel, or diagnosing lifecycle and replication behavior. Open `roblox-luau` for module interfaces, `roblox-networking` for replicated protocols, and `roblox-data-stores` for persistent consistency.

- Find the source of truth for the project, whether files, a Studio place, or a documented hybrid. Map source paths to runtime instances and record which representation may overwrite changes.
- Give each changing fact one owner. A server system owns outcomes, a client controller owns local presentation, and shared modules own typed contracts or deterministic helpers. A replicated record is client-visible, including its source when that record is a module.
- Begin with the smallest useful boundary. Add a service or component when a real change axis, lifetime, or state owner needs one. Keep tooling, migration, and content dependencies out of startup side effects.
- Map lifetimes for process, session, player, character, streamed world object, and screen. Handle an already-present instance, replacement, stream-out, and explicit shutdown.
- Review how a new player sees active state, how an operation ends when its caller leaves, and what the project loses if a dependency is unavailable.

Open [DataModel placement and ownership](references/data-model.md) for a service decision table, startup order, streaming details, content-system boundaries, and diagnostics.

Primary references checked 2026-11-29. [Script locations](https://create.roblox.com/docs/scripting/locations) · [Instance streaming](https://create.roblox.com/docs/workspace/streaming) · [Users and players](https://create.roblox.com/docs/players)
