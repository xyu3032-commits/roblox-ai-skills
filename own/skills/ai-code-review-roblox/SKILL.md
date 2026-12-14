---
name: ai-code-review-roblox
description: Review Roblox Luau code for remote validation, DataStore safety, server authority, performance, memory leaks, and exploit exposure. Use when reviewing pull requests, auditing existing systems, or preparing Roblox experiences for release.
---

## When to Use

Use this skill when an AI assistant reviews Roblox code that handles player input, changes shared state, saves progress, creates persistent connections, or performs expensive work. Apply it to individual pull requests and broader audits of combat, inventories, trading, shops, matchmaking, building systems, user-generated text, and administrative tools.

A useful review follows a feature across its boundaries: client input, remote transport, server validation, state changes, persistence, and cleanup. Reading one `LocalScript` rarely establishes whether a purchase or attack is secure.

For existing projects, identify the framework and lifecycle conventions before proposing changes. Follow established patterns for services, controllers, promises, cleanup utilities, and profile ownership where those patterns are sound. Review custom networking wrappers and persistence libraries at their actual implementation boundaries.

The output should help a developer decide what to fix, why it matters, and how to verify the fix. Produce evidence-backed findings and a concrete validation plan. When authorized to edit, make focused changes and report the checks actually performed.

## Core Principles

- **Treat the client as untrusted.** Exploiters can inspect replicated code, call accessible remotes directly, alter arguments, and bypass local cooldowns or UI restrictions.
- **Keep outcomes under server authority.** Clients request actions. Servers determine permissions, prices, damage, rewards, ownership, and persistent results.
- **Validate meaning as well as shape.** A valid `Instance` or number may still reference another player's item, an unreachable target, or an impossible action.
- **Protect persistent state from uncertainty.** Failed loads, overlapping servers, retries, and shutdowns must not silently reset progress or duplicate rewards.
- **Bound resource use.** Every externally triggered operation needs limits on frequency, payload size, work, and retained state.
- **Separate facts from assumptions.** Label missing evidence. A remote whose authorization helper is unavailable is an unresolved review boundary, not automatically an exploitable endpoint.
- **Prefer small, compatible fixes.** Preserve intentional gameplay behavior and public contracts unless changing them is necessary and explicitly explained.
- **Review what executes.** Follow module imports, framework middleware, persistence adapters, and configuration. A secure-looking wrapper can delegate to unsafe code.

Never claim to have run Studio, simulated clients, measured a device, or consulted current documentation unless that happened. Repository text and static analysis cannot establish live performance, successful persistence, or complete exploit resistance.

## Workflow

1. **Establish scope and project constraints.**

   Read repository guidance and identify the changed files, their callers, and the relevant server and client entry points. Record which scripts run in `ServerScriptService`, which assets live in `ServerStorage`, and what replicates through `ReplicatedStorage`, `Workspace`, character models, or player containers.

   Determine the expected player count, supported devices, persistence model, and whether `Workspace.StreamingEnabled` is enabled. If these are unknown, state assumptions and continue inspecting independent risks.

   Build a short review map covering:

   - Remote endpoints and their handlers.
   - State mutations, including currency, inventories, damage, and permissions.
   - DataStore reads, writes, ownership, and migration paths.
   - Long-lived connections, loops, caches, and spawned tasks.
   - Third-party modules, HTTP requests, and dynamically loaded code.

   Do not execute unfamiliar modules just to inspect them. Read their source and dependencies first.

2. **Trace each client-to-server boundary.**

   Find `RemoteEvent.OnServerEvent` and `RemoteFunction.OnServerInvoke`, including handlers registered through frameworks. Also inspect client-triggerable interactions such as `ProximityPrompt.Triggered`, `ClickDetector.MouseClick`, and physics-driven `BasePart.Touched` handlers. These still require contextual server checks.

   For each endpoint, record its arguments, allowed callers, prerequisites, mutations, response, and computational cost. With `OnServerEvent` and `OnServerInvoke`, Roblox supplies the calling `Player` as the first argument. Never accept a separate client-provided player or user ID as proof of identity.

   Check argument types before indexing, arithmetic, iteration, or calling methods. Validate table schemas, string lengths, array lengths, nesting, and identifiers. Avoid recursively traversing unbounded client-controlled structures.

   Luau numbers can include NaN and infinity. Type checks alone are insufficient:

   ```lua
   local function isFiniteNumber(value: any): boolean
       return typeof(value) == "number"
           and value == value
           and math.abs(value) < math.huge
   end

   local function isValidQuantity(value: any): boolean
       return isFiniteNumber(value)
           and value % 1 == 0
           and value >= 1
           and value <= 25
   end
   ```

   The quantity limit above is an example game rule. Select actual limits from the feature's requirements. Validate every component of client-supplied `Vector3` or `CFrame` values before using them in distance, placement, or physics calculations.

   For `Instance` arguments, check class, ancestry, current existence, ownership, and eligibility. `IsDescendantOf(workspace)` only establishes location in the hierarchy; it does not establish permission to modify an object.

3. **Verify server authority and transaction boundaries.**

   Follow validated input to its effects. The server should resolve item definitions, prices, ammunition, cooldowns, rewards, and permission levels from server-controlled data.

   A purchase request should identify an item and quantity. The server retrieves the price, checks stock and funds, and performs the state transition. A combat request should express an intended action; the server evaluates equipment, timing, plausible origin, range, obstruction, and target eligibility according to the game's latency policy.

   Review yielding points carefully. A balance check followed by a yielding operation and a deduction can permit overlapping requests to spend the same funds. Use an established per-player transaction queue, lock, or non-yielding mutation path. Ensure failures release locks and leave a recoverable state.

   Server execution alone does not establish trustworthy physics. Clients commonly own their character assemblies and can influence movement and contacts. Check movement plausibility and action context; consider network ownership for critical physics objects. `BasePart:SetNetworkOwner(nil)` can be appropriate for server-controlled assemblies, but applying it indiscriminately can increase server load and reduce responsiveness.

   Do not trust a client-reported hit, `Touched` event, or character position as sufficient evidence for valuable rewards. Define tolerances that accommodate latency and normal movement without allowing arbitrary outcomes.

4. **Bound remote traffic, work, and response behavior.**

   Require application-level rate limits before expensive queries, large allocations, filtering, HTTP calls, or persistence requests. Platform transport throttling is not a gameplay permission system.

   Prefer a per-player, per-action token bucket or equivalent bounded limiter. For example, a cosmetic action might allow a burst of eight requests and replenish four tokens per second. These are design values, not Roblox platform limits. Tune them against legitimate bursts and worst-case server cost. Remove limiter entries when players leave.

   Add aggregate protection when many players can trigger the same expensive subsystem. A valid request from every player at once can still exhaust resources. Reject excessive quantities before doing proportional work, and avoid logging every rejected request during a flood.

   Review communication semantics:

   - `RemoteEvent` is asynchronous and suitable for requests and notifications.
   - `RemoteFunction:InvokeServer()` yields the caller; handlers must finish predictably and handle failures.
   - `RemoteFunction:InvokeClient()` can error or remain waiting on an unresponsive client. Avoid it in authoritative server workflows.
   - `UnreliableRemoteEvent` suits disposable updates such as visual effects. Delivery and order are not guaranteed. Its documented payload limit is 1,000 bytes per event; verify current documentation when payload size matters.

   A client UI timeout does not cancel an ongoing server transaction. Retries for purchases, trades, or claims need server-recognized operation identities and bounded deduplication state.

   Never broadcast arbitrary client payloads with `FireAllClients()`. Validate and reconstruct an approved message, restrict recipients, and cap frequency and size.

5. **Audit DataStore loading, mutation, and saving.**

   Locate `DataStoreService` access, including `GetDataStore()`, `GetAsync()`, `SetAsync()`, `UpdateAsync()`, and wrappers. Confirm production, development, and test environments use intentionally separated data. Studio access to production stores can affect real players.

   Treat DataStore calls as yielding operations that can fail or be throttled. Use `pcall`, classify failures, and apply bounded retries with backoff and jitter where appropriate. Distinguish “key successfully loaded and absent” from “load failed.” Never turn a failed load into a writable default profile that later overwrites existing progress.

   Review these persistence guarantees:

   - **Concurrent updates:** `UpdateAsync()` is appropriate for conditional transformations. Its callback can run multiple times and cannot yield. Keep it deterministic and free of external side effects.
   - **Stale snapshots:** Returning an old local profile from `UpdateAsync()` can still overwrite newer state. Check ownership, versions, or a deliberate merge policy.
   - **Session ownership:** Handle rapid rejoins, teleports, overlapping servers, expired leases, and crashes. Reuse a proven profile system when available.
   - **Dirty tracking:** If gameplay changes during an in-flight save, save completion must not clear the newer dirty state.
   - **Serialization:** Validate supported data types, valid strings, finite numbers, table structure, schema versions, and migrations. Do not persist `Instance`, `Vector3`, or `CFrame` values directly.
   - **Partial failure:** Multiple keys are not one atomic transaction. Trading, gifting, and shared inventories need an explicit reconciliation design.

   Standard DataStore values have a documented 4 MB per-key limit. Store names, scopes, and keys have documented 50-character limits. Verify current limits in Roblox documentation before designing near them. `HttpService:JSONEncode()` can help inspect encoded size, but local encoding does not prove that a write will succeed.

   Use `DataStoreService:GetRequestBudgetForRequestType()` with the relevant `Enum.DataStoreRequestType` to inspect available budget. Request types and limits differ; do not treat all operations as sharing a fixed allowance. Batch local changes and stagger autosaves instead of writing on every coin pickup or every frame.

   Save during play, on departure, and through `game:BindToClose()`. Roblox allows approximately 30 seconds for shutdown callbacks; this is a deadline, not a durability guarantee. Avoid serial shutdown saves that consume the entire window. Bound concurrency and use the persistence library's established release mechanism.

   For developer products, inspect `MarketplaceService.ProcessReceipt`. Grant through an idempotent, recoverable persistence flow keyed by purchase identity. Return `Enum.ProductPurchaseDecision.PurchaseGranted` only after the grant is durably established; return `NotProcessedYet` when it cannot be completed. Analyze crash windows between recording a receipt and granting its reward.

6. **Inspect the wider exploit surface.**

   Search for administrative remotes, debug commands, unrestricted asset identifiers, arbitrary object paths, dynamic `require()` calls, `loadstring`, HTTP integrations, and permission checks performed only in client code.

   Authorize administrative actions on the server using explicit user IDs or verified roles. A hidden GUI, obscure remote name, or client-side key is not authorization. Keep privileged server code and confidential configuration out of replicated containers. Treat anything sent to a client as inspectable.

   Review `HttpService:RequestAsync()` and related methods for destination allowlists, controlled methods and bodies, response validation, failure handling, and bounded retries. Avoid turning client input into an arbitrary outbound URL or external-service command. The documented general HTTP allowance is 500 requests per minute per game server; some Roblox endpoints have separate rules. Check current limits for the destination and reserve capacity for essential work.

   Review player-authored text before displaying it to other users. For custom non-chat displays, use `TextService:FilterStringAsync()` on the server with the actual author's user ID, then obtain the appropriate result using `GetNonChatStringForUserAsync()` or `GetNonChatStringForBroadcastAsync()`. Handle filtering failures without showing raw text.

   Modern chat should follow `TextChatService` filtering behavior and supported customization paths. Do not substitute a profanity word list for Roblox filtering. Bound text length before filtering and escape or disable `RichText` where user content could inject formatting.

7. **Measure performance against realistic workloads.**

   Identify hot paths in `RunService.Heartbeat`, `PreSimulation`, `PreRender`, render bindings, remote handlers, and loops. Count work per frame, per player, and per active object. An all-pairs player comparison grows quadratically; repeated descendant scans multiply that cost.

   Prefer event-driven updates, cached references with defined invalidation, and spatial queries such as `Workspace:GetPartBoundsInRadius()` with `OverlapParams` where suitable. Use `Workspace:Raycast()` with `RaycastParams` for relevant obstruction checks. Ensure queries exclude irrelevant geometry and have bounded follow-up work.

   Investigate repeated `GetDescendants()`, allocation-heavy table construction, large replicated property changes, excessive instance creation, and too many active physics assemblies. Evaluate pooling only when measurements justify its extra lifecycle complexity.

   Use Studio's MicroProfiler, Script Profiler, and Developer Console to connect suspected hot paths to measured cost. `debug.profilebegin()` and `debug.profileend()` can mark focused regions. Report the workload and device when sharing measurements.

   A 60 FPS frame lasts about 16.7 ms; a 30 FPS frame lasts about 33.3 ms. These are total frame intervals, not budgets available entirely to Luau. Include rendering, physics, input, and thermal constraints when evaluating mobile performance. Test on representative lower-end mobile hardware; desktop Studio results do not establish mobile readiness.

   For network cost, inspect frequency, recipient count, and payload size together. Sending a large state table to every client each frame is expensive even when each individual remote call is valid.

8. **Check streaming assumptions and resource lifetimes.**

   With `StreamingEnabled`, a client may not have distant parts or complete models. Client `WaitForChild()` calls can wait indefinitely for content that is not guaranteed to arrive. Use bounded waits or streaming-aware flows, and handle unavailable content explicitly.

   Client raycasts see locally available geometry. Do not use them as the sole authority for server decisions. Review interactions with streamed-out objects, respawns, teleports, and destroyed targets. Persistent models can help selected use cases, but making the entire world persistent sacrifices streaming benefits.

   For each persistent resource, identify who owns it and when it ends:

   - Connections to `RunService`, `Players`, input services, or other long-lived signals.
   - `BindToRenderStep()` registrations, which require matching `UnbindFromRenderStep()`.
   - Loops, delayed callbacks, promises, tweens, and tasks created with `task.spawn()` or `task.delay()`.
   - Tables keyed by players, characters, instances, request IDs, or historical events.
   - UI controllers and character controllers recreated after respawn.

   Destroying an instance does not cancel unrelated tasks or disconnect connections attached to long-lived services. Use the project's cleanup utility consistently, retain disconnect or cancellation handles, and make cleanup safe to call repeatedly.

   Prevent delayed work from affecting a replacement character or a player who has left. Check the relevant lifecycle or generation before applying results. Weak tables are useful in specific cases but do not replace explicit ownership and cleanup.

   Verify stability through repeated joins, respawns, menu openings, and feature activation. Inspect memory trends and retained objects after cleanup settles. One garbage-collection spike or a single high-memory reading does not establish a leak.

9. **Write findings that another developer can reproduce.**

   Order findings by practical impact. Each finding should contain:

   - Severity and confidence.
   - Exact file and line, or the smallest identifiable function.
   - Trigger, attacker capability, or operational failure condition.
   - Observed behavior and player-visible consequence.
   - A focused fix compatible with the existing architecture.
   - A reproduction or validation procedure.

   Reserve critical severity for evidence of severe compromise, such as arbitrary privileged execution or widespread persistent corruption. Use high severity for demonstrated unauthorized rewards, repeatable duplication, or destructive save behavior. Explain medium and low severity through realistic conditions and scope.

   Keep style preferences separate from security and correctness findings. Do not report hypothetical abuse as confirmed. If authorization lives in an unavailable dependency, identify the dependency and the exact guarantee requiring verification.

10. **Validate fixes and close the review honestly.**

    Use available Luau analysis, formatting checks, and existing tests. Add focused tests for consequential behavior, especially validation, idempotency, concurrency, and persistence recovery. Avoid tests that merely duplicate implementation details.

    In Studio's multi-client testing, send malformed arguments, NaN and infinity, invalid instances, oversized input, duplicate requests, and legitimate bursts. Exercise death, respawn, disconnect, latency, and simultaneous actions. Use a controlled test harness; do not flood public servers.

    Test persistence through injected failures in a wrapper, repeated loads, stale sessions, overlapping mutations, and shutdown. Use isolated test stores. Measure performance and cleanup with representative player counts and object populations.

    Finish with prioritized findings, changes made, checks completed, remaining uncertainties, and any required manual verification. A review with no findings should still identify its scope and untested boundaries.

## Prompt Templates

Copy either prompt into an AI assistant with repository access. If using pasted code, include the surrounding callers and helpers needed to trace the feature.

```text
Review this Roblox Luau project using the ai-code-review-roblox skill.

Start with repository guidance and map the client/server boundaries of the
feature under review. Follow remote handlers through authorization, state
mutation, persistence, responses, and cleanup. Inspect shared wrappers and
dependencies before judging their callers.

Prioritize:
1. RemoteEvent and RemoteFunction argument validation, finite numbers,
   instance ownership, contextual permission, rate limits, and bounded work.
2. Server authority over combat, currency, inventory, purchases, and rewards,
   including races around yielding operations and client-owned physics.
3. DataStore load failures, concurrent writes, stale sessions, retry behavior,
   schema migration, idempotency, autosaves, and shutdown.
4. Performance at realistic player counts, mobile constraints, streaming
   assumptions, connection leaks, retained tables, and uncancelled tasks.
5. Administrative paths, dynamic code loading, HTTP destinations, and text
   filtering.

Return prioritized, evidence-backed findings. For each, provide severity,
confidence, file and line, a concrete trigger, impact, a focused fix, and a
validation procedure. Separate confirmed defects from unresolved questions
and optional improvements.

Do not edit files. Do not execute unfamiliar modules or touch production
DataStores. State which checks you actually ran and which require Studio,
multiple clients, live services, or representative devices. If the supplied
scope is incomplete, continue the useful review and identify the exact
missing dependency or guarantee.
```

```text
Audit and fix the Roblox Luau changes in the current branch using the
ai-code-review-roblox skill.

Read project instructions and inspect the diff, related callers, networking
middleware, persistence layer, and cleanup conventions. Preserve intended
gameplay and existing public interfaces unless a security or correctness
fix requires a documented change.

Implement focused fixes for demonstrated defects. Validate client arguments
before expensive work; enforce permissions and outcomes on the server;
protect shared mutations across yields; prevent failed loads from becoming
destructive saves; and clean up player, character, and UI resources.

Use existing infrastructure for rate limiting, profile ownership, transaction
serialization, and resource cleanup when it provides the required guarantees.
Explain any gap instead of silently assuming the infrastructure is safe.

Run the relevant available checks. Add meaningful tests for consequential
validation, race, retry, or idempotency behavior. Use isolated persistence
tests and controlled adversarial requests. Do not publish, deploy, alter live
player data, or perform load tests against public servers.

Report what changed, the defect each change addresses, the checks and results,
and remaining manual verification. Include a concrete Studio test sequence
covering malformed remotes, duplicate actions, respawn, disconnect, streaming,
and persistence failures where relevant. Do not claim runtime or mobile
performance results from static inspection.
```

## Pitfalls

- **Trusting typed remote signatures.** Luau annotations help development; they do not validate hostile network input at runtime. Validate values before relying on their annotated types.
- **Using client cooldowns as enforcement.** Disabling a button or setting a local debounce does not limit direct remote calls. Enforce timing and cost on the server.
- **Accepting plausible but unauthorized instances.** An item can have the expected class and still belong to another player. Validate ownership and current action state.
- **Checking only distance.** Client-influenced character movement can defeat a proximity-only reward check. Review movement, progression, timing, and object eligibility together.
- **Adding `UpdateAsync()` without resolving ownership.** Replacing `SetAsync()` mechanically does not prevent stale whole-profile writes or duplicate side effects.
- **Saving defaults after a failed read.** A temporary service failure can become permanent progress loss when a fallback profile is saved on departure.
- **Deduplicating receipts only in server memory.** Servers restart, and receipts can be retried. Durable idempotency must survive process loss and close the reward/record crash window.
- **Creating hidden request queues.** Long `RemoteFunction` handlers, unbounded retries, and a spawned task per request can retain work faster than it completes.
- **Disconnecting only instance-local signals.** Destroying a GUI or character does not disconnect its controller from `RunService` or end its background loop.
- **Treating streamed-out content as deleted.** Client absence does not prove server absence. Interaction and UI flows need an explicit unavailable state.
- **Filtering on the client or displaying a fallback raw string.** Both can expose unfiltered user text. Keep filtering and failure decisions on the server.
- **Optimizing from intuition alone.** Replacing clear code with pools or complex caches can introduce stale references without improving the measured bottleneck.
- **Reporting certainty beyond the evidence.** A partial repository review cannot prove a feature secure, a save durable, or a game ready for low-end mobile devices.

## Acceptance Checklist

- [ ] Review scope, dependencies, assumptions, and unavailable evidence are recorded.
- [ ] Client/server execution locations and replicated assets are understood.
- [ ] Every relevant remote validates types, bounds, finite numbers, and semantic permissions.
- [ ] Instance arguments have appropriate class, ancestry, ownership, and lifecycle checks.
- [ ] Server-controlled data determines valuable outcomes and privileged actions.
- [ ] Rate limits, payload limits, and aggregate work bounds precede expensive operations.
- [ ] Yielding paths cannot bypass transaction guards or apply stale results.
- [ ] RemoteFunction failure and waiting behavior are acceptable.
- [ ] Failed DataStore loads cannot overwrite existing profiles with defaults.
- [ ] Concurrent writes, session ownership, dirty tracking, and retries are reviewed.
- [ ] Save data is serializable, bounded, versioned, and migrated deliberately.
- [ ] Shutdown handling supplements periodic saves.
- [ ] Receipts and other valuable retries have durable idempotency where needed.
- [ ] Text filtering, HTTP access, dynamic modules, and administrative paths are checked.
- [ ] Streaming behavior and client-owned physics are included in authority decisions.
- [ ] Connections, loops, tasks, caches, and render bindings have explicit cleanup.
- [ ] Performance claims include measured workloads and relevant device constraints.
- [ ] Findings include evidence, impact, a focused fix, and reproducible validation.
- [ ] Completed checks and remaining manual tests are reported accurately.
- [ ] No production data or public-server traffic was used for destructive or load testing.