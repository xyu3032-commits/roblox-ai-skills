# Research Basis and Version Changes

## Source of Methodology and Evidence Boundaries

Candidate metrics for this version originate from early exploratory case studies covering growth, gameplay, engagement/decision-making, virality, and updates. The original research materials are not runtime dependencies of this Skill, nor are they distributed with the repository; cases within them contain overlapping samples, selection bias, and outcome leakage risks. Therefore:

- We do not claim the model has been validated on "100 independent samples";
- We do not treat exploratory case proportions as out-of-sample predictive capability;
- We do not adopt unvalidated probability functions, AUC, or accuracy rates;
- We do not require users to access any private reports, chats, or workspace files.

What this repository makes public are auditable rules, templates, synthetic samples, and tests. Anyone can inspect the calculation logic, but this does not equate to proving that the model can predict real hits.

## Design Goals and Version Rules

- Design Goals: Authentic data collection, quantified metrics, executable by research Agents, suitable for indie developers, separation of facts from speculation, and avoiding system expansion unrelated to this assessment.
- Methodological Directions: Growth, gameplay, engagement/decision-making, virality, updates; explicitly retain missing data; separate hit potential from SEO applications.
- New Rules in v0.1: 30/25/15/20/10 weight allocation, 15 sub-items, discrete tiers, 18-hour bucket coverage threshold, missing value bounds, total score qualification, 30-day dual targets, and review procedures. These are working hypotheses, not validated optimal weights.

## Content Not Copied from Legacy Reports

We do not treat zero search volume or absence of 50 entities as disqualified from becoming hits; we do not automatically deduct hit scores for late discovery; we do not treat the presence of pets, RNG, or "millions of combinations" as outcome evidence; we do not mandate 100 pages or dozens of pages to launch a site; we do not mix unreliable new site competition scores into game potential; we do not mechanically classify a 70% peak drawdown as failure; we do not equate endpoint update timestamps with content updates; we do not directly convert total scores into probabilities using legacy models.

The 30 success / 30 control cases in source reports were intentionally selected cases, not a random population. Feature proportions describe only these samples, and some sampling and encoding contain outcome information; this Skill does not refer to them as independently validated predictive power.

## Current Official Documentation (Verified 2026-09-07, verify at runtime)

- [S1] Codex Skills / Build skills: `https://developers.openai.com/codex/skills` (currently redirects to `https://learn.chatgpt.com/docs/build-skills`). Verified SKILL.md + YAML, supporting resources/scripts, local `.agents/skills`.
- [S2] OpenClaw Skills: `https://docs.openclaw.ai/skills`; creation guide `https://docs.openclaw.ai/tools/creating-skills`. Verified workspace `skills/`, SKILL.md structure. Skills do not grant extra tool/credential permissions.
- [S3] Roblox Games API reference: `https://create.roblox.com/docs/cloud/reference/domains/games`; Universes: `https://create.roblox.com/docs/cloud/reference/features/universes`. Verified official public details, favorites count, votes, and other endpoint categories; specific entry points may change.
- [S4] Roblox Analytics dashboard: `https://create.roblox.com/docs/production/analytics/analytics-dashboard`. Dashboard analytics require owner/authorized permissions; retention, DAU, and revenue cannot be faked from public snapshots.
- [S5] YouTube Search list: `https://developers.google.com/youtube/v3/docs/search/list`; Videos: `https://developers.google.com/youtube/v3/docs/videos`. Query time parameters, pagination, and current video resource statistics; current values cannot be used to recover initial 24-hour data.

On 2026-09-07, a read-only snapshot collection was completed using public Roblox game pages. Place ID, Universe ID, and public statistical fields were successfully parsed. YouTube collection still relies on the optional `YOUTUBE_API_KEY`; when unconfigured, existing browser or search capabilities should be used instead. A single end-to-end success does not prove long-term stability of third-party entry points, let alone predictive validity of scoring.
