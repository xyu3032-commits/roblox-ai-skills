---
name: roblox-horror-director
description: Define the server-side pacing and client presentation contract for dynamic Roblox horror and jumpscares. Use for scheduling, weighted event selection, crowd splits, synced timeline execution, or recovery.
---

# Horror director systems

Build a director only when variation, pacing, or multiplayer timing justify it. A fixed narrative reveal can inherit the same dispatch and cleanup contract as optional ambient events. Keep encounter pacing distinct from enemy decision-making and authoritative gameplay outcomes.

1. Model progression, encounter posture, action restrictions, route availability, and cohort readiness as explicit facts. Choose a bounded event cadence informed by observations such as chase state and damage, never inferred fear or health attributes of the person.
2. Filter candidates for eligibility before applying weights. Use scoped history, cooldowns, ownership reservations, budgets, and a no-op outcome. Keep recurring low-severity beats available without saturating major reveals.
3. Commit one immutable occurrence with a server clock and stable IDs for targets and local presentation. Keep locks, damage, doors, and objectives server-authoritative. Use dependable event signaling for essential transitions and a snapshot for rejoin.
4. Resolve presentation locally based on elapsed time, assets in view, user preferences, and current camera or UI ownership. Define an abbreviated cue or skip path. Restore state after normal exit, timeout, interruption, or respawn.
5. Preserve replay evidence with logs for eligibility, selection, exclusion reason, authoritative outcome, and presentation path. In future projects, verify density, variance, fairness, duplicate handling, and visible recovery.

Read [scheduling and presentation](references/scheduling-and-presentation.md) for the event schema, weighted choice, conflicts, synchronization, and diagnostics. Read [horror design](../roblox-horror-design/SKILL.md) for beat composition, [networking](../roblox-networking/SKILL.md) for remote contracts, and [NPC AI](../roblox-npc-ai/SKILL.md) for perception and pursuit. A tested [tension, cooldown and repeat-prevention core](../../../examples/genres/Director.luau) is the starting point for the selection rules.
