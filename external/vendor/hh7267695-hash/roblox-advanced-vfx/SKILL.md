---
name: roblox-advanced-vfx
description: Design and build timed, performance-budgeted Roblox visual effects such as abilities, combat hits, slashes, explosions, lightning, auras, teleports, projectiles, destruction, elemental and environmental effects, using ParticleEmitter, Beam, Trail, mesh effects, flipbooks, camera impulses, pooling and reduced-intensity fallbacks. Use when an effect needs authored timing, not random particles.
---

# Advanced VFX

Use `roblox-lighting-vfx` for scene lighting, atmosphere and basic particles. Use this skill when an effect is an event with a designed timeline: an ability, a hit, a finisher or a cinematic moment. Use `roblox-combat` for hit rules, `roblox-characters-animation` and `roblox-advanced-animation` for motion and markers, `roblox-audio` for sound, and `roblox-performance` for measurement.

1. **Brief the event.** What happens, who sees it, from what distance, what the player must learn from it (danger, hit, cooldown) and which mechanic it belongs to. Fix the color, silhouette and energy direction from the art bible so the effect matches its ability icon and UI.
2. **Write the timeline.** Anticipation, build-up, release, impact, secondary motion, dissipation and cleanup, each with a duration and a purpose. An effect with no anticipation or no recovery reads as noise. [Timeline and layers](references/vfx-timeline.md)
3. **Plan layers by role.** Core flash, body, rim or edge, glow, debris, residue and light. Give each layer a texture, a size over life, a budget and a priority. Keep silhouettes asymmetric and tapered.
4. **Build for presentation only.** The server decides damage and state. Clients play effects from a small event with a name and a position. Gameplay never waits on an effect and never depends on one existing. [Engineering, budgets and safety](references/vfx-engineering.md)
5. **Budget before polishing.** Set particle, light and beam limits per effect and per scene, add distance culling and pooling, and define the mobile and reduced-intensity versions at the same time as the full one.
6. **Review in motion.** Capture key moments and a full-speed clip at the real viewing distance, in a crowded scene, on the lowest device tier and in reduced-intensity mode. Check that the gameplay cue survives all of them.
7. **Clean up.** Every emitter, beam, light, tween and connection has an owner and an end. Test rapid repeat, death mid-effect and leaving the area.

Never do: random particle spam, effects that outlast their gameplay window, bloom or glow as the only quality, flashes above the safe rate, an effect that hides the threat it announces, or damage tied to the visual.

Completion needs: a written timeline, layer list with budgets, server and client split, a pooled or cleaned-up lifecycle, a reduced-intensity version, captures at distance and in a crowd, and a statement of what was measured versus assumed.
