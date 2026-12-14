---
name: ai-multi-agent-workflow
description: Coordinate multiple AI models and human contributors to plan, build, audit, and verify Roblox features in parallel. Use it when a Roblox task is large enough to benefit from specialist agents, external AI-generated code, or explicit build and release gates.
---

## When to Use

Use this workflow when a Roblox feature spans multiple systems, when several AI models or people will contribute, or when generated code must be integrated into a real experience safely. It is especially useful for features involving server and client behavior, persistence, UI, networking, character systems, or a large set of related assets.

Examples include:

- A quest system involving server-authoritative rewards, client UI, and saved progress.
- A multiplayer ability with input handling, animations, RemoteEvents, cooldowns, and effects.
- A shop backed by DataStores, with client previews and server-side purchases.
- A large refactor where one contributor can inventory existing code while another proposes tests or reviews risks.

Do not add agents just to increase activity. For a small, isolated change, one capable implementer plus a focused reviewer is often faster and safer. Use a single source of truth for the task, codebase conventions, and acceptance criteria regardless of how many contributors are involved.

This skill covers the production workflow, not a promise that any particular model, plugin, or automated Studio setup is available. Adapt the steps to the repository and tools actually present. Never claim a build, test, or Studio verification passed unless someone ran it and recorded the result.

## Core Principles

### 1. Assign work by capability, not by model branding

Different models perform differently across planning, Luau implementation, UI reasoning, asset workflows, debugging, and critique. Assign a role based on observed strengths on the current task, not on a name or a general claim that one model is “best at code.”

A useful allocation is:

- **Coordinator or lead:** owns the task brief, architecture, interfaces, integration, and final acceptance decision.
- **Repository investigator:** maps existing scripts, modules, remotes, data formats, project conventions, and likely affected files. It reports evidence and gaps without making unrequested edits.
- **Specialist implementers:** produce bounded changes, such as a server module, client UI, migration, or tests. Give each an explicit file or subsystem boundary.
- **Independent reviewer:** checks security, Roblox API correctness, failure paths, and compatibility. It should not simply restate the implementation plan.
- **Test or documentation contributor:** supplies test scenarios, manual Studio steps, or user-facing documentation against the agreed contract.

A model that writes attractive code but invents APIs should not be trusted as an implementation authority. A model that is strong at review may be more valuable as an adversarial auditor than as a second coder.

### 2. Establish one contract before parallel implementation

Parallel work is only safe when contributors agree on the interfaces they are implementing. Before assigning code, specify:

- What behavior players and operators should observe.
- Which scripts run on the server, client, or both.
- The owner and location of each module or asset.
- Remote names, directions, argument types, validation, and expected responses.
- DataStore keys, schema, migration behavior, and failure policy, if persistence is involved.
- Error, retry, reconnect, and cleanup behavior.
- Acceptance tests and explicit out-of-scope work.

Use actual repository paths and existing conventions where known. If a detail is unknown, mark it as a question to investigate rather than silently inventing it. The lead resolves conflicts and updates the contract before implementers proceed.

### 3. Keep the server authoritative

The client is untrusted, including clients running the official Roblox client. A client may request an action, but the server decides whether it is valid and applies consequential state changes.

For every client-to-server `RemoteEvent` or `RemoteFunction`, validate the player, types, bounds, permissions, current game state, and rate of requests on the server. Do not accept client-reported currency, damage, inventory, ownership, cooldown completion, or target legitimacy as facts. Avoid yielding inside validation paths in ways that allow state to change between checking and acting.

Remote names are not secrets, and hiding a LocalScript does not secure a feature. Prefer `RemoteEvent` for asynchronous messages. Use `RemoteFunction` only when a request/response interaction is necessary, and design for errors or yielding rather than assuming every invocation returns promptly. Roblox does not provide a single safe application-level request rate for every game design: impose and test your own rate limits instead of relying on undocumented throttling behavior.

### 4. Preserve project conventions and minimize merge risk

Inspect the repository before editing. Identify whether it uses Studio-managed instances, Rojo, Wally, a custom build process, or another structure. Do not convert the project architecture as part of an unrelated feature.

Assign different files or clearly separated modules to parallel implementers. Avoid having two agents edit the same place file or shared module simultaneously. If shared-file edits are unavoidable, have one owner integrate contributions sequentially. Require contributors to report changed paths, assumptions, and any untested behavior.

Treat generated output as a proposal until reviewed. A polished explanation, type annotation, or passing local syntax check does not establish correct runtime behavior in Roblox.

### 5. Separate production from verification

A feature is not complete because code was generated, merged, or made to look plausible. Verification should be staged:

1. **Contract gate:** implementation matches agreed behavior and ownership boundaries.
2. **Static gate:** changed files parse, types are reasonable, and project-specific checks pass.
3. **Roblox behavior gate:** play tests cover server/client interaction, replication, and relevant Studio behavior.
4. **Failure and security gate:** invalid requests, unavailable services, rejoining, and edge cases are handled.
5. **Performance and release gate:** representative device and network conditions are checked before shipping.

Record what was run, where, and what remains unverified. If Studio or a required service is unavailable, describe that limitation and provide reproducible manual steps; do not label the gate passed.

### 6. Treat platform limits as design inputs, not trivia

Roblox limits and runtime behavior can change, and some budgets are dynamic. Check current Creator documentation for limits that affect the feature. In particular:

- DataStore request budgets vary by request type and server activity. Use `DataStoreService:GetRequestBudgetForRequestType()` where appropriate, batch work, and avoid one request per frame or per small state change.
- DataStore values have a maximum serialized size (commonly documented as 4 MB per key); keep records compact and validate schema changes. Use `UpdateAsync()` for updates that must account for concurrent writes, and make its transform function safe to run more than once.
- Do not assume RemoteEvent payload size or request-rate behavior is a substitute for application-level validation and throttling.
- `StreamingEnabled` means a client may not have every Workspace instance available at once. Client code must handle missing or not-yet-streamed objects.
- Text shown to other users must follow Roblox text-filtering requirements. Use `TextService:FilterStringAsync()` and the appropriate result method for the display context; do not broadcast raw user-entered text.
- Mobile performance has no single universal part, triangle, draw-call, or memory budget that guarantees success. Profile on representative low-end devices and optimize based on measured frame time, memory, and network behavior.

## Workflow

1. **Turn the request into a bounded production brief.**  
   Write a short brief containing the player-facing goal, acceptance criteria, constraints, affected systems, and non-goals. Include the target experience and platform assumptions when known. Ask for missing details that change architecture or safety, such as whether progress must persist, whether text is user-generated, or whether a feature must work with streaming. Do not let multiple agents fill in contradictory product requirements independently.

2. **Inspect the real project before proposing changes.**  
   Read the relevant tree, existing scripts, module boundaries, remotes, project configuration, tests, and documentation. Search for established naming and lifecycle patterns. For Rojo projects, inspect the project mapping and build/test commands; for Studio-only projects, identify the expected instance hierarchy and how changes will be applied. The investigator should return file paths and observations, not guesses. Record unknowns explicitly.

3. **Create a system map and threat boundary.**  
   Draw a compact flow such as `LocalScript input → RemoteEvent → server validation → service/module → replicated result`. Mark which side owns each decision and which data is persisted. For each client-triggered path, list what an exploiter can submit or repeat. For saved data, identify the key, schema, update frequency, and behavior when a read or write fails. For user text, identify where it is displayed and to whom.

4. **Strengthen the prompt in a deliberate chain.**  
   Do not immediately ask a coding model to “build the feature.” Use the following chain:
   - **Clarify:** ask a model or human to enumerate ambiguities, gameplay edge cases, and constraints; do not request implementation yet.
   - **Specify:** turn resolved decisions into a compact contract with paths, ownership, data shapes, remote signatures, and acceptance tests.
   - **Plan:** request a minimal implementation plan and risks; reject unnecessary rewrites and unverified APIs.
   - **Implement:** give each contributor only the contract and bounded assignment needed for its files.
   - **Audit:** have a different model inspect the diff against the contract, Roblox security requirements, and current APIs.
   - **Verify:** run actual checks and update the task record with evidence.

   At every handoff, include the relevant source files or excerpts. Do not assume a model can see repository state that was not supplied to it.

5. **Choose contributors and isolate their work.**  
   Assign tasks by demonstrated strength. For example, let one agent inspect data lifecycle and migration risks, another implement a client UI module, and a third produce adversarial test cases. Keep the server-side authority boundary with one named owner. Each assignment should name allowed files, forbidden scope, dependencies, required output, and how to report uncertainty. Use branches, worktrees, or separate patches where available. Do not ask two agents to independently rewrite the same central module and then merge by intuition.

6. **Define interface contracts before implementation begins.**  
   Specify module names and function signatures where they are already known; otherwise request a proposal and approve it before parallel work depends on it. For remotes, document direction, arguments, return or event behavior, validation, and rate policy. For shared state, specify who mutates it and how clients observe changes. For saved data, define schema and versioning. For a RemoteEvent, for example, document a bounded request such as “client sends an ability identifier and target position; server checks the identifier, character, range, cooldown, and game phase.” The server must derive damage and rewards from server-owned rules.

7. **Run parallel production lines with explicit dependencies.**  
   Good parallel lines produce compatible, independently reviewable artifacts:
   - **Core server line:** server module, validation, state transitions, persistence if required.
   - **Client presentation line:** input, UI, animation/effects, and clean response to server state.
   - **Quality line:** test matrix, edge cases, static checks, and documentation.
   - **Independent audit line:** threat analysis and Roblox API verification against the actual diff.

   A client line can use a temporary interface stub only when the real contract is fixed. Label stubs clearly and remove them before release. The lead should integrate in dependency order: contracts and shared types first, server behavior next, client presentation afterward, tests and documentation alongside. Keep integration changes visible rather than silently editing contributors’ work.

8. **Audit every external AI contribution.**  
   Inspect the diff, not just the summary. Verify that every referenced service, property, event, method, and enum exists in Roblox and is used in the right context. Check whether code assumes a Workspace object is immediately present, whether it waits forever, whether a connection or task is cleaned up, and whether server/client replication is understood. Search for:
   - Client-controlled rewards, damage, inventory, or cooldowns.
   - Unvalidated remote arguments, unbounded tables/strings, or missing rate limits.
   - `DataStoreService` calls in tight loops, unsafe retry loops, and writes that overwrite concurrent state.
   - Raw user text displayed to other users without filtering.
   - `HttpService` requests without `HttpEnabled`, error handling, timeouts or response validation, and secret handling.
   - Unnecessary `WaitForChild()` calls with no timeout in startup-critical paths, stale object references, and assumptions that streamed instances exist.
   - Deprecated or invented APIs, broad `pcall()` blocks that hide failures, and generated code unrelated to the brief.

   When an API or behavior is uncertain, check current official Creator documentation or verify in Studio. A reviewer should cite the file and risk, then propose a minimal correction or test. Do not accept “looks correct” as evidence.

9. **Integrate behind build and behavior gates.**  
   Run checks appropriate to the actual repository: formatter, linter, type analyzer such as `luau-analyze` if configured, Rojo build if used, unit tests, and any project-specific validation. A successful Rojo build verifies mapping and serialization, not Roblox runtime correctness. Use Studio’s Test mode or a documented equivalent to exercise server and client behavior. Test with multiple clients for multiplayer features, not only a solo play session.

   Verify replication and lifecycle: player joins and leaves, character respawns, round transitions, reconnects, and relevant streaming behavior. Confirm server-only modules are not accidentally exposed to clients and client code does not depend on server-only services. Report each gate as passed, failed, blocked, or not run.

10. **Exercise abuse, service failure, and persistence paths.**  
    Send malformed and repeated remote requests in a controlled test. Test missing characters, invalid targets, out-of-range positions, stale UI, and requests during the wrong phase. If persistence is involved, test missing records, malformed old schemas, transient failures, and concurrent updates. Use Studio’s API access settings only for an appropriate test experience; never experiment against live production data. Use `UpdateAsync()` for conflict-sensitive updates, keep transform functions deterministic and side-effect-free, and use bounded retry with backoff and jitter rather than an unbounded retry loop. Respect request budgets and do not assume `BindToClose()` guarantees enough time for arbitrary saves.

11. **Profile representative conditions and devices.**  
    Measure before optimizing and test the target content on representative devices, especially lower-end phones if mobile is supported. Use Studio’s MicroProfiler and performance tools, and inspect frame time, memory, network traffic, and script activity under realistic player counts. Avoid per-frame remote traffic, repeated full-scene searches, excessive UI instances, and unnecessary physics work. With `StreamingEnabled`, test movement into and out of streamed regions and use streaming-aware designs such as `ModelStreamingMode` or `Player:RequestStreamAroundAsync()` only where appropriate; neither makes every client object permanently available.

12. **Close the loop with a release record.**  
    Summarize the changed paths, contract decisions, checks actually run, test environment, known limitations, and follow-up work. Keep the final record factual: “Rojo build passed” is distinct from “tested in Studio with two clients.” Resolve or explicitly accept every audit finding. Do not ship with a security-critical finding marked as an unverified assumption.

## Prompt Templates

### 1. Clarify, inspect, and produce the contract

```text
You are helping plan a change in a real Roblox experience. Do not implement code yet.

Task:
[Describe the player-facing behavior and goal.]

Repository evidence supplied:
[Paste relevant paths, code, project structure, and conventions. Do not assume you can inspect files that are not supplied.]

First, identify:
1. Ambiguities that could change implementation or player-visible behavior.
2. Relevant server/client boundaries, remotes, persistence, text filtering, streaming, and lifecycle risks.
3. Existing project conventions that should be preserved.
4. Facts that require checking against current Roblox documentation or Studio.

Then propose a concise implementation contract:
- behavior and out-of-scope items
- server/client ownership
- affected files and owners
- module and remote interfaces, including argument types and validation
- data schema and failure behavior, if applicable
- acceptance tests with expected outcomes

Separate observed facts from assumptions. Do not invent Roblox APIs. Ask questions instead of silently deciding unresolved product behavior. Keep the plan minimal and compatible with the supplied project.
```

### 2. Implement one bounded production line

```text
Implement only this assigned part of the Roblox task.

Approved contract:
[Paste the resolved contract, interfaces, and acceptance criteria.]

Your assignment:
[Name one subsystem and exact files or file boundaries.]

Do not:
- edit files owned by another contributor
- change the agreed interfaces without asking
- add unrelated refactors or dependencies
- trust client-provided rewards, damage, ownership, cooldowns, or permissions
- invent Roblox APIs or assume Workspace instances are immediately available

Requirements:
- Follow the supplied project conventions.
- Use Luau types and --!strict where consistent with the existing project.
- Validate client-to-server inputs on the server; add bounded rate checks where the contract requires them.
- Handle errors and cleanup explicitly.
- If data is persisted, use the agreed schema and safe update behavior; do not add unbounded retries.
- If user text is displayed to others, identify the required TextService filtering path rather than displaying raw text.

Return:
1. The patch or complete contents of only the assigned files.
2. A short explanation of decisions and assumptions.
3. Changed paths.
4. Checks actually run, with exact commands or Studio steps.
5. Remaining risks and anything you could not verify.
```

### 3. Independently audit a proposed diff

```text
Act as an independent Roblox production auditor. Do not assume the implementation is correct because another AI produced it.

Task contract:
[Paste the approved behavior, interfaces, and acceptance criteria.]

Relevant project context:
[Paste paths, existing conventions, and deployment/test setup.]

Proposed diff:
[Paste the diff or changed files.]

Audit the actual code for:
- contract mismatches and unnecessary scope
- server authority and RemoteEvent/RemoteFunction validation
- invalid or misused Roblox APIs
- DataStore schema, budgets, concurrency, failure, and retry behavior
- TextService filtering requirements
- StreamingEnabled, replication, character lifecycle, and cleanup assumptions
- security, performance, mobile, and multiplayer edge cases
- missing tests and misleading verification claims

For each finding, give severity (critical/high/medium/low), exact file and location, concrete failure scenario, and the smallest safe fix or test. Separate confirmed defects from questions needing documentation or Studio verification. Do not report a check as passed unless evidence is provided.
```

## Pitfalls

- **“Split the feature in half” without shared interfaces:** a client may expect a `RemoteFunction` while the server creates a `RemoteEvent`, or contributors may use different argument shapes. Freeze the contract before parallel coding.
- **Two agents editing the same source simultaneously:** duplicated edits, lost changes, and hard-to-review merges are common. Assign file ownership or integrate patches one at a time.
- **Trusting a client because it uses a LocalScript or hidden UI:** exploiters can invoke exposed remotes directly and alter local state. The server must validate every consequential request.
- **Using `RemoteFunction` for continuous or latency-sensitive gameplay:** blocking request/response logic can yield and make responsiveness or error handling difficult. Prefer an event-based protocol when a response is not strictly needed.
- **Assuming DataStore calls are free or guaranteed:** request budgets are dynamic, throttling and transient errors happen, and shutdown time is limited. Batch writes, use budget-aware scheduling, make updates concurrency-safe, and design a user-visible fallback.
- **Retrying an `UpdateAsync()` transform with side effects:** Roblox may invoke the transform more than once. Do not grant a reward, send a remote, or mutate unrelated state inside the callback.
- **Filtering text once and reusing it for every audience:** filtering must match the display context and should use the appropriate `TextService` result method. Never show raw user-generated text to other users while waiting for filtering.
- **Treating `StreamingEnabled` as a server-only setting:** streamed Workspace objects may be absent on a client at a given moment. Avoid assuming a client can immediately find every part, model, or character descendant.
- **Assuming `WaitForChild()` always makes a race safe:** an unbounded wait can stall startup forever when a name or hierarchy is wrong. Use timeouts where appropriate, report the missing dependency, and ensure initialization can fail visibly.
- **Using `HttpService` as an arbitrary backend or secret store:** HTTP requests require `HttpService.HttpEnabled` to be enabled in the experience settings. Validate status codes and response bodies, handle failures, and never put private API keys in replicated code or client-visible assets.
- **Confusing a project build with a playable experience:** a Rojo build or syntax check cannot prove replication, input, physics, UI, TextService, or live service behavior works. Run Studio tests for runtime claims.
- **Using asset IDs from an AI response without checking access and moderation:** assets may be unavailable to the experience, private, moderated, or not the expected asset type. Verify ownership, permissions, and behavior in the target experience.
- **Optimizing for a made-up mobile budget:** there is no single universal numeric budget that guarantees acceptable Roblox performance. Profile target devices and representative player counts; measure frame time, memory, and network usage.
- **Making every model review the same prose instead of the code:** duplicated agreement does not provide independent assurance. Give the auditor the actual diff, contract, and a request to find concrete failure cases.
- **Overusing `pcall()` to hide bugs:** protected calls can prevent a crash but also conceal data loss, invalid assumptions, or failed initialization. Log actionable context, define recovery behavior, and surface failures appropriately.
- **Claiming tests passed based on generated instructions:** a model can suggest a Studio test but cannot prove it ran. Record the operator, environment, steps, and observed outcome.

## Acceptance Checklist

- [ ] The brief defines observable behavior, scope, constraints, and acceptance criteria.
- [ ] Repository structure, existing conventions, and relevant scripts were inspected before implementation.
- [ ] Unknown requirements and API questions are explicitly identified rather than silently guessed.
- [ ] Each contributor has a bounded assignment, clear file ownership, and a defined output.
- [ ] Shared module, remote, and data contracts were agreed before parallel implementation.
- [ ] The server owns validation and consequential state changes; clients cannot decide rewards, damage, inventory, or permissions.
- [ ] Each client-to-server remote validates types, bounds, state, permissions, and request frequency as appropriate.
- [ ] DataStore access respects dynamic budgets, handles failures, uses suitable concurrency behavior, and avoids unbounded retries.
- [ ] Persistent data has a documented schema, compatibility or migration behavior, and a safe test plan.
- [ ] User-generated text is filtered with the appropriate `TextService` workflow before display to other users.
- [ ] Client behavior tolerates replication timing and `StreamingEnabled` rather than assuming every Workspace instance is present.
- [ ] External AI code was audited against the actual diff, contract, and current Roblox API documentation where needed.
- [ ] Static, build, and test commands were run where available, with their actual results recorded.
- [ ] Studio behavior was tested for relevant server/client flows, multiplayer cases, and lifecycle transitions.
- [ ] Failure, malformed-input, reconnect, and persistence edge cases were tested or explicitly marked unverified.
- [ ] Performance was measured on representative target devices and conditions, not judged by unsupported universal budgets.
- [ ] No unresolved critical security or data-integrity findings remain.
- [ ] The final handoff distinguishes checks that passed from checks that were blocked, not run, or still need verification.