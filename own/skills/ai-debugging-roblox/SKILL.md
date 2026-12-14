---
name: ai-debugging-roblox
description: Debug Roblox games by turning errors, logs, screenshots, and device observations into minimal reproductions, targeted instrumentation, and verified fixes. Use when an AI assistant needs to investigate a Studio or published experience failure without guessing about execution context, replication, services, or hardware.
---

## When to Use

Use this skill when a Roblox experience throws an error, behaves differently between client and server, loses saved progress, displays broken UI, or performs poorly on a real device. It also applies when the only initial evidence is a screenshot, a player report, an intermittent failure, or an AI-generated patch that has not been verified.

The goal is a defensible chain: reproduce the symptom, identify the failing boundary, collect evidence, make a focused change, and confirm the result in the environment that originally failed. A successful investigation explains both why the original behavior occurred and why the fix addresses it.

An assistant with repository access should inspect relevant scripts and configuration before proposing changes. An assistant without Studio, runtime logs, or a connected device should provide precise collection instructions and label runtime conclusions as unverified. Never claim to have run Studio, joined a server, inspected a screenshot, or tested a phone unless that actually happened.

## Core Principles

- **Separate observations from hypotheses.** “The client logged a request, but the server handler produced no entry” is evidence. “Roblox dropped the event” is a hypothesis. Track what each observation rules out and what remains possible.
- **Keep execution context attached to evidence.** Identify server versus client, player, script path, build, place, and test mode. A server Script, a LocalScript, and a required ModuleScript can execute with different visibility and permissions. Inspect `Script.RunContext` when relevant; folder placement alone does not explain every execution arrangement.
- **Reproduce before broad refactoring.** Reduce the failure to the smallest useful scene and script set. Preserve the trigger, timing, player count, network conditions, and streaming conditions that make it fail.
- **Instrument boundaries instead of adding guesses.** Record inputs, lifecycle transitions, validation decisions, service outcomes, and durations. Add evidence where the next hypothesis can be distinguished, rather than printing every frame or rewriting unrelated systems.
- **Respect server authority.** Client logs are diagnostic evidence, not proof that an action was legitimate. The server must validate remote arguments, ownership, proximity, cooldowns, and any economic consequences.
- **Define success before changing code.** State the expected observable result and the regression checks. “No red errors” is insufficient when a purchase silently fails, a save is skipped, or another player sees the wrong state.
- **Protect player data and development credentials.** Share bounded, redacted evidence. Remove cookies, authorization headers, webhook URLs, secrets, private endpoints, and unnecessary player identifiers. Keep a consistent pseudonym when correlating one player across logs.

## Workflow

1. **Create an incident record with an observable contract.**

   Record expected behavior, actual behavior, exact reproduction steps, frequency, and first known affected build. Include whether the experience is published, the place involved in a multi-place experience, and whether the failure occurs in Studio, the Roblox client, or both.

   Capture the relevant environment: Studio version when available, device model, operating system, input method, graphics setting, orientation, player count, and whether `Workspace.StreamingEnabled` is enabled. Record a build identifier maintained by the project so client and server evidence can be associated with the same release.

   Replace vague reports with measurable statements. For example: “On a physical Android phone, after walking away from the chest and returning, tapping Open changes the button label but grants no item. It happens in four of five attempts; desktop mouse interaction succeeds.” This identifies a trigger, a platform, and separate UI and gameplay outcomes.

   Define acceptance immediately: one valid interaction grants exactly one item, the server and both clients agree, invalid requests grant nothing, and the interaction remains usable after streaming transitions.

2. **Collect a small, complete evidence package.**

   Copy error text from Studio Output or the Developer Console instead of relying on a photograph of red text. Include the entire traceback, script path, line number, nearby warnings, and a short window of logs before and after the failure. Keep chronological order and distinguish server output from each client's output.

   Include the relevant function, its caller, event connections, and configuration. For ModuleScripts, show where they are required and which side requires them. Include the Explorer hierarchy when names or placement affect lookup. Check that line numbers correspond to the supplied build; a traceback from yesterday's published version cannot locate today's edited source reliably.

   For screenshots, state what the image demonstrates: a clipped button, unexpected Explorer placement, an instance property, or a profiler spike. Include enough surrounding UI to reveal scale, screen edges, and safe areas. Preserve the original image when possible. For touch issues, add viewport dimensions and whether the keyboard or device cutout changes the layout.

   A screenshot cannot establish event delivery, server authority, persistence success, or timing order. Pair it with logs. For intermittent behavior, a short recording with visible actions and matching timestamps is often more useful than several disconnected screenshots.

   Do not paste an entire project into a prompt. Start with the smallest coherent evidence bundle, then request additional files only when the investigation identifies a dependency.

3. **Classify the failure before selecting tools.**

   Use an initial taxonomy and revise it as evidence improves:

   | Category | Typical evidence | First investigation |
   | --- | --- | --- |
   | Parse or type issue | Script fails to compile; analyzer reports incompatible types | Inspect the exact source and type assumptions; distinguish warnings from runtime failures |
   | Runtime exception | Traceback, nil indexing, invalid argument | Inspect the failing expression and the origin of each value |
   | Execution or lifecycle | No handler entry, duplicate callbacks, stale references after respawn | Check script execution, connections, initialization, and cleanup |
   | Replication or streaming | Server sees an instance that a client lacks | Compare instance visibility and arrival on each side |
   | Remote protocol or validation | Request sent but rejected, malformed payload, inconsistent ownership | Trace send, receive, validation, mutation, and acknowledgement |
   | Service or persistence | Throttling, failed HTTP call, save error, filtered-text failure | Capture protected-call results, budgets, response status, and retry behavior |
   | Presentation or input | Cropped UI, touch-only failure, missing text | Inspect GUI geometry, input paths, text measurement, and filtering |
   | Performance | Frame spikes, growing memory, delayed interaction | Measure CPU, rendering, allocations, network, and device behavior |

   Multiple categories may coexist. A missing streamed instance can cause a runtime exception, while repeated retries can turn a service fault into a performance problem. Investigate the earliest demonstrated failure in the chain.

4. **Build a minimal reproduction that preserves the trigger.**

   Work in a separate test place, branch, or copy. Preserve evidence before editing. Remove unrelated UI, assets, monetization, and persistence until the symptom either disappears or becomes reproducible with a small setup.

   For an interaction failure, a useful fixture might contain one anchored Part in `Workspace`, one `RemoteEvent` in `ReplicatedStorage`, one server Script in `ServerScriptService`, and one LocalScript in `StarterPlayerScripts`. Keep any required streaming distance, movement route, and player interaction. Replace a production inventory service with a server-side counter only if the failure still occurs.

   Write deterministic instructions: start a server with two clients, move one player away until the target leaves that client's streamed view, return, interact once, and compare both clients with the server. Specify which player performs each action. Studio's multi-client testing exposes assumptions that solo testing can hide.

   Reintroduce removed components one at a time. If removing persistence eliminates the bug, investigate that boundary; do not conclude that a simplified counter proves the complete inventory system is correct. For timing-sensitive faults, record attempts and failures rather than declaring success after one run.

5. **Add bounded instrumentation at causal boundaries.**

   Assign a correlation identifier to an interaction and carry it through the relevant logs. `HttpService:GenerateGUID(false)` can generate a diagnostic identifier without making an HTTP request. A client-generated identifier remains untrusted input: validate its type and length, and never use it to authorize a reward or suppress legitimate transactions.

   Log request creation, server receipt, each validation outcome, state mutation, acknowledgement, and client presentation. Include a stable entity identifier when an Instance may disappear or be replaced. Use reason codes such as `too_far`, `cooldown`, or `missing_character`, rather than a single unexplained `false`.

   A small helper can standardize local diagnostic output:

   ```lua
   local RunService = game:GetService("RunService")
   local side = RunService:IsServer() and "server" or "client"

   local function trace(id: string, phase: string, detail: string?)
       print(string.format(
           "[interaction][%s][%s][%.3f] %s %s",
           side,
           id,
           os.clock(),
           phase,
           detail or ""
       ))
   end
   ```

   Call this with bounded diagnostic values, not entire payloads or player data. `os.clock()` is useful for elapsed time within the same process. Do not subtract a client's value from a server's value to calculate network latency. Use a measured round trip, or use `Workspace:GetServerTimeNow()` when a shared time reference is appropriate, while accounting for synchronization uncertainty.

   Record durations around suspected slow operations. For CPU investigation, use `debug.profilebegin()` and `debug.profileend()` around synchronous work and inspect the MicroProfiler. Avoid placing yields inside a profiling region. Use Script Profiler and Developer Console measurements to identify expensive scripts before optimizing.

   Cap log volume, sample frequent events, and remove or disable temporary traces after verification. Printing on every `RunService.Heartbeat` can distort the timing and performance being measured.

6. **Inspect Roblox-specific boundaries with explicit hypotheses.**

   **Client/server messaging:** `RemoteEvent:FireServer()` sends from a client; `OnServerEvent` receives the sending `Player` as its first argument. An omitted player parameter can shift every application argument and produce misleading errors. Check that both sides refer to the same replicated remote and agree on payload structure.

   Do not assume client-created Instances exist on the server. Instance arguments can be unavailable to the receiver when they are not replicated or visible there. Send validated identifiers where appropriate and resolve authoritative state on the server. Never accept a client-supplied price, reward amount, or damage result as authoritative.

   Reliable delivery does not prove application completion. A remote handler can error, reject validation, or run after the client has replaced its UI. Add application acknowledgements when the interaction requires them. Protect state changes from duplicate requests and enforce server-side rate limits. `UnreliableRemoteEvent` permits loss and reordering and has a documented 1,000-byte payload limit; use it for disposable updates, not durable inventory operations. Check current Roblox documentation before relying on transport limits.

   **Lifecycle and streaming:** With `Workspace.StreamingEnabled`, distant Workspace content may be absent or later removed from a client's view. `WaitForChild()` does not force an object to stream in. Use a finite timeout when appropriate, handle the nil result, and define how the feature recovers when the object becomes available.

   Inspect `Player.CharacterAdded`, character replacement, and GUI replacement on respawn. A cached character, Humanoid, or button reference can become stale. Disconnect obsolete connections and avoid attaching a second handler every time a menu opens. Test both initial spawn and respawn.

   **Persistence:** Wrap yielding DataStore operations in `pcall`, record failures, and distinguish transport success from an application-level save decision. `UpdateAsync()` callbacks cannot yield and can execute repeatedly when conflicts occur. Keep callbacks free of external side effects such as granting currency or firing remotes.

   DataStore values have a documented maximum size of 4,194,304 bytes per key. Measure serialized data with `HttpService:JSONEncode()` as a useful estimate and leave headroom for encoding and metadata requirements. Do not treat a near-limit estimate as proof that a write will succeed.

   Request budgets vary with service rules and server conditions. Inspect `DataStoreService:GetRequestBudgetForRequestType()` for the relevant request type; its result is an observation, not a reservation. Avoid saves in frame loops. Use bounded retries with backoff and jitter for appropriate transient failures, and prevent concurrent retries from overwriting newer state. Log save version and outcome without dumping the document.

   Studio access to API services can touch the same stores as a live experience. Use a separate test experience or explicit test store names. Test normal saves, reconnects, conflicting updates, and shutdown handling through `game:BindToClose()`. A shutdown callback provides a limited opportunity to save; it does not guarantee persistence during every failure.

   **Text and HTTP services:** For custom user-authored text, call `TextService:FilterStringAsync()` from the server with the author's UserId and obtain the appropriate result for its audience, such as `GetNonChatStringForBroadcastAsync()` for a shared sign. Protect both filtering and result retrieval against errors. Never fall back to displaying the unfiltered input. Use `TextChatService` for supported chat workflows rather than replacing its filtering with an improvised pipeline.

   Separate filtering from layout. Use `TextService:GetTextBoundsAsync()` with `GetTextBoundsParams` when measuring supported text layouts, and inspect font, available width, wrapping, `TextScaled`, and constraints. A screenshot of clipped text cannot identify whether the source string, filter result, or GUI geometry caused it.

   For `HttpService:RequestAsync()`, distinguish a thrown request error from a returned response with `Success == false`; record the status code and a redacted response summary. Standard external HTTP requests have a documented limit of 500 requests per minute per game server. Check current exceptions and endpoint-specific limits, and investigate HTTP settings, authentication, timeouts, and response format before adding retries.

7. **Ask the AI for a ranked diagnosis and a discriminating experiment.**

   Supply the incident record, minimal reproduction, relevant source, and correlated evidence. Require the assistant to identify observed facts, missing information, and a short ranked hypothesis list. Each hypothesis should predict an observation and propose the cheapest useful check.

   For example: “The server received and accepted the request, but the client never logged acknowledgement handling” narrows the investigation toward the return path, listener lifecycle, or client presentation. It does not justify replacing persistence code.

   Ask the assistant to cite actual script paths and evidence when available. If an API name, limit, or execution rule is uncertain, check official Roblox documentation before building a patch around it. Do not invent measurements or fill missing logs with plausible events.

   Implement the smallest change that addresses the demonstrated cause. Explain any new timeout, retry, cache, or connection lifecycle. Replace a magic wait with the actual readiness condition; increasing `task.wait()` can hide a race without establishing correctness.

8. **Verify the fix across the failing path and nearby regressions.**

   Repeat the original reproduction on the patched build and retain comparable evidence. Confirm gameplay state on the server and on another client, not just a changed button label. Test repeated input, respawn, player departure during an operation, invalid arguments, and duplicate requests when those paths affect the change.

   Use Studio multi-client testing for authority and replication. Use available network emulation to examine delay and loss where supported. Then publish to a controlled test environment and test with the actual Roblox client on a physical device matching the affected class. Device emulation in Studio helps inspect layout; it does not reproduce mobile CPU, GPU, memory pressure, thermal behavior, or operating-system interruptions.

   For mobile performance, define a target tied to representative hardware. A 60 FPS target allows about 16.7 ms per frame; 30 FPS allows about 33.3 ms. These are frame-time budgets, not universal Roblox guarantees. Measure sustained behavior as well as a brief cold run. Compare the same route, graphics setting, camera view, and interaction density before and after the change.

   Record frame-time spikes, client memory trend, network traffic, and server timing where relevant. There is no single safe memory budget for every phone. Set project budgets from measurements on supported devices, and check whether memory returns toward baseline after repeated respawns, menu use, or streamed-area transitions.

   Check touch targets, orientation changes, safe areas, on-screen keyboard behavior, and reconnect or foreground recovery when relevant. Report attempts and outcomes: “20 interactions passed on this phone and build” is evidence with a defined scope; “fixed on mobile” overstates it.

   Finish with the root cause, changed files, verification results, remaining limitations, and cleanup of temporary instrumentation. If physical-device testing is unavailable, explicitly leave that acceptance item open and provide exact steps for the human tester.

## Prompt Templates

Copy a template into the AI conversation and attach the evidence it requests. Remove secrets before sharing logs or screenshots.

```text
Investigate this Roblox failure using the attached incident notes, source,
logs, and screenshots. Start by checking whether the evidence identifies the
build, client/server context, script paths, and exact reproduction steps.

Summarize observed facts separately from hypotheses. Classify the failure
and rank up to three plausible causes. For each cause, state the observation
that would support or falsify it and the smallest experiment needed.

Trace the relevant path from input through remote delivery, server
validation, state change, acknowledgement, and UI update. Identify which
boundaries are actually evidenced. Do not infer server success from a client
animation or infer event loss from a missing UI update.

Inspect the supplied code before proposing a patch. If evidence is missing,
request a specific log window, function, property, or test result. Propose
bounded instrumentation with correlation IDs and clear insertion points.
Do not invent runtime results, APIs, limits, or screenshot details.

Produce a minimal reproduction and a focused next step. Preserve server
validation and protect production DataStores while testing.
```

```text
Review and verify the proposed Roblox debugging fix using the attached
original reproduction, patch, and before/after evidence.

Explain the root cause and connect each meaningful change to evidence.
Check remote argument validation, duplicate handling, lifecycle cleanup,
streaming assumptions, and service error handling where relevant. Flag any
new magic waits, swallowed errors, unbounded retries, or weakened authority.

Create an executable verification plan covering the original failure,
Studio testing with two clients, and a published controlled test on a
physical device from the affected platform. State exact actions and expected
server state, client state, and diagnostic observations.

For performance changes, compare the same scenario and hardware using
frame times, memory trends, and relevant profiler evidence. Distinguish
measured results from targets. For persistence changes, verify the loaded
result after reconnecting rather than treating a save-attempt log as proof.

Report what passed, what failed, and what remains untested. Do not mark
physical-device verification complete from Studio emulation alone. Include
cleanup instructions for temporary logs and a concise acceptance checklist.
```

## Pitfalls

- **Fixing the traceback's last line without tracing the value.** A nil access may originate from a missing streamed object, respawned character, incorrect remote signature, or failed initialization. A nil guard can suppress the error while leaving the feature broken.
- **Adding infinite waits.** `WaitForChild()` without a timeout can leave a task waiting indefinitely when the object never appears. A timeout also needs a recovery path; logging and permanently disabling the feature is often insufficient.
- **Testing only one player in Studio.** Solo success can hide ownership errors, shared module assumptions, cross-player UI updates, and server code that trusts client-created state.
- **Using `RemoteFunction` as an automatic reliability fix.** Calls yield while awaiting a response. In particular, server calls through `InvokeClient()` depend on client behavior and can fail or remain unresolved. Do not place essential server progress behind an untrusted client's reply.
- **Mistaking `pcall` for success.** A protected function can return a business failure, an HTTP error response, or a canceled update without throwing. Inspect its returned values and the resulting state.
- **Retrying everything immediately.** Retries can amplify throttling and duplicate non-idempotent effects. Classify failures, cap attempts, and ensure replay cannot award the same reward twice.
- **Ignoring instance lifetime.** A valid reference at menu creation may be obsolete after respawn or streaming. Repeated event connections can make one tap execute multiple handlers.
- **Treating server changes as instantly visible.** Replication and application initialization have timing boundaries. Verify observable readiness rather than relying on an arbitrary delay or assumed cross-system arrival order.
- **Optimizing from FPS alone.** A higher average can conceal severe spikes. Device heat, graphics settings, asset loading, and verbose logging can invalidate comparisons.
- **Shipping diagnostic exposure.** Detailed client-visible rejection messages or logs can reveal internal state. Keep useful diagnostics bounded and retain sensitive details on the appropriate side.

## Acceptance Checklist

- [ ] Expected and actual behavior are observable and specific.
- [ ] Build, place, execution context, platform, and reproduction steps are recorded.
- [ ] Error text includes its traceback and matches the supplied source version.
- [ ] Screenshots and recordings have contextual notes and supporting logs.
- [ ] A minimal reproduction preserves the actual trigger.
- [ ] Facts, hypotheses, and untested assumptions are distinguished.
- [ ] Instrumentation identifies the failing boundary without excessive output.
- [ ] The patch addresses an evidenced cause and preserves server authority.
- [ ] Relevant lifecycle, streaming, service, and duplicate-request paths are checked.
- [ ] The original reproduction passes with recorded attempts and outcomes.
- [ ] Server state and other clients agree where multiplayer behavior matters.
- [ ] Persistence is verified by reading the result after reconnecting when applicable.
- [ ] Physical-device testing is completed or explicitly recorded as outstanding.
- [ ] Performance claims include hardware, scenario, settings, and measurements.
- [ ] Temporary diagnostics are removed or bounded, and shared evidence is redacted.
- [ ] The final report states the root cause, changes, validation, and remaining limitations.
