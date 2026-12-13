# Roblox panel interaction audit

## Inventory every layer that can cover or swallow input

- List every full screen frame, dim, gradient, transparent overlay, CanvasGroup, scroll layer and HUD layer in the delivered place before changing a panel.

- Give each layer one owner, one purpose and one visible state, and remove or disable any layer whose purpose nobody can name.

- Check the stacking order of panels, scroll content, buttons, exit controls and decorative layers in the package read back, not only in source.

- Treat a decorative or transparent layer above a button as a suspected touch blocker until a real tap proves otherwise.

- Sweep sibling panels and other places in the same game after one black, empty or unclickable panel appears, because the same layer pattern usually repeats.

## Prove interaction at phone size

- Render each changed panel at a small phone viewport in portrait and landscape when the game allows both, and look at the rendered pixels before reporting it fixed.

- Tap every primary button, tab and exit control through the true user path, including opening the panel from its HUD entry and leaving it again.

- Scroll every scrollable panel to the bottom and back to the top, and confirm the last row is reachable and no scroll layer covers the controls.

- Confirm hit areas stay usable at phone size and that text, titles and buttons stay inside all four safe edges.

- Toggle language, difficulty or other state that rebuilds the panel, then repeat the tap and scroll checks on the rebuilt panel.

- Keep scroll position and gesture state across routine state updates instead of rebuilding the whole page under the player finger.

## Separate offline proof from device proof

- Report package read back, offline render and real device results as three separate claims with the viewport used for each.

- Never claim every page was checked from geometry, counts or a desktop sized render alone.

- Name the exact panels, buttons and scroll paths still awaiting a device check when the true path could not be driven locally.

- When a user screenshot contradicts an earlier claim, reopen the whole panel family and state which earlier check missed the defect.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Search with `muse.skill_search` for the Roblox mobile UI and layout skills when sizing, safe areas or touch zones are the open question, and apply their numbers before this audit.

- Ask the user for one screenshot of the failing panel at their normal phone size when local rendering cannot reproduce the report, and audit against that exact state.
