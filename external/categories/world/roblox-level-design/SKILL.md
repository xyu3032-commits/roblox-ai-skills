---
name: roblox-level-design
description: Design spatial layouts, traversable greyboxes, puzzle routes, landmarks, and map encounters for Roblox. Use for room purpose, chase channels, spawn and exit fairness, navigation, procedural layouts, or play-to-art handoffs.
---

# Level design

Create route diagrams and beat sequences before planning final art. Define who moves through each space, why the underlying location exists, what the player learns or decides there, and how difficulty changes with camera, controls, or party size.

1. Map required, optional, return, chase, regroup, and recovery routes as a graph. Mark objective locks, one-ways, checkpoints, fail-forward paths, puzzle clues, and alternate sight lines.
2. Block intended movement metrics using the actual avatar, controller, and threat envelope. Size ramps, turns, interaction clearances, thresholds, and chokepoints in context rather than applying a universal grid.
3. Use views, light anchors, props, signage, elevation, and value contrast to offer a choice. Keep critical route cues legible at the lowest intended graphics settings and with muted audio.
4. Compare each space's natural purpose, traversal purpose, composition, and encounter purpose. Remove redundant beats. Establish a deliberate repeated system, such as room numbering, before using repetition to signal an anomaly.
5. Preserve traversal and collision requirements in the art handoff. Verify streamed and unstreamed cases, dynamic doors, team crowding, NPC reachability, and recovery after a missed cue in future runtime review.

Read [spatial workflow](references/spatial-workflow.md) for metrics, greybox diagnostics, and reusable handoffs. Read [horror locations and chases](references/horror-locations.md) when the space must create dread or support pursuit. Read [procedural generation](references/procedural-generation.md) when layouts, terrain or encounters are generated. Route entity navigation to [NPC AI](../roblox-npc-ai/SKILL.md) and camera effects to [first-person](../roblox-first-person/SKILL.md).
