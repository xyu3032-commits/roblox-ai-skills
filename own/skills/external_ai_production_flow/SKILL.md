# External AI Production Flow

## Check the trigger before building

- Treat any authorized build, optimization, redesign or batch production task as a trigger for this flow, including game features, models, art, numbers and copy.

- Run the trigger check before writing production code, modeling, or generating the batch. Starting first and adding the flow after the user asks is the failure this skill exists to prevent.

- Skip the flow only when the user explicitly says to skip it, or when the task is a small factual answer, a status check, or a single obvious repair with no design or production choices.

- Keep discussion separate from authorization. Do not start the flow or the build until the user has actually ordered the work.

## Run the strengthening chain

- Write the starting prompt from the current product, naming the exact project line, its current state, the authorized scope and any numbered carve outs.

- Send that prompt to DeepSeek first to optimize and strengthen it. Recalculate any numbers it returns and check its claims before using them.

- Send the strengthened prompt to ChatGPT next to strengthen it further. Reject suggestions that defer authorized work, cut the user's core design, or conflict with a standing order.

- Distribute production among the suitable external AIs after strengthening, with DeepSeek also producing rather than only planning. Pick each helper by task fit, speed, quota cost and past output quality, and reserve strong models and scarce credits for genuinely hard parts.

- Run independent production lines in parallel where they do not block each other, and keep one sample gate before a large batch so a wrong direction is caught on one item.

## Audit before landing

- Audit every external delivery item by item against the authorized list. Count what is full, partial, already present and not applicable, and name anything omitted.

- Verify numbers, licenses, proportions and wiring yourself. External output is data to check, never work to land unchecked.

- Land only audited increments on the fixed base, then verify with a real build or the closest real check the project allows.

- Deliver one integrated report that separates what is code proven from what still needs the user's device or visual judgment.

## Handle failures honestly

- Switch route immediately when a helper is muted, rate limited, timed out or returning errors. Do not keep retrying a stuck route while the batch waits.

- Disclose any fallback in the delivery report, naming which helper actually returned work and which did not. Never claim a named AI was used unless it returned work.

- Test provider availability per model rather than per provider. One model family failing does not prove the whole provider is broken, and one model working does not prove the rest work.

- Stop only for spending or publishing decisions, a genuine binary direction choice, or judgment that needs the user's eyes on a device. Decide small production choices yourself and keep the batch moving.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Reuse delivered assets, animation bases and permissively licensed material before asking any helper to create replacements.

- Ask a second helper for an independent critique of a sample when proportions, silhouette or detail quality will decide whether a batch succeeds.
