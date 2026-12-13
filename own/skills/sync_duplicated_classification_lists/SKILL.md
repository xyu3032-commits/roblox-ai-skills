# Update every list that classifies the same items

## Find every list before you add an item

- Search the codebase for every list, allowlist, roster, or source table that classifies the same items, and write down each one with its file path before you add anything.

- Do not assume the list you already know is the only list, because a second list that classifies the same items will silently misclassify every item you add to the first one alone.

- Treat a list you discover only after the change as a list you missed, and re-check the classification of every item you added.

## Update all lists in the same change

- Add the new item to every classification list in the same change, using the same identifier spelling in each list.

- Set any per list field, such as language or version, from the live catalog record for the item, and never infer it from the identifier pattern.

- Keep the lists in the same change together, so a later reader sees one change rather than a fix for a leak the first change caused.

## Verify classification from the live merged output

- Read the live merged output after the change, and count how the new item is classified in each view the user sees.

- Call the change done only when every view shows the item in the right group and no item from the official group appears in the community group or in an unclassified group.

- Re-read the lists first on a mismatch, and name the list that is stale in your report before you call the probe failed.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use `muse.skill_search` to find `list_existence_audit` when you need to audit a proposed list against what already exists.

- Use `muse.skill_search` to find `derive_expected_from_live_source` when a probe assertion needs its expected total read from the live source at probe time.

- Use `muse.skill_search` to find `verification_before_completion` when you need fresh verification evidence before claiming work is done.
