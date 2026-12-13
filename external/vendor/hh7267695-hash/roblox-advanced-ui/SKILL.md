---
name: roblox-advanced-ui
description: Produce game-specific, image-driven Roblox interfaces such as inventories, shops, ability bars, skill trees, quest logs, character select, loading and matchmaking screens, with design systems, nine-slice art, masking, motion, controller focus, reduced motion and state architecture. Use when UI must feel shipped for its genre, not generic.
---

# Advanced UI production

Builds on `roblox-ui`, which owns player flows, safe areas and basic input. Use this skill when the screen needs its own visual language, custom art, motion and a genre-specific layout. Use `roblox-art-direction` for the bible, `roblox-icon-design` for icons and `roblox-networking` and `roblox-security` for server authority.

1. **Name the screen's job and genre.** State the question it answers in one sentence and pick the genre pattern from the [genre matrix](../../../orchestration/genre-matrix.md). A tycoon shop, a horror inventory and a racing results screen should look and behave differently.
2. **Define a design system first.** Tokens for color roles, type scale, spacing, stroke use, corner use, elevation and motion, taken from the art bible. Build components from tokens, not per-screen values. A style with no reason for a gradient, glow or rounded corner does not get one.
3. **Choose the art route.** Native frames for fast, functional surfaces. Image-based panels, nine-sliced with explicit slice centers, for a distinctive look. Icons from one family. Generated or supplied art needs provenance. [UI art and systems](references/ui-art-and-systems.md)
4. **Design every state before building.** Default, hover or focus, pressed, disabled, unaffordable, loading, error, empty, success and server-refused. Each state needs a visible, distinct treatment and a way out.
5. **Build for all inputs.** Touch targets, mouse hover, controller focus order, a Back action and remembered focus. Reduced-motion, text-size and localization stay in the layout from the start. [Motion, input and state](references/ui-motion-and-input.md)
6. **Animate with a budget.** One tween per object per channel, short durations, scale on a dedicated `UIScale`, cancel on interruption, and a reduced-motion path.
7. **Verify in play.** Capture each state at two aspect ratios, run every path on each input, click what is not a button, open and close mid-animation, and read the console. Report the gates as pass, fail or not tested.

Do not ship: the same dark rounded boxes in every game, a gradient on everything, neon by default, emoji as icons, one panel template for every screen, empty menus, SaaS-dashboard layouts in a game, glow on every component or text too small to read. Judge by context. A feature the design needs is allowed.

Completion needs: tokens documented, every state captured, input paths tested, long-string and small-screen captures, motion cancellation checked, art provenance recorded and untested input types named.
