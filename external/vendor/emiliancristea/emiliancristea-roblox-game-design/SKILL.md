---
name: roblox-game-design
description: Design, decompose, document, reverse-document, and review Roblox game concepts and systems. Use for game pillars, player fantasy, core loops, system maps, mechanics, feature GDDs, dependency graphs, state transitions, formulas, tuning knobs, edge cases, acceptance criteria, MVP or vertical-slice scope, and design-to-implementation handoff. Use before implementation when game rules are ambiguous; do not use for implementation-only work with an already complete specification.
---

# Roblox Game Design

Turn creative intent into implementable Roblox rules. Preserve player experience while making ownership, persistence, networking, economy, UI, policy, and validation requirements explicit.

## Required context

1. Read the applicable `AGENTS.md` and existing concept, design, roadmap, and implementation documents.
2. Resume existing design work; do not create a competing source of truth.
3. Inspect the live place only when the task requires reverse-documenting or validating an existing implementation. Select the correct Studio first.
4. Read [references/system-design-standard.md](references/system-design-standard.md) before authoring or reviewing a system design.
5. Read [references/systems-map.md](references/systems-map.md) when decomposing a game or feature into systems.
6. Verify unstable Roblox APIs, policies, limits, and platform behavior with `$roblox-docs`.

## Choose the mode

| Request | Mode |
| --- | --- |
| Invent or refine the game's identity and loop | Concept and pillars |
| Break a concept into buildable parts | Systems map |
| Specify one mechanic or feature | System design |
| Check an existing GDD/spec | Design review |
| Recover intent from an existing place/codebase | Reverse documentation |
| Decide whether an uncertain mechanic is viable | Route to `$roblox-prototyping` |
| Model numbers, progression, loot, or economy | Route to `$roblox-game-balance` |

## Design workflow

### 1. Frame the player outcome

Establish:

- target audience and session context;
- player fantasy and intended emotions;
- core verbs and moment-to-moment loop;
- session loop and long-term loop;
- game pillars and explicit anti-pillars;
- social/multiplayer assumptions;
- target devices and input methods;
- MVP boundary and what is intentionally excluded.

Ask for a decision only when multiple choices would materially change the game. Present a small number of concrete options with tradeoffs and a recommendation. Record non-blocking assumptions explicitly.

### 2. Map systems and dependencies

Extract explicit systems from the concept, then infer hidden requirements. In Roblox, common implications include:

- inventory -> item definitions, server ownership, UI, persistence, migration;
- combat -> hit validation, health, status, animation, VFX/audio, anti-exploit, respawn;
- progression -> reward sources, unlocks, save schema, UI, analytics, balance;
- multiplayer -> remote contracts, replication, ownership, matchmaking/teleport flow, failure recovery;
- monetization -> product/pass configuration, receipt handling, entitlement state, policy, UI, fallback;
- user-generated or social features -> moderation, permissions, reporting, privacy, abuse cases;
- live events -> scheduling, versioning, rollback, cross-server state, expiration, observability.

Order systems by dependency layer and priority. Detect cycles, bottlenecks, and technically or creatively unproven systems. Use [references/systems-map.md](references/systems-map.md) for the output.

### 3. Specify one system precisely

Define the complete observable contract:

- player-facing behavior and rules;
- state model and valid transitions;
- inputs, outputs, ownership, and authority;
- formulas, variable ranges, clamps, and rounding;
- configuration/tuning knobs;
- normal, boundary, interrupted, concurrent, and failure behavior;
- dependencies and integration events;
- persistence schema and migration impact;
- UI, audio, VFX, accessibility, localization, and device needs;
- analytics purpose without collecting unnecessary data;
- abuse/exploit cases and server validation;
- performance and replication risks;
- testable acceptance criteria and explicitly excluded scope.

Use semantic rules rather than implementation guesses. If a technical constraint changes the design, verify it and record the decision.

### 4. Apply Roblox-specific gates

Every relevant design must answer:

- Which decisions are server-authoritative?
- What client requests exist, and how are type, range, state, ownership, permission, and rate validated?
- What data persists, what happens on load failure, and how does schema migration work?
- What happens when a player leaves, reconnects, teleports, dies, resets, or joins late?
- Does the feature work with touch, keyboard/mouse, and gamepad where targeted?
- Can text expand or localize without breaking the layout?
- Is important information communicated without relying on color or audio alone?
- Which assets require ownership, moderation, or rights verification?
- Does monetization or random reward behavior require current policy review or disclosures?
- What is the lowest-cost version that proves the player experience?

Do not invent fixed performance, retention, conversion, or economy targets. Use project targets or label proposed targets for approval and measurement.

### 5. Review implementability

Score the design against the standard and classify each finding:

- `BLOCKER`: implementation would require guessing or could violate policy/data safety;
- `MAJOR`: cross-system contradiction, missing failure behavior, or untestable rule;
- `MINOR`: clarity or completeness issue with a safe interpretation;
- `QUESTION`: material creative choice owned by the user;
- `NOTE`: non-blocking observation.

Check formulas with representative values, state transitions for unreachable or cyclic states, dependencies in both directions, and acceptance criteria for observable outcomes. Give a verdict of `READY`, `READY WITH CONCERNS`, or `NEEDS REVISION` with evidence.

### 6. Hand off

For an approved design:

1. identify the smallest implementation slice;
2. list affected systems and source-of-truth files;
3. route uncertain mechanics to `$roblox-prototyping`;
4. route numerical validation to `$roblox-game-balance`;
5. route implementation to `$roblox-game-developer`;
6. route unit-testable contracts to `$roblox-unit-testing`;
7. define the Play-mode checks expected from `$roblox-playtesting`.

Do not claim design approval when open blockers remain.

## Output

Report the mode, evidence read, decisions and assumptions, system boundaries, dependencies, risks, open questions, verdict, and next executable slice. Write or edit a design file only when the user requested a document or the surrounding task clearly includes it.

## References

- [System design standard](references/system-design-standard.md): required sections and review criteria.
- [Systems map](references/systems-map.md): Roblox categories, dependency layers, risk map, and priority model.
