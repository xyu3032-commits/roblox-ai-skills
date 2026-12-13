# Probe through the true user path

## Name the path before you probe

- Write down the exact steps a user takes to reach the bug before you write any probe.

- Name the entry point, the screen or flow, and the action that triggers the behaviour.

- Treat a probe that starts after any of those steps as a shortcut probe, not as proof the bug is fixed.

## Drive the real flow

- Run the fix through the same entry point the user uses, such as the game start flow, the in-game build menu, or the window the user opens.

- Place buildings, spawn units, and open windows through the real interface instead of calling the underlying function directly.

- Generate the real object the code acts on, such as a real truck or a real placed building, instead of assuming one exists.

- Use the real map, the real screen size, and the real starting state when the bug depends on any of them.

## Treat a shortcut probe as a code check only

- Label a shortcut probe as a code check in your report and keep it separate from the true-path result.

- Never claim a bug is fixed on a shortcut probe alone when a true-path probe is possible.

- Say plainly when the true path could not be driven and what still needs a real-device check.

- Re-run the true-path probe after every fix in the same batch, because a later fix can reopen the same path.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user for the exact steps they took when a bug report does not name them, and probe those steps first.

- Record the true-path probe beside the fix so the next batch can reuse it instead of inventing a new shortcut.
