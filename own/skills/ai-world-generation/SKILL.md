---
name: ai-world-generation
description: Design and implement deterministic procedural worlds for Roblox with chunk streaming, level of detail, mobile-aware instance budgets, and authored landmarks. Use it when building or reviewing an explorable world that must generate consistently, stream safely, and fit real Roblox server and client constraints.
---

## When to Use

Use this skill when an experience needs an explorable world that is larger than a single practical scene, or when terrain, props, resources, and encounters should vary by seed. It applies to both new procedural systems and existing Roblox places that need chunk loading, unloading, or lower-detail representations.

Use it for projects such as:

- A terrain world where players can travel between generated regions.
- A repeatable dungeon, island, road network, or survival map.
- A persistent world whose seed and landmark placement must remain stable across servers.
- A game that mixes authored points of interest with procedural terrain between them.
- A mobile experience where instance count, memory use, physics work, and replication must be controlled.

This skill is for real Roblox projects. Design around Roblox’s server and client execution model, replication, `Workspace` streaming, `DataStoreService` budgets, and the cost of Parts, meshes, physics, and network ownership. Treat all performance numbers below as starting budgets to measure on target devices, not universal engine limits.

Do not begin by generating thousands of instances. First clarify the game loop, visible travel distance, terrain style, multiplayer requirements, persistence needs, and minimum supported device. If these are unknown, make explicit assumptions and keep the generation system configurable.

## Core Principles

### 1. Separate world identity from runtime state

A world seed and chunk coordinates should determine the stable contents of a chunk. The same seed and coordinate must produce the same terrain and landmark choices regardless of which chunk generated first or which player requested it.

Keep stable generation inputs separate from mutable gameplay state:

- **Stable inputs:** world seed, chunk coordinate, generator version, biome configuration, landmark catalog.
- **Runtime state:** player-built objects, harvested resources, opened doors, enemy state, and temporary effects.

Do not use the server’s current global random sequence as the identity of a chunk. If one chunk consumes a different number of random values after a code change, the contents of every later chunk can shift. Instead derive a deterministic seed per chunk and per feature, then use a local `Random.new(seed)` generator. Use a documented integer hash or seed-mixing function that gives different streams to terrain, props, resources, and encounters. Keep the generator version with persisted world data so intentional algorithm changes can be handled.

Roblox’s `math.noise` is useful for smooth terrain and biome fields, but it is not a substitute for a complete seeded world model. Supply coordinates derived from the world seed, and test that the same input produces the desired result in your generation path. Avoid relying on undocumented behavior or on the order chunks happen to load.

### 2. Make chunks the unit of work

Define one coordinate system and one chunk size early. For a block or prop world, a chunk might cover 64–256 studs per side; select the size based on sightlines, traversal speed, and generation cost. A small chunk reduces the amount of work per request but increases scheduling, bookkeeping, and boundary complexity. A large chunk reduces bookkeeping but creates spikes and wastes work when only part of it is visible.

Convert world positions to integer chunk coordinates using a single helper. Be careful with negative coordinates: ordinary rounding can assign positions inconsistently around zero. Use floor-based coordinate conversion and test points on both sides of chunk boundaries.

Track each chunk with explicit state, such as `Unloaded`, `Queued`, `Generating`, `Active`, and `Retiring`. Make generation idempotent: receiving two requests for the same coordinate must not create duplicate models. Give each generation task a cancellation or stale-result check so a chunk that is no longer needed does not finish and activate after a player has moved away.

### 3. Use Roblox streaming and game-level chunking together

`Workspace.StreamingEnabled` controls engine streaming of workspace content to clients. Configure and test it in the place’s Workspace properties. Streaming can reduce client memory and network work, but it does not design the world’s chunk boundaries, prevent server generation spikes, or determine when your generator should stop producing distant content.

Use game-level chunk management to decide what the server creates, retains, and simulates. Let engine streaming decide which eligible workspace content is sent to each client. These systems complement each other.

Roblox exposes streaming-related Workspace properties, including `StreamingMinRadius` and `StreamingTargetRadius`; use Studio’s current property descriptions and test on actual network conditions before changing them. The minimum radius represents an area the engine prioritizes keeping available around a client; the target radius guides streaming behavior beyond that. Do not assume a precise delivery time or that every object outside a chosen radius is immediately removed.

Models have a `ModelStreamingMode` property. `Default`, `Atomic`, and `Persistent` have different streaming behavior. Use `Atomic` when a model must arrive as a complete unit for a coherent visual or interaction, and use `Persistent` only for content that genuinely must remain available to clients. Persistent models can undermine the memory benefits of streaming if overused. Test landmark models and interactive assemblies with streaming enabled, including cases where a player approaches, leaves, and returns.

Do not treat client-side chunk visibility as proof that the server has loaded or validated an object. The server owns authoritative gameplay state. A client may request an interaction by sending an identifier or coordinate through a `RemoteEvent`, but the server must check that the chunk and target are valid, the player is close enough, and the action is allowed.

### 4. Build a staged generation pipeline

Generation should happen in manageable stages:

1. Calculate cheap metadata: biome, height samples, spawn eligibility, and landmark candidate.
2. Build the terrain or collision representation.
3. Add high-value structures and essential navigation.
4. Add gameplay objects such as resources or encounters.
5. Add cosmetic detail only when time and density budgets allow.

Use a scheduler to process a bounded amount of work per frame or time slice. `task.defer` and `task.spawn` can schedule Luau work, but they do not make CPU-heavy generation free or automatically distribute it across cores. Avoid one long loop that clones thousands of instances in a single frame. Profile both server and client, and consider parallel Luau only when the work and APIs are suitable for it; keep Instance creation and world mutation in supported execution contexts.

Prebuild reusable templates in `ServerStorage` for server-created content or `ReplicatedStorage` when clients need access to assets. Clone only the content needed. Set properties before parenting a new model into `Workspace` where practical, so clients do not receive a sequence of partially configured objects.

For terrain surfaces, compare Roblox `Terrain` voxel operations with Part-based construction. `Workspace.Terrain:FillBlock`, `FillBall`, and `FillRegion` are real APIs, but their voxel resolution and region behavior should be tested for the intended style. Parts are convenient for modular geometry and interaction, but a large number of individual Parts increases memory, replication, rendering, and physics costs. Use `MeshPart` or combined authored assets for static visual detail where appropriate, while retaining simple collision geometry for gameplay.

### 5. Define level of detail by gameplay and distance

LOD is a deliberate replacement of content with cheaper representations. It is not merely hiding a model after it has already been created and replicated.

Create distance bands, for example:

- **Near:** full collision, interaction, effects, and detail.
- **Middle:** simplified mesh or grouped visual, with only required collision.
- **Far:** silhouette, low-cost landmark marker, or no representation.
- **Unloaded:** no game-generated chunk content retained in the server’s active set.

Choose bands using player speed, camera behavior, and the time needed to load a replacement representation. Add hysteresis: the near representation might switch out at one distance and switch back in at a shorter distance. This prevents rapid toggling when a player stands near a boundary.

Keep gameplay authority independent from client visual LOD. The server can validate interaction range and state without sending every decorative object. Use tags, attributes, or stable IDs to identify meaningful objects, but do not put thousands of unique attributes on cosmetic instances. For replicated state, send compact descriptions of meaningful changes rather than repeatedly transmitting the entire generated chunk.

### 6. Set explicit density and performance budgets

A mobile budget must be measured on the weakest supported devices, not inferred from a desktop Studio session. Decide budgets for active chunks, visible instances, collidable objects, moving assemblies, effects, and memory. Record a baseline with MicroProfiler, Studio’s performance tools, and device testing.

As an initial design target, a modest mobile scene might aim to keep only a few hundred actively simulated or collidable objects near a player and to avoid thousands of individually moving assemblies. Static visible detail can be higher when it is efficiently represented, but the acceptable count depends heavily on mesh complexity, materials, draw calls, shadows, screen coverage, and device GPU. Treat any specific count as a test target, not a Roblox guarantee.

Reduce costs by:

- Using anchored parts for static scenery and avoiding unnecessary constraints.
- Disabling collision, touch, and query behavior where gameplay does not need it (`CanCollide`, `CanTouch`, and `CanQuery`).
- Reusing templates and avoiding duplicate decorative geometry.
- Limiting particles, transparent layers, dynamic lights, and shadow-casting detail.
- Pooling frequently reused effects when profiling shows clone and destroy churn is costly.
- Keeping distant detail low and limiting physics ownership or simulation of far-away objects.
- Using a small number of collision shapes for an authored landmark.

Make budgets visible in configuration and telemetry. For example, log active chunk count, generated instance count, generation time, and queue depth in development builds. A generator that is fast for one chunk can still fail when several players cross boundaries at once.

### 7. Freeze empty chunks by removing work, not pausing the whole server

An empty chunk is one that has no nearby players and no gameplay state that requires active simulation. Define this carefully: a chunk containing a moving vehicle, an enemy pursuing a player, a timed event, or a player-built object may not be safe to freeze.

For inactive chunks, stop producing unnecessary work. Options include:

- Retain only compact metadata and destroy reconstructible visual instances.
- Move reusable server-only templates or dormant content out of `Workspace`, such as into `ServerStorage`.
- Keep a lightweight record of persistent changes and rebuild the chunk when needed.
- For simple static assemblies that remain loaded, anchor parts and disable unneeded collision, touch, and query behavior.

Do not assume that moving a model to `ServerStorage` preserves client-visible state; it is not replicated there. Do not rely on a nonexistent “freeze chunk” API. Roblox does not provide a general chunk-level simulation pause switch. Your system must decide which instances remain, which are removed, and which gameplay systems stop updating.

When unloading a chunk, disconnect event connections, stop timers and loops, clear references, and release cached objects that are no longer needed. Otherwise, destroyed instances can remain reachable through tables or closures, retaining memory. On reload, rebuild from the seed and apply saved changes in a defined order.

### 8. Make landmarks authored, deterministic, and boundary-safe

Hand-authored landmarks provide navigation, pacing, and memorable places that purely random noise rarely produces. Store landmark templates as authored models and place them through deterministic rules. A landmark can be selected from a catalog by biome, distance from spawn, neighboring landmark spacing, terrain slope, and route constraints.

Use a footprint in chunk coordinates, not only a center point. A large landmark may span several chunks; designate one owner coordinate or a stable landmark ID so neighboring chunks do not independently place duplicates. Keep its authored pivot and orientation stable. Define how terrain under it is flattened, fitted, or excluded from ordinary generation.

Landmarks should have a low-detail representation for distant views and a clear load boundary. For interactions, place authoritative objects and state on the server. Use collision proxies where detailed visual geometry would create excessive physics cost. Test landmark streaming with a player moving quickly across its footprint and with different clients approaching from different directions.

### 9. Persist only what cannot be regenerated

`DataStoreService` is for durable state across sessions, not for saving every generated Part or every chunk’s unchanged terrain. Store a compact world record: seed, generator version, configuration version, and meaningful player changes. Reconstruct deterministic terrain from the seed.

Roblox DataStores have request budgets and throttling. Operations such as `GetAsync`, `SetAsync`, and `UpdateAsync` can fail or be throttled; use `pcall`, respect the service’s request budget, and avoid writes on every movement or harvest event. `UpdateAsync` is useful when a value must be updated without blindly overwriting concurrent changes, but its callback can be retried, so keep it free of side effects. A DataStore key has a 4 MB value limit; design records far below it and consider splitting data into bounded keys when necessary. Do not interpret that limit as a target payload size.

Batch and debounce saves. Save important changes at controlled points and during `PlayerRemoving` and `BindToClose`, while recognizing shutdown time is limited and saves can fail. Keep the runtime world usable if persistence is temporarily unavailable. Do not send private keys or DataStore contents to clients.

### 10. Treat remotes and generated text as untrusted boundaries

Use `RemoteEvent` and `RemoteFunction` only when a client-server message is required. A client can invoke remotes with arbitrary arguments, at arbitrary times, and repeatedly. Validate types, numeric ranges, chunk ownership, target existence, distance, permissions, and rate limits on the server. Prefer a server-side request such as “interact with this known object ID” over accepting a client-supplied model, placement transform, or generation result as truth.

Do not ask clients to choose authoritative seeds or claim that a chunk has been generated. The server should determine the world seed and validate any client request against server state. Use `RemoteEvent` for asynchronous notifications; avoid yielding the server on a `RemoteFunction` request that can be invoked at high frequency.

If player-authored names, signs, or descriptions appear in generated spaces, filter them with `TextService:FilterStringAsync` and the appropriate result method for the display context, such as `GetNonChatStringForBroadcastAsync` for text shown to all players. Handle filtering failures safely and do not display unfiltered user text. Procedural names generated from a fixed developer-authored word list are not player input, but still avoid names that violate Roblox content rules.

Use `HttpService:JSONEncode` and `JSONDecode` only when a real HTTP or serialization need exists. `HttpService` requests require HTTP requests to be enabled in experience settings and are subject to platform limits and failure. Do not call an external generation service from the live server for every chunk. Keep generation deterministic and local where possible; if importing authored configuration through HTTP, validate and bound the response before using it.

## Workflow (numbered steps, concrete and actionable)

1. **Write a world brief.** Record the game loop, supported player count, expected travel speed, camera type, world style, minimum device, persistence needs, and whether the server must simulate distant gameplay. State unknowns as assumptions.

2. **Choose chunk coordinates and size.** Define chunk width/depth in studs, vertical strategy, and coordinate conversion. Add boundary tests for positive and negative coordinates. Estimate how many chunks can be active around one player and around a full server.

3. **Define the deterministic inputs.** Decide how the world seed is created and stored. Implement a stable per-chunk seed derivation, then separate random streams for terrain, landmarks, props, and gameplay. Include a generator version in saved data and development logs.

4. **Specify chunk state and ownership.** Implement a server-side chunk registry keyed by integer coordinates. Define transitions, duplicate-request handling, cancellation, unload behavior, and which system owns landmark footprints. Keep a chunk from entering `Generating` twice.

5. **Build the simplest terrain slice.** Generate a small grid of chunks using the intended terrain representation. Verify height continuity, biome transitions, negative coordinates, and repeatability after a server restart. Keep cosmetic props out until the base shape and boundaries work.

6. **Add hand-authored landmarks.** Create a small catalog of tested models with pivots, footprints, allowed biomes, terrain rules, collision proxies, and distant representations. Place them deterministically and confirm adjacent chunks cannot duplicate or cut them off.

7. **Add staged content generation.** Build terrain, landmark essentials, gameplay objects, and decoration in separate phases. Bound work per scheduler step, track queue depth, and cancel stale requests. Measure generation time when multiple players enter new chunks together.

8. **Connect streaming.** Enable and test `Workspace.StreamingEnabled`. Review `StreamingMinRadius`, `StreamingTargetRadius`, and `ModelStreamingMode` in the context of the game. Check that interactions still work after models stream out and back in, and that persistent models are genuinely necessary.

9. **Implement distance-based LOD.** Select near, middle, far, and unloaded representations. Add hysteresis. Ensure far content does not retain expensive physics, interaction scripts, or unnecessary replicated state. Keep server validation independent of what the client currently renders.

10. **Set and measure density budgets.** Track active chunks, instance counts, moving assemblies, generation duration, memory, and client frame rate. Test on low-end mobile hardware and with realistic network latency. Reduce geometry, physics, effects, or chunk radius based on measurements.

11. **Implement safe unloading and freezing.** Define what makes a chunk empty. Stop its update loops, clear connections and references, and either retain cheap state or remove reconstructible instances. Confirm that active gameplay objects are not frozen or lost accidentally.

12. **Add persistence for changes.** Save the seed, generator version, and compact changes such as harvested resources or player-built structures. Handle DataStore errors and budgets with retries that use backoff, debounce writes, and avoid assuming every save succeeds. Validate that loading a saved world reproduces the same base layout.

13. **Secure client requests.** Review every `RemoteEvent` and `RemoteFunction` that relates to chunks, placement, or interaction. Validate all inputs on the server, add rate limits, and confirm clients cannot reveal or alter authoritative state by sending invented coordinates or object IDs.

14. **Run acceptance scenarios.** Test fast travel across boundaries, two players requesting the same chunk, server restart with the same seed, missing DataStore response, landmark spanning several chunks, a client leaving and re-entering streamed content, and the minimum mobile device. Fix measured bottlenecks before increasing world size.

## Prompt Templates

### Template 1: Design a chunk system for an existing Roblox place

```text
Act as a senior Roblox Luau engineer. Help me design a deterministic procedural world and chunk streaming system for this real experience.

Project facts:
- Game loop:
- Camera and movement speed:
- Expected players per server:
- Minimum supported device:
- Terrain style and chunk dimensions, if chosen:
- Current use of Workspace.StreamingEnabled:
- Persistence requirements:
- Existing scripts, models, and remotes:

First inspect the facts I provide and list any assumptions. Then propose:
1. A server/client responsibility split.
2. A chunk coordinate system and state machine.
3. A deterministic seed strategy that is stable regardless of generation order.
4. A staged generation pipeline and per-frame work limits.
5. Near, middle, far, and unloaded LOD behavior.
6. A mobile performance budget with measurable counters and profiling steps.
7. A safe policy for empty chunks and state that must be persisted.
8. A hand-authored landmark placement strategy that prevents duplicates across boundaries.
9. RemoteEvent validation rules and DataStore failure handling.
10. A phased implementation plan with concrete Luau module responsibilities.

Use real Roblox APIs only. Explain where Workspace streaming and game-level chunking interact. Do not claim that a client controls authoritative generation. Mark performance numbers as initial targets that need device profiling. Ask for missing facts only when they block a sound design; otherwise state a reasonable assumption.
```

### Template 2: Review or implement a chunk generator

```text
Review the Roblox Luau code and project details below for a procedural chunk generator.

Requirements:
- World seed:
- Chunk size and coordinate convention:
- Generator version:
- Required deterministic content:
- Maximum active chunks:
- Target mobile devices:
- Landmark models and footprints:
- Data that must persist:
- Existing RemoteEvents or RemoteFunctions:

Code and relevant object hierarchy:
[Paste code and describe the Explorer hierarchy here.]

Find concrete correctness, security, memory, streaming, and performance problems. Pay special attention to:
- Duplicate generation and unload/reload races.
- Negative chunk coordinates and boundary ownership.
- Stable seed derivation independent of chunk request order.
- Large loops that create too many Instances in one frame.
- Server/client authority and validation of every remote argument.
- Objects that remain referenced after chunk unload.
- DataStore request budgets, retries, and the 4 MB per-key limit.
- Landmark footprints crossing chunk boundaries.
- StreamingEnabled and ModelStreamingMode behavior.
- Collision, touch, query, physics, and decoration density on mobile.

Then provide the smallest practical code changes, explain where each ModuleScript or Script belongs, and give a short manual verification plan. Use only existing Roblox APIs. Do not invent APIs or assume tests have been run.
```

### Template 3: Add deterministic authored landmarks

```text
Help me integrate hand-authored landmarks into my seeded Roblox world.

World details:
- Seed and generator version:
- Chunk dimensions and coordinate system:
- Biomes and terrain representation:
- Landmark models, pivots, and footprint sizes:
- Required spawn, route, and spacing rules:
- Streaming and LOD setup:
- Gameplay interactions inside landmarks:

Design a deterministic placement system that assigns each landmark a stable ID and owner coordinate, accounts for its complete footprint, and prevents neighboring chunks from creating duplicates. Specify how to handle terrain under each template, near and distant representations, collision proxies, server-authoritative interactions, and unload/reload behavior. Include Luau pseudocode or implementation code only where the project details support it. Identify assumptions and provide edge cases to verify, including negative coordinates and landmarks that cross chunk boundaries.
```

## Pitfalls

- **Using one shared random stream:** adding a new decorative roll can change every later chunk. Derive independent streams from the world seed, coordinate, generator version, and feature category.
- **Rounding chunk positions:** coordinates near zero or a negative boundary can land in the wrong chunk. Use one floor-based conversion function everywhere.
- **Confusing streaming with generation:** `StreamingEnabled` streams eligible Workspace content to clients; it does not prevent the server from generating an oversized world or clean up your chunk registry.
- **Assuming streamed models are always present:** client interactions can run while a referenced object is not locally available. Validate on the server and handle streamed-out visual references gracefully.
- **Making too many models persistent:** `ModelStreamingMode.Persistent` can keep content around and reduce the memory gains streaming was meant to provide.
- **Creating everything in one frame:** cloning and configuring a large number of Parts at once can stall the server or client. Stage work and profile the worst case of multiple players entering new areas.
- **Destroying a chunk while gameplay state is active:** enemies, vehicles, timers, and player-built objects may need to be serialized, migrated, or kept alive. “No nearby player” is not sufficient by itself to prove a chunk is safe to unload.
- **Moving content to `ServerStorage` and expecting it to remain visible:** `ServerStorage` is not replicated to clients. Rebuild or move it back into a replicated location when needed.
- **Leaving connections and references behind:** a destroyed model may still be retained by a registry, event callback, timer, or closure. Clear ownership and stop work during unload.
- **Using complex Parts for every visual detail:** many collidable or queryable parts increase physics and interaction cost. Separate visual assets from simple collision proxies.
- **Building LOD as visibility toggles only:** hiding a detailed model can leave its replication, memory, scripts, collision, and server update costs intact. Use cheaper representations and remove inactive content where appropriate.
- **Using `RemoteEvent` requests as authority:** clients can forge chunk coordinates, object IDs, and placement data. Validate arguments, range, permissions, world state, and request frequency on the server.
- **Saving generated terrain in DataStores:** this duplicates content that can be reconstructed and can exceed request budgets or the 4 MB per-key value limit. Persist only seed metadata and meaningful changes.
- **Retrying DataStore writes in a tight loop:** throttling and transient errors can become a request storm. Use protected calls, bounded retries with backoff, and debounced saves.
- **Trusting `UpdateAsync` callbacks to run once:** callbacks may be retried. Keep side effects such as awarding items or firing remotes outside the callback.
- **Displaying unfiltered player text:** player-made signs and names must be filtered with `TextService` before display. Handle filtering failure without showing the original text.
- **Calling `HttpService` for every generated chunk:** network latency, request limits, service failures, and enabled-setting requirements make live per-chunk calls fragile. Keep core generation local and deterministic.
- **Testing only in Studio on a desktop:** mobile GPU, memory, thermal throttling, and network conditions can expose failures that desktop play hides. Profile the weakest supported device and realistic player density.
- **Treating a guessed instance count as a platform limit:** cost depends on geometry, rendering, physics, materials, and device. Track measurements and adjust budgets from real profiling.

## Acceptance Checklist

- [ ] The project has a documented world seed, generator version, chunk size, and coordinate convention.
- [ ] The same seed and chunk coordinate produce the same stable content regardless of generation order.
- [ ] Random streams for terrain, landmarks, resources, and decoration are independent.
- [ ] Negative coordinates and exact chunk boundaries map consistently.
- [ ] Duplicate requests cannot create duplicate chunks or landmark instances.
- [ ] Generation is staged and bounded so entering several chunks does not create a large single-frame spike.
- [ ] `Workspace.StreamingEnabled` is tested with the actual content and interaction flow.
- [ ] `StreamingMinRadius`, `StreamingTargetRadius`, and model streaming modes are chosen from observed behavior and current Roblox property documentation.
- [ ] Gameplay remains server-authoritative when a client streams a model out or sends a forged remote request.
- [ ] Near, middle, far, and unloaded representations have defined distance rules and hysteresis.
- [ ] Distant and inactive chunks avoid unnecessary physics, scripts, effects, and replicated detail.
- [ ] Mobile budgets are measured for active chunks, instances, generation time, memory, and frame rate on target devices.
- [ ] Empty-chunk unloading stops timers and connections and releases references without losing required gameplay state.
- [ ] Every landmark has a stable owner or ID, a complete footprint, and boundary-safe placement rules.
- [ ] Landmark interactions use suitable collision proxies and server validation.
- [ ] DataStores contain compact persistent state, handle throttling and failure, and remain well below the 4 MB per-key limit.
- [ ] Player-authored displayed text is filtered with `TextService`, and filter failures do not reveal unfiltered text.
- [ ] `HttpService` is used only for a justified integration, with enabled settings, validation, and failure handling.
- [ ] The world has been tested with multiple players, fast boundary crossings, server restart, missing persistence responses, and the minimum supported mobile device.