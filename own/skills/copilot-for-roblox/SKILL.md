---
name: copilot-for-roblox
description: Use Muse to complete and revise Luau code, navigate Rojo repository context, and carry out bounded Roblox development tasks. Apply this skill when choosing between completions and agent mode, preparing reliable prompts, managing usage limits, or validating generated changes in Roblox Studio.
---

## When to Use

Use this skill when working with Muse on a Roblox repository: completing a function, understanding an unfamiliar module, fixing a reproducible bug, implementing a feature across files, or preparing changes for Studio testing.

This skill targets Muse. Do not substitute GitHub Copilot documentation, pricing, or feature guarantees because the repository identifier contains `copilot`. Confirm the installed Muse product, client version, selected model if exposed, and available tools. Inline completions, repository search, terminal execution, image input, and agent mode must each be verified in the actual installation; this file does not establish that every Muse client provides them.

Choose the smallest supported interaction that fits the task:

- **Completions:** finish nearby code whose intent, types, and dependencies are already visible.
- **Conversational assistance:** explain code, compare implementations, or propose a patch when file editing is unavailable.
- **Agent mode:** inspect dependencies, edit several files, and run local checks when the installed client supports those actions.

Keep the objective reviewable. A request such as “implement a server-validated purchase using these three modules” provides a better success criterion than “make my simulator.” Before editing, establish the repository mapping, runtime boundaries, acceptance criteria, and available verification tools.

## What This AI Is Good At (and Not Good At)

For Muse completions, supply a narrow local problem. Useful candidates include typed function bodies, table transformations, event connection setup, small UI handlers, and repetitive code that follows an existing module. Put relevant types and a short behavior comment immediately above the cursor. Accept a coherent fragment, inspect it, and continue; accepting a long speculative completion makes mistakes harder to locate.

For Muse agent workflows, use tasks where repository inspection can resolve uncertainty: trace a remote from client to server, update a shared type and its consumers, repair connection cleanup, or implement a feature using an existing service pattern. Ask the agent to identify the files and runtime locations involved before changing them. Repository access is useful only when the agent actually reads the relevant material.

These are task-selection recommendations, not verified comparative benchmarks for Muse. Performance can change with the selected model, client, context availability, and task size.

Treat the following as areas requiring additional evidence:

- **Roblox API accuracy:** plausible service members, enum values, and security permissions can still be wrong. Check unfamiliar behavior against the Roblox Creator Hub engine reference at https://create.roblox.com/docs/reference/engine.
- **Runtime behavior:** reading a Rojo repository does not reveal every instance, attribute, package, plugin, or configuration in the place.
- **Visual quality:** a code-only interaction cannot establish whether a mobile menu is readable or a world feels coherent.
- **Game economy and persistence:** a convincing implementation can still duplicate rewards, overwrite data, or mishandle purchase retries.
- **Large changes:** broad requests increase the chance of unrelated edits, invented abstractions, and incomplete migrations.

Do not describe a suggestion as tested merely because it looks consistent with nearby code. Distinguish static inspection, executed local checks, and Studio playtesting.

## Free Tier and Limits (be honest about quotas; say figures change and where to check)

This skill does not verify a current Muse free allowance, paid price, or permanent free plan. Do not invent monthly completion counts, agent credits, context sizes, or reset times. Figures change, and a free download does not establish that hosted inference or agent execution is free.

Check the official Muse website linked by the installed client, its current pricing and usage documentation, and the account's billing or usage page. Verify that the publisher matches the installed product. Similar product names and third-party comparison pages are insufficient evidence.

Before planning around a free tier or trial, establish:

- Whether completions and agent interactions have separate allowances.
- Whether usage is counted by requests, tokens, credits, model choice, or another measure.
- The reset period, expiration rules, and behavior after exhaustion.
- Whether premium models, larger context, or tool execution incur additional charges.
- Whether overage billing is enabled and whether a spending cap exists.

If the relevant information is unavailable, report the allowance as **unknown**, not unlimited. Record the source and check date when documenting a specific figure; label estimates as approximate and changeable.

Conserve usage by giving Muse a compact context packet, keeping completion requests local, and validating one change before expanding it. Avoid repeated whole-repository summaries or automated retry loops after a quota error. A request's actual cost may include context, intermediate steps, and tool interactions, depending on the product's billing rules.

## Best Roblox Workflows

1. **Build a repository context packet before asking for edits.**

   Read the project's contributor instructions, Rojo project file, dependency manifests, and existing validation commands. Identify source roots, generated files, shared modules, server services, client controllers, and test locations. Provide Muse with the actual paths and relevant file contents or verified file references.

   Explain how filesystem paths map into the DataModel. A folder named `server` has no security meaning by itself; the Rojo mapping determines whether its contents become descendants of `ServerScriptService`, `ServerStorage`, or another location. Confirm what reaches `ReplicatedStorage`, where clients can inspect replicated content. Exclude secrets and production data from the context packet.

   If Muse supports repository indexing, verify that changed files are available to it. Do not assume an open workspace means every file was read.

2. **Use completions for one local behavior at a time.**

   Open a representative neighboring implementation and the types the new code consumes. Write the function signature and describe inputs, return values, error behavior, and execution side. For example, specify that a helper accepts a finite positive integer quantity and returns a server-computed total.

   Reject completions that introduce unexplained dependencies, change public interfaces, or replace an established architecture. In Luau, `--!strict` is useful when consistent with project policy, but it does not prove runtime safety. An annotation or cast does not validate a value received through a remote.

   Keep generated code compatible with the repository's Luau conventions. Avoid importing assumptions from standard Lua environments, including unsupported libraries or filesystem access in game scripts.

3. **Give agent mode an explicit change boundary.**

   State the desired behavior, editable areas, interfaces that must remain compatible, and acceptance checks. Ask Muse to inspect relevant callers before editing a shared module. For a bug, provide the reproduction steps, observed output, expected result, and available logs.

   Have the agent identify uncertain dependencies before committing to an implementation. If terminal tools are available, use the repository's existing checks. If they are unavailable, request a patch and exact verification steps, with execution clearly marked as pending.

   Inspect the final diff for unrelated formatting, dependency changes, deleted files, and altered project mappings. A small feature should not silently become a framework migration. Keep each implementation pass small enough to understand without rereading the whole game.

4. **Keep Rojo synchronization and Studio state aligned.**

   Inspect the actual project file before generating paths. Under standard Rojo conventions, `.server.luau`, `.client.luau`, and plain `.luau` files represent different script classes; confirm the repository's configuration and tool version. Read existing instance descriptions and metadata before modifying them.

   Use the installed Rojo version and project commands. For a project that actually uses `default.project.json`, a typical build is `rojo build default.project.json -o build.rbxlx`. Choose an output path that does not overwrite the source place or a tracked artifact unintentionally.

   A successful build proves that a place can be assembled, not that gameplay works. Connect Studio through the established synchronization workflow, inspect the resulting hierarchy, and check for Studio-only instances that the repository does not describe. Review synchronization changes before allowing them to replace important place content.

5. **Design client-server interactions around server authority.**

   Ask Muse to enumerate every client-supplied field and the server invariant it affects. A purchase request may contain an item identifier and quantity; the server should obtain price, eligibility, and reward rules from trusted definitions.

   For `RemoteEvent.OnServerEvent`, Roblox supplies the calling `Player` as the first argument. Validate the remaining arguments: type, permitted identifiers, numeric finiteness, bounds, ownership, distance where relevant, and current game state. Add application-level rate limiting appropriate to the action. Do not treat platform transport limits as gameplay protection.

   Keep privileged state changes on the server. Validate again at the point of mutation when asynchronous work can make earlier assumptions stale. In Studio, test invalid values and repeated requests as part of ordinary correctness testing, using the project's own test environment.

6. **Handle persistence and purchases as separate reliability work.**

   Give Muse the existing data schema, migration policy, session ownership strategy, and failure behavior. Prefer improving the established persistence layer over adding an unrelated wrapper.

   With `DataStoreService:UpdateAsync()`, the callback may execute more than once and must not yield. Avoid external side effects inside it. Handle request failures with bounded retries and backoff; inspect request budgets with `GetRequestBudgetForRequestType()` where appropriate. Current limits and throttling behavior must be checked in official documentation.

   For developer products, fulfillment belongs in the server's `MarketplaceService.ProcessReceipt` flow. Design durable receipt deduplication and return `PurchaseGranted` only after fulfillment is safely established. If fulfillment cannot be established, preserve retry behavior with `NotProcessedYet`. A purchase-finished UI event is insufficient evidence to grant a product. Test repeated receipts and interrupted saves in an isolated environment.

7. **Build UI from a measurable specification.**

   Provide a screen purpose, hierarchy, interaction states, text, reference dimensions, and target devices. Ask Muse to follow the existing UI framework rather than introducing a new one by default.

   For instance-based UI, use layout tools such as `UIListLayout`, `UIPadding`, `AutomaticSize`, and suitable size constraints where they fit. Consider `GuiButton.Activated` for buttons that should support multiple input methods. Specify which connections and instances are cleaned up when a screen closes.

   Validate safe areas, readable text, localization expansion, gamepad navigation, and touch targets in Studio's device emulation. Check the project's `ScreenGui` inset settings and respawn behavior, including `ResetOnSpawn`. If Muse cannot see the rendered screen, provide observations or supported screenshots; do not ask it to certify appearance from source alone.

8. **Separate asset integration from asset creation.**

   Use Muse to write loading and placement code, define asset manifests, and connect animations, sounds, images, or meshes that already exist. Supply real asset IDs, expected types, ownership requirements, and fallback behavior.

   Do not accept invented `rbxassetid://` values as working content. An ID's existence does not prove that the experience has permission to use it. Verify asset privacy, moderation status, ownership or group access, and animation compatibility in the target experience.

   Ask an appropriate image, audio, or 3D tool to create source assets when needed. Review rights, visual consistency, performance, and import settings before integration. Muse should report pending uploads or permissions explicitly rather than representing an external asset step as complete.

9. **Make gameplay numbers explicit and testable.**

   Give Muse a parameter table with units: studs, seconds, studs per second, currency per action, and probabilities. Request formulas before code for progression curves, cooldowns, and reward calculations. State rounding rules, caps, and intended player outcomes.

   For time-dependent systems, use elapsed time appropriately. `RunService.Heartbeat` provides a delta time; `task.wait()` is scheduler-dependent and should not be treated as an exact clock. Avoid frame-count assumptions that change movement or rewards across devices.

   Check boundary cases: zero duration, maximum level, insufficient balance, large quantities, and respawn during an action. Simulate economy changes separately from live player data. A numerical model can expose an unintended progression curve, but playtesting is still needed to judge pacing and enjoyment.

10. **Validate runtime behavior and prepare publishing evidence.**

    Run the repository's configured formatter, analyzer, build, and relevant tests. Use tools such as StyLua, Selene, or a Luau language server only if the project actually configures them; ordinary Lua tooling may not understand Luau syntax or Roblox globals.

    Playtest in Studio with a server and multiple clients for replicated features. Check joins, departures, respawns, connection cleanup, and streaming assumptions. With `StreamingEnabled`, a client may not have every world instance locally. `WaitForChild()` with a timeout can return `nil`; waiting indefinitely is not a recovery strategy.

    For publishing preparation, verify startup, experience configuration, asset access, product identifiers, data compatibility, and rollback options. Treat publishing as a separate authorized action. Report which checks passed, what remains untested, and whether any Studio-only work is outstanding.

## Prompt Templates

Use these as initial messages. Attach or reference the actual files named by the task, and remove requirements that do not apply.

```text
Use Muse's completion workflow to finish only the function at my cursor.

Read the current module, its exported types, and the nearest existing caller.
Preserve the public signature and follow neighboring Luau conventions.
Before proposing code, establish whether this module runs on the server,
on the client, or in both contexts.

Implement the behavior described in the adjacent comment. Handle the edge
cases specified there. Do not add dependencies or unrelated abstractions.
If a required API or type is missing from the available context, identify
what is missing rather than inventing it.

After the completion, explain any behavior that still needs Studio testing.
```

```text
Use agent mode, if available, to implement the feature described in this
issue within the current Luau/Rojo repository.

First read repository instructions, the Rojo project mapping, relevant
modules, and their callers. Summarize the runtime locations and identify
the smallest coherent set of changes. Use the project's existing patterns.

Implement the issue's acceptance criteria. For each changed remote handler,
validate untrusted inputs and keep authoritative state changes on the server.
Preserve unrelated code and existing public interfaces unless the issue
requires a migration.

Run available repository checks and inspect the final diff. Report changed
files, executed checks, results, and specific Studio scenarios still needed.
Do not claim a tool ran if this client cannot execute it.
```

```text
Review the selected Roblox purchase and persistence code before release.

Trace the client request, server validation, balance or inventory update,
and durable save. Identify where retries, duplicate requests, player
shutdown, or failed writes could produce an incorrect result.

Check UpdateAsync callback behavior and, if developer products are involved,
ProcessReceipt fulfillment and durable deduplication. Separate confirmed
findings from assumptions about code or configuration you cannot inspect.

Propose the smallest fixes and a test matrix using isolated test data.
Do not access production player data or publish the experience.
```

```text
Implement the UI behavior described in the attached task using the current
UI architecture and supplied assets.

Inspect existing components, input handling, layout conventions, and cleanup
patterns first. Support the target devices specified by the task, including
safe areas and respawn behavior. Use only verified asset IDs.

List the interaction states you implemented. Run available static checks,
then provide concrete Studio checks for touch, keyboard, gamepad, text
expansion, and the screen sizes supported by this game.
```

## Division of Labor With Other AIs

Keep Muse on tasks where its available editor context and tools shorten the path from a specific requirement to a reviewable change. Choose other systems by demonstrated capability on the task, not by an unsupported ranking of brands.

- **Long-context architecture review:** hand a reasoning model the relevant modules, dependency map, constraints, and proposed diff. Ask for migration risks and alternatives. Bring selected conclusions back to Muse for implementation.
- **Visual direction and asset generation:** use an image or 3D system for mood boards, icons, textures, and mesh concepts. Return approved exports, dimensions, import settings, and real asset IDs to the coding workflow.
- **Economy analysis:** use a model with executable numerical tools to explore distributions, progression curves, and sensitivity to assumptions. Integrate verified formulas and constants through Muse.
- **Independent review:** give another model the specification and diff without the implementation conversation. Request concrete failure cases, then verify its findings against the code.

A second AI's agreement is supporting evidence, not a substitute for engine documentation or runtime tests. Transfer compact artifacts between systems rather than repeatedly pasting the entire repository, and follow the project's rules for sharing private code.

## Pitfalls

- **Assumed repository awareness:** Muse explains an outdated or unseen file. Require specific paths and verify the actual contents before accepting a cross-file conclusion.
- **Product confusion:** another assistant's free allowance or agent feature is attributed to Muse. Check the installed product and its own documentation.
- **Invented Roblox APIs:** a plausible method compiles poorly or fails at runtime. Verify unfamiliar APIs, execution context, and permissions.
- **Wrong script placement:** correct code runs on the wrong side because a filesystem folder was mistaken for a DataModel service. Inspect the Rojo mapping and built hierarchy.
- **Client-trusted outcomes:** a client supplies a price, reward, target, or cooldown result. Derive authoritative outcomes on the server.
- **Persistence races:** separate reads and writes lose updates, retry callbacks duplicate side effects, or shutdown handling is treated as guaranteed. Review concurrency and failure paths explicitly.
- **UI success inferred from code:** desktop layout hides a touch control or breaks after respawn. Test the rendered interface and its lifecycle.
- **Unbounded background work:** repeated event connections, spawned loops, or retained instances accumulate after reopening screens or respawning. Define ownership and cleanup.
- **Build success mistaken for release readiness:** local tools cannot establish asset access, monetization configuration, or multiplayer correctness. Keep separate evidence for each.

## Acceptance Checklist

- [ ] The installed Muse product and available completion or agent capabilities are identified.
- [ ] Any free-tier or price claim has an official source and check date, or is marked unknown.
- [ ] Relevant instructions, types, callers, and Rojo mappings were inspected.
- [ ] Generated code uses verified Roblox APIs and correct runtime locations.
- [ ] The diff is limited to the intended feature or fix.
- [ ] Client inputs are validated and authoritative state remains on the server.
- [ ] Persistence changes address concurrency, retries, and failure behavior.
- [ ] Purchase fulfillment handles repeated receipts when applicable.
- [ ] Assets have real IDs, appropriate permissions, and working fallbacks.
- [ ] UI and gameplay numbers were checked on the intended devices and boundaries.
- [ ] Applicable repository checks ran, with their results recorded accurately.
- [ ] Relevant Studio multiplayer, respawn, and streaming scenarios were tested.
- [ ] Remaining assumptions, unavailable checks, and manual work are explicit.
- [ ] Publishing readiness is documented and any publishing action has appropriate authorization.
