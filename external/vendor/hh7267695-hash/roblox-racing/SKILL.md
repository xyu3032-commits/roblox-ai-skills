---
name: roblox-racing
description: Design Roblox racing rules, track flow, checkpoint validation, vehicle classes, timing, and competitive or cooperative race presentation. Use for playable lap structure and racing balance.
---

# Racing design

Select the racing fantasy first. A sim-inspired road race rewards line choice and traction management. Arcade racing can reward recoveries, overtakes and resource timing. The choice affects camera look-ahead, assist behavior, track width and leaderboard partitions.

1. Define the server's course contract. Version the checkpoint graph, valid starts and finish, fail and respawn penalties, permitted vehicle/assist rules and tie handling. A finish needs legal previous gates and progression. [Course and timing](references/course-and-timing.md)
2. Translate the course to a greybox lap with a marked braking landmark, readable apex and room to recover. Place art focal points outside sightlines needed for decisions. Pair with `roblox-level-design`.
3. Keep presentation responsive for the driver and use the server for official race progression. Coordinate ownership, collision and lag policies with `roblox-physics`, `roblox-networking` and `roblox-security`.
4. Compare results by input, route, vehicle, assist class and conditions before tuning. A competitive route needs multiple plausible lines or a clear skill challenge. A novice route needs readable corrections and a recoverable loss of control.

For recorded acceptance, require one clean lap, invalid-path and reset handling, a side-by-side result under lag, and a timing readout on every supported input.

Tested building blocks: [checkpoint and lap validation](../../../examples/genres/Checkpoints.luau) and [vehicle dynamics in SI units](../../../examples/genres/Vehicle.luau). See [genre blueprints](../../../orchestration/genre-blueprints.md).
