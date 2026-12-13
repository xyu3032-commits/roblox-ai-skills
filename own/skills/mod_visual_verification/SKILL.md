# Visual verification for game mod art

## Inspect the rendered pixels, not the probe

- Open the rendered tile, atlas frame, or in-game screenshot with `muse.read` and look at it before you claim a model or sprite is fixed.

- Treat a passing code probe as a code check only, because a probe asserts values and never sees a missing rotor, a black disc, or a wrong silhouette.

- Check every unit you changed, not one sample, when your claim covers a whole family or faction.

## Check the defect classes that keep recurring

- Look for pure black discs, blobs, or dots where a muzzle, fan, lens, or intake should carry shading, edge, and highlight.

- Look for missing parts such as a rotor, wing, fuselage, tail, or cockpit, and for parts drawn as plain rectangles or squares.

- Look for duplicated numbers or labels, separated boxes that should join into one body, and silhouettes that do not match the real vehicle.

- Compare the tile against a reference photo or the real silhouette when the user asked for a realistic model.

## Claim only what the pixels show

- Report which tiles you inspected and what you saw on each, and keep the probe result beside it as the separate code check.

- Say plainly when a tile could not be rendered or inspected, and do not claim that tile fixed.

- Label any staged probe screenshot as staged, and never present it as live gameplay.

## Sweep the family when one defect appears

- Inspect the same part class across every unit of that faction or type before you deliver, because one drawing error usually repeats across neighbours.

- Fix the whole class in the same batch, then re-inspect the fixed tiles before you claim the batch done.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user for a reference photo when a real vehicle has no clear silhouette in your sources, and check the tile against it before delivery.

- Render the tile at the size the player sees in game, because a defect that hides at full size still shows at play size.
