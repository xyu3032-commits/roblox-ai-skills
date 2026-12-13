---
name: roblox-lighting-vfx
description: Build and diagnose Roblox lighting, atmospheric effects, shadows, post-processing, particles, trails, beams, terrain water, weather, and quality tiers. Use for realistic or stylized in-engine rendering and device-aware effects.
---

# Lighting and VFX

1. Read the intended camera, contrast and color priorities, time of day, minimum device, and any gameplay cues that must remain visible. Establish a baseline in Roblox's supported renderer.
2. Set `Lighting.LightingStyle` and assess `PrioritizeLightingQuality` against the actual near and distant play space. Tune global light, sky and environment contribution with neutral material samples before grading. Place visible sources and motivated local lights next.
3. Add atmosphere by distance, then VFX by purpose, then post-processing. Put personal effects on the player's current camera with cancellation and cleanup. Critical cues need a simpler visual, audio, or UI representation if their ideal effect is unavailable.
4. Diagnose poor realism by checking geometry, contact shadows, light direction, exposure, reflection response, surface scale, and particle layering in that order where applicable. Change one suspected cause and re-capture the same view.
5. Record effects enabled by each project graphics tier, the sources of shared gameplay state, capture configuration, and measured frame costs when runtime evidence is available.

Read [lighting, weather and effects](references/rendering-playbook.md) for supported controls, approximations, and practical review. Route surface maps to `roblox-materials`, overall visual intent to `roblox-art-direction`, and frame-time instrumentation to `roblox-performance`.
