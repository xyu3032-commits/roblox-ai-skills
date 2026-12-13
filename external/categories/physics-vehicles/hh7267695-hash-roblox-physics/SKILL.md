---
name: roblox-physics
description: Design Roblox assemblies, mechanisms, vehicles, spatial queries, collision filters, and network ownership. Use for motion, contact, projectiles, hinges, platforms, and physics diagnosis.
---

# Roblox physics and mechanisms

Use for what moves, where it collides, and who simulates it. Use `roblox-combat` for gameplay hit rules and the racing design guidance for race structure. Use `roblox-networking` for session messages.

1. Choose kinematic motion, constrained physical motion, or a hybrid based on the player's expected interactions. Establish clear hinges, attachment axes, pivots, center of mass, collision proxies, and mass properties.
2. Set a collision matrix independently from the art hierarchy. Select contact, occupancy, ray, or shape sweep by the question it answers. Explicitly define filters and server/client validity.
3. Assign simulation ownership deliberately and preserve authority over critical outcomes. For opting into Roblox's server-authority simulation model, confirm current project settings and API constraints before adopting prediction.
4. Tune one mechanism variable at a time and reproduce under expected frame timing, load, occupancy, and network ownership. Drive each physical mechanism from one control path.
5. Define failure handling for jams, missed hits or contact, invalid occupancy, and disconnected controlling players.

Open [collisions, mechanisms, and vehicles](references/mechanisms.md) for query trade-offs, current collision APIs, drivetrain tuning, platform motion and future evidence.

Primary references checked 2026-11-29. [Physics](https://create.roblox.com/docs/physics) · [WorldRoot](https://create.roblox.com/docs/reference/engine/classes/WorldRoot) · [Collisions](https://create.roblox.com/docs/workspace/collisions) · [Server authority](https://create.roblox.com/docs/projects/server-authority)
