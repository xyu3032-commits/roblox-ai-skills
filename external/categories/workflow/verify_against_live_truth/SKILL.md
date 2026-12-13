# Verify against live truth before claiming

## Check the live source before you assert

- Before drafting an improvement, feature or missing-work list of 10 or more items, read the live code, data tables, settings keys and registries, classify each candidate as exists, partially exists or new, drop existing items, and present partial items separately with the existing part stated first.

- Before asserting a key exists, a field is writable or a mechanism works a certain way, open the live registry, API list or source table, find the exact entry, and run a small live check that exercises that exact mechanism and reads the result back.

- For assets, check the identifier type and permission path before batch wiring, such as Decal versus underlying Image, mesh or audio ownership and Universe use permission, and whether models are baked into the package or a builder actually runs at runtime.

- When adding an item that is classified by lists, search for every list, allowlist, roster or source table that classifies the same items, update all of them in the same change with the same identifier spelling, and verify the classification from the live merged output in every user view.

- When a probe asserts a total, read the live source at probe time and use that count as the expected value, prefer a lower bound when exact total is not the behaviour under test, and never copy a total from memory or an earlier run.

- Record the file path, table or live source checked beside the claim, and drop or narrow the assertion at once when the live check contradicts it.

## Drive the true path and observe the real effect

- Write down the exact steps the user takes, including entry point, screen or flow and triggering action, before writing a probe, and treat a probe that starts after any of those steps as a shortcut code check only.

- Drive the real flow through the real interface with the real object, map, screen size and starting state, instead of calling the underlying function directly or assuming the object exists.

- For a scheduled or timed feature, define the observable effect first, wait for a real firing at its real time, check that the dispatch name matches the handler name, and never treat module load or command registration as proof it works.

- Confirm every command, panel call and helper a harness uses exists in the live system, run a harmless read first, and treat a run using a nonexistent command as a test that never ran.

- Read back stored state after every write and compare it with the intended value, keeping before, intended and read-back values in the report.

- Re-run the true-path probe after every fix in the same batch, because a later fix can reopen the same path.

## Look at the rendered result

- Open the rendered tile, atlas frame, screenshot or donor geometry with `muse.read` and look at the actual pixels or geometry before claiming visual work is fixed or recommending donor content, because counts, licences and passing probes do not show identity or appearance.

- Check every changed unit when the claim covers a family or faction, looking for black discs or blobs, missing rotors, wings or other parts, plain rectangles, duplicated labels, separated boxes and silhouettes that do not match the reference.

- Compare donor content against the target identity and layout before adopting it, such as whether a map actually reads as the required school rather than a house, and state any mismatch plainly instead of ranking it from part counts alone.

- Sweep the same part or defect class across neighbours when one defect appears, fix the whole class in the same batch, and re-inspect before delivery.

- Render at the size the player sees when possible, and label any staged probe screenshot as staged rather than live gameplay.

## Claim only what the check proved

- Report which live source, true path, real firing, read-back or rendered items you checked and what each showed, keeping shortcut probes and code checks separate from proof.

- Say plainly when the live source could not be read, the true path could not be driven, no real firing has been observed, or a tile could not be inspected, and name what still needs a real-device check.

- On a count or classification mismatch, re-read the live source and merged output first, name any source added, removed or stale list, and call it failed only when the fresh live state still disagrees with the behaviour under test.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user for the exact steps, reference image or definition of done when the bug report, visual target or existing behaviour is unclear, and check against that first.

- Use `muse.skill_search` to find `verification_before_completion` when you need the general rule that no completion claim stands without fresh verification evidence.

- Record the live check or true-path probe beside the fix so the next batch can reuse it instead of inventing a new shortcut.
