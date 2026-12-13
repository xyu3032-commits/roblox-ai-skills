# Check the registry before you assert a mechanism

## Read the registry or API list first

- Open the live registry, API list, or source table that defines the mechanism before you assert anything about it, and find the exact key, field, or entry in that source.

- Never assert from memory that a key exists, a field is writable, or a mechanism works in a certain way, because a guessed key, a guessed field, and a guessed pattern all look certain until a live check overturns them.

- Treat a name that resembles a known key as a lead to check, not as proof, and check the registry entry itself before you build on the resemblance.

- Treat what the user remembers about a mechanism as a lead to verify first, and check the registry or API list before you argue against that memory.

- Record the file path or table name you checked beside your claim, so a later reader can repeat the check from the same evidence.

## Test the mechanism before you build on it

- Run a small live check that exercises the exact mechanism you asserted, such as attempting the write or override in a probe and reading the result back.

- Treat the mechanism as proven only when the live check shows the asserted behaviour, and treat a probe that never touched the mechanism as no evidence for it.

- Drop the assertion at once when the live check contradicts it, and write down the boundary the check proved, naming what works and what does not.

- Re-check the mechanism after any change to the registry, the API, or the source data, because a mechanism that worked yesterday can stop working when its definition changes.

## Present the check beside the claim

- State the source you checked, what it showed, and what you tested, beside every mechanism claim you make.

- Say plainly when the registry or API list could not be read, and do not present the claim as verified in that case.

- Name what is still untested, such as a path that needs a real device check, instead of letting a passing code check stand for it.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use `muse.skill_search` to find `list_existence_audit` when the claim is a list of proposed items rather than a mechanism.

- Use `muse.skill_search` to find `verification_before_completion` when you need fresh verification evidence before claiming work is done.

- Use `muse.skill_search` to find `probe_true_user_path` when the mechanism must also be driven through the exact path the user takes.
