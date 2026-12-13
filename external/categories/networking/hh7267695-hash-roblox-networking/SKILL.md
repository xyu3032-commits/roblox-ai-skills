---
name: roblox-networking
description: Design Roblox multiplayer replication, remote contracts, snapshots, round and lobby synchronization, teleports, and latency-tolerant client presentation.
---

# Roblox multiplayer and networking

Use for client/server and cross-server coordination. Open `roblox-security` for server-side validation, `roblox-data-stores` for persistence and queue semantics, and `roblox-physics` for simulation ownership.

1. Separate gameplay intent, authoritative state, and presentation. Identify the sender, receiver, rate, expected loss policy, and owner for each message.
2. Use reliable `RemoteEvent` for meaningful discrete requests and state changes, with revisions where reconnect or stream timing matters. Use `UnreliableRemoteEvent` only for replaceable samples. Use `RemoteFunction` for a bounded query that genuinely requires a reply, usually client to server.
3. Define what a late joiner needs to reconstruct current state. Send an initial snapshot followed by changes. Keep sensitive inputs and server records out of replicated containers and messages.
4. Budget by real recipients and frequency. Coalesce replaceable updates, scope broadcasts, and let clients render smooth presentation between samples.
5. Handle departure, character replacement, boot ordering, teleport failures and partial group transfers. Design a multiplayer feature around recovery outcomes as well as the happy path.

Open [replication, sessions, and matchmaking](references/protocols.md) before defining a protocol, debugging desynchronization, or introducing cross-server topology.

Primary references checked 2026-11-29. [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote) · [Teleport between places](https://create.roblox.com/docs/projects/teleport) · [Instance streaming](https://create.roblox.com/docs/workspace/streaming)
