---
name: roblox-game-balance
description: Design, model, simulate, audit, and tune Roblox combat balance, progression curves, currencies, resource faucets and sinks, shops, crafting, loot tables, drop rates, pity or bad-luck protection, prestige/rebirth systems, reward schedules, and monetization value. Use when numerical game rules may create dominant strategies, inflation, dead zones, grind walls, impossible states, unfair paid advantages, or broken expected-value outcomes. Keep policy-sensitive and paid random-item conclusions tied to current Roblox guidance.
---

# Roblox Game Balance

Make numerical behavior explicit and test it across time, tiers, and player strategies. Treat theoretical results as model evidence, not proof of real player behavior.

## Required context

1. Read the applicable `AGENTS.md`, design rules, server configuration, persistence schema, monetization configuration, and analytics definitions relevant to the system.
2. Read [references/analysis-framework.md](references/analysis-framework.md) before calculating or proposing changes.
3. Inspect current values at their actual source of truth. Do not infer production values from UI text or screenshots alone.
4. Use `$roblox-docs` for current monetization, trading, paid random-item, disclosure, age, regional, and policy requirements.
5. Use `$roblox-game-design` when the intended player experience or rule is unresolved.

## Establish the model

Record:

- player cohorts or progression stages being modeled;
- session cadence and time horizon;
- all source files/config/version data;
- units for every value;
- formulas, ordering, rounding, clamps, caps, and reset behavior;
- deterministic versus random inputs;
- baseline strategy and plausible alternative strategies;
- assumptions, missing data, and confidence.

Do not silently convert minutes to sessions, nominal prices to effective prices, or displayed rates to server rates. Normalize units before comparing.

## Analyze by domain

### Combat

- effective damage per second over burst and sustained windows;
- time-to-kill across intended attacker/defender tiers;
- cooldown, uptime, hit probability, range, control, mobility, and resource cost;
- armor/resistance ordering and clamp behavior;
- healing/shield loops and unkillable states;
- strictly dominant options and choices that are never rational;
- team stacking, status overlap, critical hits, and boundary values.

### Economy

- every currency/resource faucet and sink with amount, frequency, eligibility, and cap;
- net flow per session/day/stage under multiple play styles;
- stockpile growth, inflation, hoarding, depletion, and sink obsolescence;
- conversion loops, arbitrage, duplication, and circular profit;
- affordability timelines and whether purchases remain meaningful;
- effects of trading, gifting, refunds, resets, and migrations.

### Progression and prestige

- XP/cost and power curves by milestone;
- expected time/actions/sessions to reach each milestone;
- dead zones, sudden walls, power spikes, and content-gate mismatch;
- catch-up mechanics, alternate paths, prestige/rebirth payback, and reset value;
- new-player versus veteran gap and party effects.

### Loot and random rewards

- probability mass sums and mutually exclusive/independent roll semantics;
- expected value and full distribution, not only the average;
- probability of obtaining an item by N attempts;
- duplicate handling, inventory pressure, pity state, reset rules, and guarantees;
- expected acquisition time/cost across player stages;
- useless outcomes and strategies that exploit roll ordering;
- paid versus earned attempts and every current policy/disclosure requirement.

### Monetization value

- entitlement/product effect, duration, stacking, and purchase frequency;
- value relative to earned alternatives and progression stage;
- server-authoritative fulfillment and idempotent receipts;
- pay-to-win, coercive pacing, misleading anchoring, or dark-pattern risk;
- regional/age/policy constraints verified from current sources.

Never optimize solely for spend or retention. Preserve informed choice, player trust, and the stated design pillars.

## Simulate and stress

1. Reproduce the current baseline before testing changes.
2. Evaluate low, typical, and high skill/activity scenarios.
3. Run sensitivity analysis around the most influential parameters.
4. Test min/max, zero, negative, overflow, duplicate, disconnect, and repeated-purchase/reward cases.
5. Compare current and proposed values with the same assumptions.
6. Keep random simulations seeded and report iteration count; use exact probability where practical.
7. Separate model output from observed analytics or playtest behavior.

Do not mutate live values while analyzing. If implementation is requested, propose a small versioned config change, rollback threshold, and validation plan before applying it.

## Validate implementation boundaries

- Keep authoritative balance calculation and rewards on the server.
- Validate all client-supplied quantities, target IDs, state, ownership, and request rates.
- Store tunable values in one versioned source of truth without exposing secret enforcement thresholds.
- Handle duplicate requests and receipt/reward retries idempotently.
- Version persistent state affected by curve or loot changes and define migration/compensation behavior.
- Instrument only metrics with a documented decision purpose and appropriate privacy boundary.

## Report

Use the report shape in [references/analysis-framework.md](references/analysis-framework.md). Include:

- sources and model version;
- assumptions and unit normalization;
- baseline tables/curves;
- outliers and degenerate strategies;
- sensitivity and uncertainty;
- policy or external-state checks;
- proposed changes with expected effect and risk;
- rollout, rollback, playtest, and telemetry validation plan.

Classify health as `HEALTHY`, `CONCERNS`, `CRITICAL`, or `INSUFFICIENT EVIDENCE`. Do not present a precise recommendation from guessed inputs.

## References

- [Analysis framework](references/analysis-framework.md): formulas, stress cases, and balance report structure.
