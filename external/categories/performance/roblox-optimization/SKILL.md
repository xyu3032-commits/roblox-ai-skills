---
name: roblox-optimization
description: Prevents Roblox memory leaks and conserves network bandwidth, frame CPU budget, and DataStore request quotas.
---

# Roblox Optimization

## When to Use
Use this skill when implementing loops, replication, VFX, hitboxes/physics, spawning, DataStore persistence, or diagnosing lag and memory growth.

## 1. Memory & Leak Prevention
- Track all `RBXScriptConnection`s, temporary instances, and spawned tasks per player/entity (cleanup / Maid / Trove pattern) and disconnect/destroy them on `PlayerRemoving` or `Destroying`.
- Clear per-player references (`table[player] = nil`) on player leave.
- Use `task.wait`, `task.spawn`, `task.delay`, and `task.defer` instead of legacy globals (`wait`, `spawn`, `delay`).

## 2. Network Bandwidth Savings
- Run tweens, particles, and cosmetic animations on clients—never replicate per-frame cosmetic CFrames from the server.
- Use `UnreliableRemoteEvent` for high-frequency non-critical updates (aiming, cosmetic FX); keep `RemoteEvent` for authoritative state transitions.
- Send compact IDs, numbers, buffers, and deltas rather than large tables or repeated strings.

## 3. CPU & Frame Budget
- Prefer event-driven signals (`AttributeChanged`, `CollectionService:GetInstanceAddedSignal`) over `Heartbeat` polling.
- Use `CollectionService` tags instead of `Workspace:GetDescendants()`.
- Prefer `Workspace:GetPartBoundsInBox`, `Workspace:GetPartBoundsInRadius`, or `Workspace:Raycast` with explicit `OverlapParams`/`RaycastParams` over `.Touched` spam.
- Set properties before assigning `.Parent` (never use 2-argument `Instance.new("Class", parent)`), pool frequently spawned objects, and write `StreamingEnabled`-safe client lookups.

## 4. DataStore Quota Conservation
- Cache player profiles in server memory; save only on periodic autosave (3–5 min), `PlayerRemoving`, `game:BindToClose`, and `ProcessReceipt`.
- Never write to DataStore on every coin or stat tick.
- Wrap DataStore calls in `pcall` with bounded exponential backoff and prefer `UpdateAsync`.

## Audit Script
Run `scripts/audit_perf.py <path>` to catch legacy `wait`/`spawn`/`delay`, 2-argument `Instance.new`, and `Workspace:GetDescendants()` calls.
