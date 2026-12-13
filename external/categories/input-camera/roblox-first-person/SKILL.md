---
name: roblox-first-person
description: Implement or review a Roblox first-person camera, bodycam look, viewmodels, hand presentation, movement feedback, aiming and interaction cameras, or motion-comfort and camera lifecycle behavior.
---

# First-person experience

Start from Roblox's built-in first-person mode when it supports the experience. Choose a custom presentation only when required framing, viewmodels, or mode control justify ownership of the camera lifecycle. A bodycam look is a configurable style treatment.

- Keep input intent, physical movement, camera, first-person props, and HUD as distinct responsibilities. Author client camera and local viewmodel effects separately from server movement and gameplay validation.
- Define primary camera modes for live play, interaction, cinematic, scare, spectator, and respawn. One owner writes each final property per frame. Every mode states how it yields and restores control.
- Base viewmodel transforms on the final camera for the render frame. Align hands and tool to intended FOV and aspect ratios. Reconcile muzzle or interaction origin and obstruction with real world geometry and rules independently.
- Tune sprint, crouch, lean, FOV change, head bob, breathing, and shake as bounded layers. Offer reduced-motion options that preserve orientation and feedback. Exercise a neutral FOV and crosshair representation where suited to the game.
- Review future captures at different frame rates, FOV, input types, and aspect ratios. Include walls and doorframes, fast turning, respawn while a mode owns control, opening menus, and settings changes mid-effect.

Read [controller and viewmodel notes](references/controller-and-viewmodels.md) for supported APIs and cleanup. Use [cinematics](../roblox-cinematics/SKILL.md) for shot or sequence design, [character animation](../roblox-characters-animation/SKILL.md) for rig clips, and [combat](../roblox-combat/SKILL.md) for authoritative hit rules.
