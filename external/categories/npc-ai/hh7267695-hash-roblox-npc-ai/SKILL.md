---
name: roblox-npc-ai
description: Build believable Roblox NPC decisions, perception, navigation, target selection, movement and recovery for enemies, creatures, companions, crowds, and interactive characters.
---

# Roblox NPC AI

Use for autonomous in-game actors. Open the genre or combat skill for encounter intent and `roblox-performance` when actor counts or path costs drive frame or server budgets.

- Describe the observable behavior and what the NPC is allowed to know. Separate perception, memory, decision, navigation, and presentation. Keep logic that affects outcomes on the server.
- Start with explicit states and transition reasons. Add hierarchy when many states share cancellation or reaction behavior. Use utility scores for competing goals when there is a measurable decision benefit.
- Choose destinations from current evidence and available routes. Fit navigation agent dimensions and movement capabilities to the collision geometry. Treat path requests as bounded asynchronous work.
- Use progress and cooldowns to govern recompute and recovery. Give failure a deterministic outcome such as search, move to a valid nearby goal, or return to route.
- Budget perceptions and planning per server. Record transition reasons, current target, last seen stimulus, path result, and timeout state in opt-in diagnostics.

Open [perception, navigation, and behavior](references/brains.md) for awareness models, path lifecycle, multi-actor scheduling, and future verification.

Primary references checked 2026-11-29. [Pathfinding](https://create.roblox.com/docs/characters/pathfinding) · [Path API](https://create.roblox.com/docs/reference/engine/classes/Path/ComputeAsync) · [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
