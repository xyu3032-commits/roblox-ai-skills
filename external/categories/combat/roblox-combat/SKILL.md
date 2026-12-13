---
name: roblox-combat
description: Design and implement fictional Roblox combat, abilities, melee and ranged hit rules, cooldowns, viewmodel feedback, and multiplayer fairness for owned games.
---

# Roblox combat and abilities

Use for fictional in-game combat and attack interactions. Use `roblox-physics` for spatial tests, `roblox-security` for validation, `roblox-networking` for message contracts, and `roblox-characters-animation` for playback.

- Define intended range, commitment, readable cues, counterplay, and fairness before choosing query geometry. Give the server authority over action rules, effects, damage, and resources.
- Use explicit readiness, windup, active, recovery, and cancellation rules where appropriate. Decide the timing of effects during interruption, equip, reload, disconnect, or round reset.
- Choose ray, sweep, overlap, or simulated motion for the fictional mechanic and its readability. Confirm entity identity, eligibility and occlusion, and deduplicate by committed action.
- Predict reversible local presentation for responsiveness. Reconcile to the server result. Keep first-person geometry, recoil, camera and effects separate from authoritative queries.
- Balance the move in context using time to react, exposure, travel, reach, available responses, and recovery. Validate from attacker and defender perspectives at supported input and latency targets.

Open [attack rules and feedback](references/attack-rules.md) for state contracts, effect timing, hit models, lag trade-offs, viewmodels and future acceptance.

Primary references checked 2026-11-29. [Raycasting](https://create.roblox.com/docs/workspace/raycasting) · [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) · [Animation events](https://create.roblox.com/docs/animation/events)
