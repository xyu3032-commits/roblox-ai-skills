---
name: roblox-cinematics
description: Design cinematic presentation for Roblox intros, menus, loading, transitions, chapter beats, death, reveals, endings, and credits. Use for shot planning, skip semantics, local camera ownership, and reduced-motion staging.
---

# Cinematic presentation

Define what a sequence reveals, how long it holds control, and what the player can do next. Prefer the shortest presentation that earns its time. Real-time 3D stages, static cards, diegetic prompts, and player-controlled views solve different presentation problems.

- Give each shot a subject, emotional intent, information cue, and exit. Design screen direction and eye trace around the intended viewport and readable UI overlays.
- Treat sequence progress, camera control, input ownership, audio fades, gameplay outcomes, and UI as separate contracts. Establish a shared finish path for skip, interruption, timeout, death, and missing streamed geometry.
- Keep multiplayer story gates server-owned. Define join, skip, disconnect, and late arrival policy explicitly. Offer a short recap when skipping would otherwise hide required instructions.
- Use safe areas and localization-aware subtitle timings. Include reduced-motion versions that preserve the essential information and show how to skip from each supported input mode.
- Demonstrate loading progress only for real observable work. Plan a fallback view after a bounded wait and report when a future build lacks visual evidence for a shot or transition.

Read [sequence workflow](references/sequence-workflow.md) for scene coverage, rollback, evidence, and platform references. Use [first-person](../roblox-first-person/SKILL.md) for camera properties and [horror design](../roblox-horror-design/SKILL.md) for scare beats.
