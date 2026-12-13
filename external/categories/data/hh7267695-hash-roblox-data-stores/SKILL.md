---
name: roblox-data-stores
description: Design and repair Roblox persistence, player profiles, save migrations, receipts, leaderboards, and temporary cross-server data with explicit consistency and recovery.
---

# Roblox data stores

Choose this for data that must survive a session, concurrent writers, lost progress, irreversible rewards, or shared expiring queues. Use `roblox-networking` for match flow and `roblox-security` for caller authorization.

- Choose storage by durability, consistency, and failure behavior. Use a standard data store for canonical durable records, an ordered store for derived integer rankings, and MemoryStore for expiring data. MessagingService carries notifications.
- Define load states distinctly. Initialize defaults only for a confirmed missing record. Deny durable mutations or explicitly offer a temporary read-only mode on failure. Never save fallback defaults over an unknown profile.
- Validate and migrate stored records before enabling mutations. If two sessions can write the same profile, encode a session claim and a stale-writer check. Use `UpdateAsync()` for atomic per-key transforms.
- Track revisions in memory, batch dirty saves, stagger autosaves, budget cloud calls, and coordinate leave and shutdown through one finalizer. Keep retry deadlines bounded.
- Plan recovery and privacy before shipping: make receipts idempotent, version schema changes, isolate test data, and document every store that contains user-associated data.

A pure migration module with tests is in [examples](../../../examples/README.md). Open [profile lifecycle and recovery](references/profiles.md) for store selection, session fencing, receipt semantics, migration, budget management, and future validation.

Primary references checked 2026-11-29. [Data stores](https://create.roblox.com/docs/cloud-services/data-stores) · [Request limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits) · [Player data and purchases](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing)
