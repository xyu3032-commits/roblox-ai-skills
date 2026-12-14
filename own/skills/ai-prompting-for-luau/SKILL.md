---
name: ai-prompting-for-luau
description: Teach users to write precise specifications and prompts that guide AI assistants toward correct, secure, idiomatic Roblox Luau code. Use when planning a Roblox feature, asking an assistant to create or change scripts, or reviewing and iterating on AI-generated code.
---

## When to Use

Use this skill when you are preparing a request for an AI assistant to write, modify, debug, or review Roblox Luau code. It applies to small changes, such as a `ProximityPrompt` interaction, and larger features, such as persistent inventory, round management, or client-server combat.

Use it before asking for code when:

- The feature crosses the client-server boundary.
- It reads or writes persistent player data.
- It uses Roblox services, remote communication, user-generated text, or external HTTP requests.
- It must work with streaming, character respawns, multiple players, or mobile input.
- Several scripts or instances must cooperate, and the assistant cannot infer their locations or responsibilities.
- A prior answer compiles but behaves incorrectly, has exploitable trust assumptions, or does not fit the project.

A prompt is part of the engineering work. It should give the assistant enough project context to make sound decisions, define constraints that prevent unsafe or incompatible implementations, and specify observable outcomes that can be checked in Studio or by reviewing the code.

## Core Principles

### Describe behavior before implementation

Explain what a player, server, or other system should observe. Avoid asking only for a named script or API call. “Create a server-authoritative purchase flow that checks the player’s currency, deducts it once, and grants the selected item” gives the assistant a behavior to implement. “Add a purchase RemoteEvent” names a mechanism but leaves security and correctness unspecified.

Describe the normal path and relevant edge cases. For a purchase, say what happens when the player cannot afford the item, the item identifier is invalid, the request is repeated, or the player disconnects. For a round system, describe how ties, late joiners, and character deaths affect the round.

### Supply project facts, not guesses

Give concrete facts about the project:

- Where the relevant scripts and instances live, such as `ServerScriptService`, `ReplicatedStorage`, `StarterPlayerScripts`, or a named `ScreenGui`.
- Which scripts or modules already exist and what they own.
- Whether `Workspace.StreamingEnabled` is enabled.
- Whether the experience uses R6, R15, custom rigs, or multiple avatar types.
- How player data is structured and which system owns it.
- Existing remote names, module APIs, attributes, tags, and naming conventions.
- Whether the change should replace existing code or integrate with it.
- Which Studio settings, packages, or experience features are relevant.

Distinguish verified facts from assumptions. If the assistant cannot inspect the place file or source tree, say so. Provide the relevant code, hierarchy, and configuration rather than expecting the assistant to infer them. Do not include secrets, private API keys, authentication tokens, or real player data.

### Make authority explicit

For every value that affects shared or valuable game state, state which side is authoritative. The server should validate and decide outcomes such as currency changes, item grants, damage, round results, and persistent data. A client can request an action and display predicted or replicated results, but client-provided values are not proof that the action is allowed.

Specify which data the client may send. Prefer a narrow request such as “purchase item `HealthPotion`” over a client-supplied price, reward amount, target balance, or success flag. Ask the assistant to validate types, ranges, permissions, ownership, distance, cooldowns, and current state on the server before applying changes. Never rely on a `LocalScript` check to secure an action.

### Name constraints that matter

State requirements the assistant can check against the result:

- Required script locations and whether each script is a `Script`, `LocalScript`, or `ModuleScript`.
- Allowed services and APIs.
- Whether existing public interfaces, instance names, or save formats must remain compatible.
- Whether the feature must support respawns, reconnects, streaming, and multiple simultaneous players.
- Performance expectations, such as avoiding per-frame work or unbounded loops.
- Required error handling, cleanup, logging, and user feedback.
- Whether the assistant should provide a complete replacement file, a patch, or a list of edits.

If a requirement is flexible, label it as a preference. If it is mandatory, use clear language such as “must” and describe how to verify it.

### Ask for idiomatic Luau

Ask for Luau that fits Roblox’s runtime and the project’s style. Depending on the project, this may include `--!strict`, type annotations, clear module boundaries, `local` declarations, and descriptive names. Do not demand strict typing if the project uses an incompatible style without explaining that the change must preserve compatibility.

Prefer event-driven work over polling. Use `Players.PlayerAdded`, `Players.PlayerRemoving`, `Instance:GetAttributeChangedSignal()`, `RunService` events only when needed, and cleanup patterns such as `RBXScriptConnection:Disconnect()`. Avoid busy loops, unbounded task creation, unnecessary `Heartbeat` connections, and repeated calls to `WaitForChild()` inside hot paths.

Ask the assistant to explain any non-obvious tradeoff, but keep the code itself focused. A good answer should identify files and responsibilities, provide code that fits the stated hierarchy, and mention required Studio setup. It should not invent services, methods, instance names, or modules.

### Define observable acceptance criteria

Acceptance criteria should describe outcomes rather than implementation preferences alone. “The server rejects an unaffordable purchase and leaves the balance unchanged” is testable. “Use clean code” is not.

Include success cases, rejection cases, lifecycle cases, and security cases where they apply. For example:

- A valid purchase grants exactly one item and deducts the configured price once.
- A malformed or unauthorized request changes no server state.
- A player who respawns can continue using the feature.
- A missing optional object produces a controlled failure rather than an infinite yield.
- Two players acting at once do not overwrite each other’s data.

Criteria help both the assistant and the human reviewer determine whether the result is complete.

### Treat iteration as part of the specification

Do not ask the assistant to guess at errors it cannot see. When a result fails, provide the exact output from the Output window, the relevant code, reproduction steps, and expected versus actual behavior. Ask for the smallest change that fixes the cause while preserving stated constraints.

If a feature has several independent unknowns, settle the architecture and data contract before asking for all implementation details at once. Review the proposed trust boundary, data flow, and file placement early; these are more expensive to change after code has spread across scripts.

## Workflow (numbered steps, concrete and actionable)

1. **State the player-facing goal.** Describe what the player does, what they see, and what should happen. Include the expected result of invalid, repeated, or interrupted actions. Keep implementation choices separate unless a particular architecture is required by the project.

2. **List the relevant project structure.** Name script classes and locations, existing modules, remotes, UI objects, attributes, tags, and data stores involved. Paste only the code that is needed to understand current behavior. Say whether the assistant may reorganize files or must preserve the current structure.

3. **Map the data flow.** Write down where an action starts, which side validates it, which side changes state, and how the result reaches the player. For example: “The client sends an item ID through `PurchaseItem`; the server validates the ID and balance, updates the server-owned inventory, then sends the outcome to the requesting client.” Ask the assistant to identify any trust-boundary ambiguity before coding.

4. **Set platform and lifecycle requirements.** Include respawn behavior, late joining, disconnect handling, `StreamingEnabled`, mobile input, controller support, and rig assumptions when relevant. If the feature depends on objects that may not be streamed to a client, state how the client should discover or request access to them. Do not assume every client has every `Workspace` instance loaded.

5. **Define technical constraints.** Specify script types and locations, Luau typing expectations, existing APIs to preserve, permitted services, and performance limits. Tell the assistant whether it may add a `RemoteEvent`, `RemoteFunction`, `ModuleScript`, or attributes, and where each should be created. Ask it to state any manual Studio setup.

6. **Set security and failure requirements.** Identify valuable state and require server-side validation. Ask for checks on argument types and sizes, allowed values, player state, distance when relevant, rate or cooldown limits, and duplicate requests. Define what happens on DataStore errors, missing instances, invalid configuration, and player departure. Require that failure does not grant value or corrupt saved state.

7. **Write acceptance criteria before requesting implementation.** Include at least one normal success path and relevant rejection and lifecycle paths. Make each criterion observable in code review, a Studio test, or a defined test scenario. If you cannot state how to verify a requirement, make it more concrete.

8. **Ask for a scoped deliverable.** Request the exact files or patch, a brief explanation of responsibilities, setup instructions, and a verification plan. Ask the assistant to distinguish verified project facts from assumptions. For a change touching persistent formats or multiple scripts, ask it to outline the data contract and migration impact before writing code.

9. **Review the proposed design before integrating it.** Check the server/client split, remote arguments, state ownership, data-store behavior, and object lifecycle. Look for APIs or instance names that do not exist in your project. Ask for correction before copying code if a design assumption is wrong.

10. **Integrate and verify in Studio.** Use a test server with multiple clients for multiplayer behavior. Test normal play, invalid requests, rapid repeat requests, death and respawn, joining and leaving, and reconnecting when persistence is involved. Use the Output window and relevant profiling tools to find runtime errors or expensive work. Studio tests do not prove production behavior for every platform or throttling condition.

11. **Iterate with evidence.** Report the exact repro steps, expected and actual results, relevant error text, and current code. Ask for a targeted diagnosis and patch. After each fix, rerun the acceptance cases that could be affected, especially security and lifecycle cases.

12. **Review the final change as an owner.** Confirm the code matches the actual hierarchy and project conventions, that every remote is validated by the server, that cleanup is complete, and that no secrets or unnecessary player data are included. Update the prompt or project documentation with any new API contract or save-format decision.

### Roblox-specific constraints to include when relevant

- **Remote communication:** `RemoteEvent` is appropriate for one-way messages; `RemoteFunction` yields while waiting for a response and should not be used as a high-frequency request loop. Remote handlers must validate all client-controlled arguments. A client can fire a remote rapidly, so define server-side cooldown or rate handling for actions that could be expensive or valuable. Do not assume a remote name or hidden UI makes a request secure.
- **Persistent data:** DataStore operations can fail or be throttled. Use `pcall()` around calls such as `DataStore:GetAsync()`, `SetAsync()`, and `UpdateAsync()`, and handle failures without silently replacing valid data with defaults. Prefer `UpdateAsync()` when concurrent updates to the same key must be reconciled. Its callback may run again, so keep the callback free of side effects. A DataStore value is limited to 4 MB; keep saved records compact. Request budgets are dynamic and calls can be throttled, so avoid saving every frame or on every small state change. Save at meaningful points and handle `PlayerRemoving` and `game:BindToClose()` with bounded, deliberate work.
- **Text and user-generated content:** Text shown to other users must be filtered with `TextService`, using an API appropriate to the intended display, such as `TextService:FilterStringAsync()` followed by the relevant filtered result method. Do not display raw user-submitted text to other players. Filtering can fail; define a safe fallback. Do not use filtering as validation for commands, identifiers, or numeric values.
- **HTTP:** `HttpService` requests require HTTP requests to be enabled in experience settings. Keep secrets on the server and never place credentials in a `LocalScript`, replicated module, or remote argument. Validate and constrain data sent to external services, use `pcall()` for request failures, and avoid exposing player data unnecessarily. Roblox documents per-server request limits; do not design around sustained calls without checking current platform limits and handling throttling.
- **Streaming:** With `Workspace.StreamingEnabled`, a client may not have distant or not-yet-streamed `Workspace` instances. Avoid assuming that a client-side `WaitForChild()` on a streamed object will always find it. Put shared definitions in an appropriate replicated container, use streaming-aware behavior, and keep authoritative world checks on the server.
- **Mobile and performance:** Mobile devices vary widely in CPU, memory, and screen size. Ask for touch-friendly controls and UI layouts when relevant. Avoid fixed assumptions about resolution, precise touch targets, or frame rate. Prefer event-driven logic, bounded collections, and profiling in Studio’s MicroProfiler and performance tools over unsupported claims about a universal “safe” part count or script budget.

## Prompt Templates

### Template 1: New server-authoritative feature

```text
Implement a Roblox Luau feature with the behavior and constraints below.

Player-facing behavior:
- [Describe the action, feedback, and expected result.]
- [Describe invalid, repeated, or interrupted actions.]

Project context:
- Relevant hierarchy: [List exact services, folders, scripts, and instance names.]
- Existing code or modules: [Paste relevant code and describe their responsibilities.]
- Existing remotes and data formats: [List names, argument contracts, and save schema.]
- Workspace.StreamingEnabled: [On / Off / Unknown]
- Avatar and input requirements: [R6/R15/custom; keyboard, touch, controller.]

Authority and data flow:
- The client may request: [Narrowly describe the request.]
- The server owns and changes: [List authoritative state.]
- The client receives: [Describe success, rejection, and replicated state.]
- Server validation must include: [Types, allowed values, ownership, distance, cooldown, state.]

Constraints:
- Put each script/module at: [Exact location and script type.]
- Preserve: [Existing APIs, instance names, data schema, style.]
- Use: [For example, --!strict if compatible; named services or patterns.]
- Do not: [Explicitly disallowed APIs, dependencies, or behavior.]
- Handle: [Respawn, disconnect, missing instances, errors, cleanup.]

Acceptance criteria:
1. [Observable success case.]
2. [Invalid request is rejected without changing authoritative state.]
3. [Repeat or concurrent request behaves safely.]
4. [Lifecycle case such as respawn, join, or leave.]
5. [Any persistence, streaming, or mobile case.]

Deliver:
- Provide the complete contents of each new or changed file, clearly labeled by path.
- Explain each file’s responsibility and any required Studio setup.
- State assumptions separately; do not invent project instances or APIs.
- Include a short Studio verification plan covering the acceptance criteria.
```

### Template 2: Debug and repair an existing feature

```text
Diagnose and repair this Roblox Luau issue. Preserve the existing behavior except where the stated bug requires a change.

Expected behavior:
- [What should happen.]

Actual behavior:
- [What happens instead, including exact error text from Output.]

Reproduction:
1. [Exact Studio or in-game steps.]
2. [Player count, character state, timing, or other relevant conditions.]

Project context:
- Script path and type: [Exact path; Script, LocalScript, or ModuleScript.]
- Related scripts, remotes, and instances: [Names and responsibilities.]
- Relevant code: [Paste code with enough context to follow the call path.]
- StreamingEnabled and persistence details, if relevant: [Facts.]
- Changes already tried: [What changed and what happened.]

Constraints:
- Preserve these interfaces: [Remote names, module functions, instance names, save schema.]
- The server must remain authoritative for: [State or decisions.]
- Do not add dependencies or unrelated refactors.
- Handle these failure/lifecycle cases: [List.]

Acceptance criteria:
1. [The original repro now produces the expected result.]
2. [A related invalid or unauthorized case remains safe.]
3. [Respawn, disconnect, or concurrent use still works, if relevant.]

First identify the likely cause from the evidence. Then provide the smallest complete patch, labeled by file path, and explain why it fixes the cause. If more information is required, identify the specific missing evidence instead of guessing.
```

### Template 3: Review a proposed implementation for Roblox risks

```text
Review the following Roblox Luau implementation for correctness, security, lifecycle issues, and fit with this project. Do not rewrite it wholesale unless a defect requires that.

Feature behavior:
- [Describe intended behavior.]

Project facts:
- Script locations and types: [List.]
- Relevant remotes, data stores, modules, and instance hierarchy: [List.]
- StreamingEnabled, avatar types, and target platforms: [Facts.]
- Existing conventions or interfaces to preserve: [List.]

Code:
[Paste the relevant files and label each path.]

Review specifically for:
- Client-controlled values that affect server-owned state.
- Missing validation, permission checks, distance checks, or cooldowns.
- DataStore failures, throttling, concurrent updates, and save compatibility.
- Raw user text, unsafe HTTP usage, or secrets exposed to clients.
- Respawns, disconnects, streaming, missing instances, and leaked connections.
- Unbounded loops, per-frame work, and unnecessary yielding.
- Incorrect Roblox APIs, script placement, or assumptions about replication.

Return:
1. Findings ordered by severity, with file and code location.
2. A minimal patch for confirmed defects.
3. Acceptance tests I can run in Studio.
4. Any assumptions that cannot be verified from the supplied context.
```

## Pitfalls

- **Requesting client-side authority for valuable actions.** A `LocalScript` can be modified or bypassed. If a client sends `price = 0`, `damage = 1000`, or `isAdmin = true`, the server must not accept that value as proof. Send an intent or identifier; have the server look up the trusted value and validate the current state.
- **Treating an obscure remote as secure.** A `RemoteEvent` in `ReplicatedStorage` is available to clients. Renaming it or hiding the button does not stop a client from invoking it. Specify server checks for every request and protect expensive actions from rapid repetition.
- **Using `RemoteFunction` for continuous updates.** Invocations yield while waiting for a response and can stall the caller. For frequent state updates, use appropriate events or replicated state; for one-way requests, consider `RemoteEvent` with a separate result event or server-owned replicated state.
- **Trusting a successful Studio test as proof of exploit resistance.** Normal UI use only exercises the intended client path. Test malformed arguments, unexpected identifiers, repeated calls, wrong player state, and unauthorized targets. Server validation should make these requests harmless.
- **Saving defaults after a load failure.** If `GetAsync()` fails and code treats the player as having no data, a later save can overwrite existing progress. Keep load success distinct from a valid empty profile, and do not save uninitialized defaults as though they were authoritative data.
- **Using `SetAsync()` for contested state without a concurrency plan.** Multiple servers or overlapping operations can overwrite each other. If updates to one key must be reconciled, use `UpdateAsync()` with a pure, repeatable transform and define what happens when the data shape is old or malformed.
- **Doing side effects inside an `UpdateAsync()` callback.** The callback may be invoked more than once. Do not grant an item, send a remote, or trigger another irreversible action from inside it. Calculate the value returned by the callback and perform follow-up behavior only after the operation succeeds.
- **Saving too often or relying on one final save.** Per-frame or per-action saves can exhaust request budgets and throttle. A single save only on leave can lose recent progress if the server shuts down unexpectedly. Ask for deliberate save points, safe error handling, and bounded shutdown behavior; verify current DataStore limits rather than hardcoding a guessed budget.
- **Assuming every instance is present on every client.** Replication timing and `StreamingEnabled` affect what a client can see. An indefinite `WaitForChild()` can hang when the expected object is missing or not replicated. Specify where the object is created, whether it is expected to stream, and the fallback behavior.
- **Displaying raw user text.** Chat-like text, signs, names, and custom labels may be visible to other users. Require `TextService` filtering for the relevant audience and a safe fallback if filtering fails. Never assume that checking length or removing punctuation filters content.
- **Putting HTTP credentials in replicated code.** Anything replicated to a client can be inspected. Keep secrets server-side, limit what is sent externally, and state the HTTP setting and failure behavior. Do not ask the assistant to print tokens or secret values in logs.
- **Inventing hierarchy and APIs to fill context gaps.** AI output may contain a plausible `ReplicatedStorage.Remotes.PurchaseItem` path even when the project has no such folder. Provide the actual hierarchy or explicitly authorize creating named instances, with their locations and script responsibilities.
- **Writing brittle character code.** `Character`, `Humanoid`, and `HumanoidRootPart` may be missing during spawn, death, or respawn. Describe lifecycle expectations and require safe handling of character replacement. Avoid caching a character reference forever.
- **Using physics ownership without considering authority.** Client network ownership can affect how physics is simulated. For gameplay-critical movement or hit outcomes, explain which results the server must verify instead of trusting a client’s reported position or hit.
- **Making UI that assumes desktop input.** Mouse-only controls, fixed pixel layouts, and tiny touch targets can fail on phones and tablets. Include mobile and controller requirements when the feature is player-facing.
- **Claiming a universal performance budget.** Roblox performance depends on device, scene, replication, and workload. Avoid prompts that demand an unsupported fixed number of parts or scripts. Ask for bounded work, event-driven logic, and measurement in representative conditions.
- **Combining a large feature request with vague acceptance criteria.** A broad prompt can produce many files while missing a key edge case. Define behavior and state ownership first, then split work by a stable contract if needed. Review interfaces before asking for dependent implementation.
- **Asking for a “complete script” without its insertion point.** Code may use the wrong script class, run on the wrong side, or expect an instance that does not exist. Always specify path, script type, dependencies, and whether the code replaces or extends an existing file.
- **Pasting private or unnecessary data.** Include representative schemas and sanitized examples, not live credentials, private keys, or real personal information. The assistant needs the shape and constraints of the data, not secret values.

## Acceptance Checklist

- [ ] The prompt states the player-facing behavior and expected results for relevant failure cases.
- [ ] It identifies the actual script paths, script types, instances, modules, remotes, and data formats involved.
- [ ] It distinguishes known project facts from assumptions and does not invite invented APIs or hierarchy.
- [ ] It states which side owns each important piece of state.
- [ ] Client requests contain only the information the client is allowed to choose.
- [ ] The server validates types, allowed values, permissions, current state, and distance where relevant.
- [ ] Expensive or valuable remote actions have a defined cooldown or rate-handling policy.
- [ ] DataStore requirements account for failed reads and writes, throttling, concurrency, and save-format compatibility.
- [ ] User-generated text is filtered for its intended audience, with a safe failure path.
- [ ] HTTP requirements keep credentials server-side and account for disabled settings, request failures, and current limits.
- [ ] Streaming, replication timing, missing objects, respawns, and disconnects are addressed where they affect the feature.
- [ ] Mobile or controller support is specified when the feature includes controls or UI.
- [ ] Performance requirements favor bounded, event-driven work and include a way to profile the result.
- [ ] Acceptance criteria cover normal success, invalid requests, repeat or concurrent use, and relevant lifecycle cases.
- [ ] The requested deliverable names files, setup instructions, assumptions, and a practical Studio verification plan.
- [ ] The iteration plan supplies exact errors and reproduction steps, then verifies the fix against the acceptance criteria.