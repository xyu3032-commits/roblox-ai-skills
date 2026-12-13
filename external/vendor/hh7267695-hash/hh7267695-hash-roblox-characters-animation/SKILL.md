---
name: roblox-characters-animation
description: Implement Roblox character lifecycle, movement states, rig animation, tools, poses, layering, markers, and inverse kinematics. Use for player and NPC motion, playback quality, and third-person or vehicle gameplay cameras.
---

# Roblox characters and animation

Use for spawn, movement, rigs and runtime animation. Pair with the asset pipeline for external clips and skinned meshes, the camera skill for first-person framing, and `roblox-npc-ai` for NPC decisions.

1. Define rig family, coordinate axes, character lifetime, authoritative movement, and who can see each pose. Establish realistic movement and floor contact before layering decorative effects.
2. Create the replicated `Animator` on the server. Wait for it to be in Workspace before loading tracks. Drive playback at the context appropriate to the character. Reuse loaded tracks per ordinary Animator lifetime.
3. Map animation states and permitted transitions. Give locomotion a base layer and reserve higher priorities for intentionally overriding joints. Play or adjust tracks on state changes rather than reloading per frame.
4. Use server-owned timing and outcome rules. Use markers for presentation such as footstep, foley or effect points. Specify cancellation behavior at respawn, unequip, interrupted action, and missing asset.
5. Inspect representative motion and transitions at gameplay speed and in slow frames. Correct pose or pivot errors at their source, and record replication, playback, time, and visual evidence separately.

Open [rig, movement, and playback details](references/motion.md) for replication, root motion alternatives, facial capability, blending, event wiring, and motion review. Open [camera systems](references/camera-systems.md) for third-person, over-the-shoulder, top-down, side-scroller and vehicle cameras.

Primary references checked 2026-11-29. [Animator](https://create.roblox.com/docs/reference/engine/classes/Animator) · [AnimationTrack](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack) · [Users and players](https://create.roblox.com/docs/players)
