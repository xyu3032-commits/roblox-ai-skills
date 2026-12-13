# Derive expected totals from the live source

## Read the live total before you assert it

- Fetch the live source for the total at probe time, such as the merged catalog, the index file, or the data table, and count the entries from that read.

- Use the count from that read as the expected value in the assertion, and keep the read beside the assertion so a later reader can repeat it.

- Never copy an expected total from memory, an earlier report, or a previous probe run, because a source that grows makes every copied number stale.

- Re-read the live source in the same run when the probe runs later than the read, and use the fresh count when the two reads differ.

## Keep hardcoded totals out of assertions

- Write a literal total in a probe only when the behaviour under test fixes that total, and name the source and the date the number was true beside it.

- Prefer a lower bound, such as at least the entries the change adds, when the exact total is not the behaviour under test.

- Split one assertion that checks both presence and exact total into two checks, so a growing catalog fails only the check that actually broke.

- Treat any hardcoded total as expired the moment its source gains or loses an entry, and replace it with a live read instead of raising the number by hand.

## Report a count mismatch from the live source

- On a mismatch, re-read the live source first and compare the fresh count with the asserted count before you call the probe failed.

- Check whether a source was added, removed, or merged since the assertion was written, and name that change in the report when you find one.

- Call the probe failed only when the fresh live count still disagrees with the behaviour the probe checks, and record the live count, the asserted count, and the source in the report.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use `muse.skill_search` to find `list_existence_audit` when the list is an improvement or feature list rather than a probe assertion.

- Use `muse.skill_search` to find `probe_true_user_path` when the probe must also drive the exact path the user takes.

- Use `muse.skill_search` to find `verification_before_completion` when you need the general rule that no completion claim stands without fresh verification evidence.
