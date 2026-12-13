# Roblox Hit Evaluator | Roblox Game Breakout Evaluation Skill

Provide a Roblox game link, and let Codex, OpenClaw, or any research Agent supporting Agent Skills look up data, evaluate potential, and freeze auditable forecasts. It does not merely generate an analysis that "looks promising."

## Quick Start

Keep the complete directory intact and pass it to the Agent for installation; afterwards, simply provide a game link. It is recommended to evaluate only one game on the first run to verify the collection and reporting pipeline before considering batch integrations.

**Codex:** Place the directory in the current project at `.agents/skills/roblox-hit-evaluator/`.

**OpenClaw:** Place the directory in the corresponding Agent workspace at `skills/roblox-hit-evaluator/`.

The directory must contain `SKILL.md`, preserving `references/`, `scripts/`, and `templates/`. This structure is based on the official Skills documentation referenced in `references/research-basis.md`. Start a new session after installation; if the Skill is not detected, verify the current Agent workspace, permissions, and skill inventory. The actual root directory across different deployment environments must be confirmed by the Agent; do not alter global configuration without authorization.

### Install for Codex

```text
Read the complete roblox-hit-evaluator directory I provided.
Install it as a local Skill available to the current project, preserving the SKILL.md, references, scripts, and templates structure.
First verify the Skill directory actually utilized by current tools, and only add files for this Skill without modifying business code, dependencies, global configurations, or existing Skills.
Once installed, confirm that primary instructions and reference files can be read, and run the included tests.
Do not refactor the opportunity radar, do not build scheduling systems, and do not deploy.
```

### Single Game Research

```text
Use $roblox-hit-evaluator to evaluate this Roblox game:
[Paste official game link]

Collect real evidence first, then compute the score and output the report; do not merely return a research plan.
When an API key is missing, use existing search/browser capabilities; do not toss the task back to me.
Provide the potential score, evidence coverage, missing-data bounds, primary support, and counter-evidence, and freeze this forecast.
If historical data is missing, provide an early-stage candidate judgment without fabricating a 7-day curve.
Do not provide SEO site-building suggestions this round, do not set cron jobs, and do not modify business code.
```

### Rechecking the Same Game

```text
Use the recheck/review workflow of roblox-hit-evaluator.
First read the previously saved assessment.json and scored.json for this game, then collect the latest information.
Write the new evaluation to a new directory without overwriting the original forecast.
Output hit/miss for matured targets; write PENDING if not yet matured, and INCOMPLETE if data is lacking.
Explain whether new evidence strengthens or weakens the previous judgment, without retroactively altering old scores using hindsight data.
```

### Comparing Multiple Candidates

```text
Use roblox-hit-evaluator to compare the following games: [List of links].
Disambiguate each game first, applying the same model, data cutoff, and query scope.
Display complete score, partial score, and evidence coverage separately for each; do not automatically assign low potential to new games lacking data.
Provide a ranking of games worth continued research along with the single most important next action.
Explicitly list any candidates not completed in this cycle; do not masquerade shallow homepage reads as deep research.
```

## What's in the Box

- `SKILL.md`: Triggers, boundaries, execution steps, and acceptance criteria.
- `references/collection.md`: Source matrix, query strategies, keyless pathways, and stopping conditions.
- `references/metrics-and-scoring.md`: 5 groups / 15 metrics, numeric tiers, observation tiers, and missing-data handling.
- `references/model.json`: Machine-readable export of the current model; runtime authority resides in `evaluate.py`.
- `references/outcomes.md`: 30-day targets, frozen forecasts, and 7/14/30-day retrospective criteria.
- `references/research-basis.md`: Historical data adoption/corrections and official documentation links.
- `scripts/collect_public.py`: One-off Roblox snapshot collection; optional YouTube sample collection.
- `scripts/evaluate.py`: Historical metric derivation, input validation, scoring, forecast freezing, and outcome review.
- `templates/`: Assessment JSON template to fill and Chinese report template.
- `examples/`: **Explicitly labeled synthetic examples, not real game data**.
- `tests/`: Local unit tests.

## Capabilities and Boundaries

Requires existing browser, search, and network permissions from the Agent to conduct actual investigations. The Skill cannot grant these capabilities out of thin air.

Python utilities require Python 3.10 or higher; no pip installations are required. A YouTube API Key is optional; when unconfigured, the Agent falls back to existing browser/search capabilities. Do not treat Skill configurations or chat logs as secret stores.

```bash
python -m unittest discover -s tests -v
python scripts/evaluate.py score examples/synthetic-assessment.json --out /a/nonexistent/path/scored-demo.json
```

Windows, macOS, and Linux all use standard library path handling; the Agent selects the specific Python invocation command based on the environment. Replace the sample path above. Output files reject overwriting by default.

The collection script is only responsible for extracting a subset of structured data; it does not automatically watch videos, conduct community research, or verify semantic evidence. These tasks must be carried out by the Agent loading the Skill per the manual. Never claim "deep research is complete" simply after running a snapshot script once.

Scores reflect research priority, not breakout probability. The 30/25/15/20/10 weighting represents this v0.1 design and has not undergone out-of-sample training or probability calibration. No promises of monetization, revenue, or ranking are made.

The Skill does not automatically schedule recurring tasks. When long-term monitoring is required, it must be invoked by an existing scheduling system with explicit user authorization, without creating new persistent background services or frameworks.

## Current Validation

47 local unit tests pass, covering missing-data non-zeroing, rejection of future timestamps, rejection of mixed game identities, time-of-day sampling bias, rejection of isolated peaks as sustained breakouts, forecast hash verification, secret key sanitization, and more. On 2026-09-07, a read-only snapshot collection was performed on a public Roblox game page, successfully parsing Place ID, Universe ID, and public metric fields.

End-to-end YouTube API collection has not yet been executed, nor have all variations of Codex/OpenClaw deployments been covered. Official endpoints and Skill formats were verified against public documentation as of 2026-09-07; the currently substantiated conclusion is that calculation, validation logic, and a single public Roblox snapshot pass, not that the tool is "proven capable of predicting hits."

The script can validate structures, numbers, reference IDs, and timestamps, but cannot automatically prove that source texts are factual or that Agent observations are free of bias. Evidence and key videos should undergo initial manual spot-checking before being relied upon for continuous monitoring.

## License

This directory is distributed under the [MIT License](../LICENSE) along with the repository. Roblox and YouTube names and trademarks belong to their respective owners; this project has no affiliation with or endorsement from them.
