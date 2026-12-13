# Audit a proposed list against what already exists

## Build the live inventory first

- Use this skill before you draft any improvement list, feature list, or what is missing list with 10 or more items.

- Read the live source, data tables, settings keys, and feature registries for the area the list covers before you write a single candidate item.

- Do not rely on memory, an earlier list, or a summary of what you think exists, because memory is where duplicates enter the list.

- Record the inventory you checked by file path or table name, so the audit can be repeated from the same evidence.

## Classify every candidate before you list it

- Check each candidate against the live inventory and mark it as exists, partially exists, or new.

- Treat an item as exists when the live code already provides the same behaviour under any name, even when the name differs from your candidate.

- Treat an item as partially exists when part of the behaviour is present and part is missing, and write down which part is present and which part is missing.

- Drop every item marked exists from the proposed list instead of presenting it as new work.

## Present only new work and mark partial work

- Present only items marked new as new work, and present partial items in a separate group with the existing part stated first.

- State how many candidates you checked, how many you dropped as existing, and how many you kept as partial, before you present the list.

- Ask the user to decide a partial item when the missing part is unclear, and do not present a partial item as fully new.

- Split a list that spans several subsystems and audit each subsystem separately, because one inventory never covers a whole product.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user which existing behaviour counts as done when the definition of done is unclear, and audit against that definition.

- Use `muse.skill_search` to find `writing_plans` when a kept item needs an implementation plan, and use `systematic_debugging` when an item marked exists still behaves as if it were broken.
