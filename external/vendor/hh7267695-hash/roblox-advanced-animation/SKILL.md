---
name: roblox-advanced-animation
description: Plan, author and integrate advanced Roblox animation for characters, creatures, combat, abilities, jumpscares and mechanical or environmental motion, covering rigs, Motor6D and bones, priorities, blending, markers, procedural motion, IK, cancellation, replication, Blender export and ownership constraints. Use for motion quality beyond basic playback.
---

# Advanced animation

Use `roblox-characters-animation` for character lifecycle and basic playback. Use this skill when motion must be designed, authored or integrated at production quality. Use `roblox-creature-design` for the creature concept, `roblox-combat` for rules, `roblox-advanced-vfx` for effects tied to markers, `roblox-blender-mcp` for Blender authoring and `roblox-horror-director` for scare scheduling.

1. **Fix the rig and the contract.** Rig family (R6, R15 or custom), joint names, axes, scale, pivot and what the rig can and cannot deform. Custom rigs need documented joints before any clip is authored. [Principles and rigs](references/animation-principles-and-rigs.md)
2. **Design poses before frames.** Key poses with a readable silhouette, anticipation, contact, follow-through and recovery. Plan timing and spacing for the move's weight, and hold a pose long enough to read. Test the key poses at game speed.
3. **Choose the production route.** Author in Blender, in the Studio animation editor, with a procedural or IK system, or import supplied clips. Procedural motion suits locomotion adaptation and secondary motion. Hand-authored clips suit hero actions. [Runtime integration](references/animation-runtime.md)
4. **Set priorities and layers deliberately.** Locomotion on a low priority, actions above it, and the rule that a high-priority track overrides joints it keys. Key only the joints a layer needs.
5. **Wire events with markers.** Hit frames, footsteps, effect cues and sounds come from named markers, not from timers guessing at the clip.
6. **Define cancellation.** Interrupt by dodge, stun, death, unequip and respawn. Specify blend-out time, what resets and which cues still fire.
7. **Respect ownership and publishing.** An animation asset must be owned by, or permitted for, the experience's owner before it plays. Never invent an animation ID. Without an upload route, hand over the clip file and the steps.
8. **Review in motion.** Normal speed and frame steps, from the real camera, on the real rig, with the combat or effect timing running.

Do not do: linear robotic timing, weightless landings, foot sliding, abrupt blends, full-body high-priority idles that cancel the walk, or animation that decides damage on the client.

Completion needs: rig contract, pose and timing plan, priority table, marker list, cancellation rules, ownership status, review clips at normal and frame-step speed, and the limits that remain.
