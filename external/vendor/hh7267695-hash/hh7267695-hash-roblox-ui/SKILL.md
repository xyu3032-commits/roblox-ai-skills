---
name: roblox-ui
description: Design and implement original, responsive Roblox HUDs, menus, inventory, settings, world prompts, and other player flows. Use for ScreenGui safe areas, cross-platform input, typography, layouts, focus, accessibility, localization, feedback states, and UI motion.
---

# UI and player experience

1. Identify the task a player should complete, what they already know, and the device and input constraints. Organize the screen around the next action, information needed to decide, and evidence that the action completed.
2. Assign a compact type, spacing, color, icon and motion system connected to the game's art direction. Use repeatable components for repeated interactions, and design the screen's hierarchy to suit its specific gameplay context.
3. Lay out with `ScreenGui` safe areas, measured content and meaningful breakpoints. Use `GuiButton.Activated` for supported cross-input buttons. Establish controller entry, focus recovery, scroll behavior, and a reachable Back action.
4. Render authoritative gameplay state through a client UI lifecycle. Make every visible action real and model pending, empty, error, disabled and success states. Reconcile server rejection and dispose of stale state on exit or respawn.
5. Verify with keyboard/mouse, touch, controller, long translations, text-size preferences and reduced motion. Verify real changes in world or model state alongside appearance.

Read [player flows and Roblox UI implementation](references/interface-production.md). Use `roblox-art-direction` for visual identity, `roblox-cinematics` for presentation sequencing, and `roblox-networking` and `roblox-security` for authoritative requests.
