---
name: cursor-for-roblox
description: Configure Cursor for Rojo-based Roblox development, then use its Agent and project rules to make coordinated Luau changes safely. Use it when building, reviewing, or preparing a Roblox experience from a local codebase connected to Roblox Studio.
---

## When to Use

Use this skill when working in Cursor on a Roblox project whose source code is managed locally, especially a project synced to Roblox Studio with Rojo. Cursor is an editor with AI features, not a Roblox-specific development environment. Its usefulness depends on the model selected, the project context it can see, the rules you provide, and whether you verify the result in Studio.

Cursor works well for tasks such as:

- Understanding an unfamiliar Rojo project and tracing how scripts, modules, remotes, and configuration fit together.
- Implementing a feature that touches multiple Luau files, such as adding a server-owned currency system with a client interface.
- Refactoring repeated logic, documenting module contracts, and updating related call sites.
- Drafting tests, validation commands, and a review checklist for changes.
- Preparing code and assets for a Studio playtest or release.

Use it alongside Roblox Studio. Cursor cannot reliably replace Studio for visual editing, physics inspection, animation authoring, playtesting, or publishing. Keep Studio available for verifying how the experience behaves in the actual Roblox runtime.

## What This AI Is Good At (and Not Good At)

Cursor can use project files as context and, in Agent workflows, make edits across several files. This is useful when a feature needs coordinated changes: for example, a server module, a RemoteEvent handler, a client controller, a Rojo project mapping, and a short setup note. It can also search for references, summarize unfamiliar code, suggest a change plan, and identify places that may need updates.

It is especially useful when you provide clear boundaries and acceptance criteria. Ask it to inspect the existing project before editing, follow its established patterns, name the files it expects to change, and explain any new remotes or replicated data. After the edit, ask for a concise summary and a list of Studio checks. Review the diff yourself; Agent output is proposed code, not proof that a feature works.

Cursor can help with Luau syntax and Roblox APIs, but its suggestions may reflect ordinary Lua, outdated Roblox behavior, or patterns from unrelated frameworks. Verify API names and behavior against the current Roblox Creator documentation. Pay close attention to whether a script runs on the server, on the client, or in a shared location. Code that type-checks can still fail because of replication timing, permissions, object hierarchy, or runtime-only behavior.

Cursor is not dependable at directly creating or judging finished Roblox content. It can write UI code, describe a layout, and help structure asset references, but it cannot accurately preview your actual Studio UI, test device scaling, judge an animation in motion, or confirm that an uploaded asset is usable in your experience. Use Studio to create and inspect UI, parts, terrain, animations, lighting, and audio. Ask Cursor to make the supporting code changes and provide a verification plan.

It also cannot establish that a game is secure, balanced, performant, or ready to publish just by reading code. It may miss exploitable client input, expensive loops, edge cases in persistence, and interactions that only appear with multiple players. Treat these as engineering review tasks, then test with Studio’s play modes and current Roblox tools.

## Free Tier and Limits

Cursor’s plans, included models, and usage quotas change. Do not rely on a fixed number of requests, model calls, or included tokens from an old guide. Check Cursor’s current pricing and plan page, then check the usage or billing area in your own Cursor account for the limits that apply to your plan. Availability and limits may differ by model and feature.

A free plan can be enough for short code questions and small edits, but longer Agent sessions, larger context, or premium model use may be limited. When a task approaches a limit, preserve the work by asking Cursor to summarize the project context, current plan, changed files, unresolved questions, and next verification steps. Do not assume a limit reset, model availability, or paid price without checking the current account details.

Cursor’s project indexing and context selection also have practical limits. A large repository, generated files, vendored packages, or a noisy workspace can make it harder for the AI to find the important source. Use `.gitignore` and Cursor’s ignore settings for generated or irrelevant content where appropriate, while keeping relevant Rojo configuration and source files available. Check that the files you expect Cursor to use are actually included in its context.

## Best Roblox Workflows

1. **Inspect the project before proposing a structure.** Open the repository root in Cursor. Ask Agent to find the Rojo project file, package manifest, source directories, existing rules, and the scripts that start the experience. Have it explain the current mapping and list unknowns before it edits anything. Common project files include `default.project.json`, `aftman.toml`, `wally.toml`, `selene.toml`, and `stylua.toml`, but do not add tools or configuration the repository does not use without a reason.

2. **Set up and verify Rojo deliberately.** Rojo maps local files into Roblox instances using a project configuration file. Check that the mappings correspond to the intended services and object names; for example, server code commonly maps to `ServerScriptService`, shared modules to `ReplicatedStorage`, and client code to `StarterPlayerScripts` or `StarterGui`. Do not assume a conventional folder name creates the correct Roblox hierarchy. Follow the project’s existing mapping and confirm it in Studio. Use the Rojo version and workflow documented by the project. If the repository uses a Rojo Studio plugin and a local server, connect them using the documented command and inspect the resulting DataModel in Studio before testing.

3. **Add project rules before asking for broad edits.** Cursor supports project rules under `.cursor/rules/` as `.mdc` files. Use rules that are specific, short, and actionable. For example:

   ```md
   ---
   description: Luau and Roblox architecture conventions
   globs: ["**/*.lua", "**/*.luau"]
   alwaysApply: false
   ---

   - Follow the existing module and naming patterns in this repository.
   - Keep authoritative game state and validation on the server.
   - Treat all client arguments as untrusted; validate type, range, ownership, and rate.
   - Use task.wait, task.spawn, and task.defer instead of legacy wait, spawn, and delay.
   - Do not create or rename RemoteEvents without updating the documented Rojo mapping and all callers.
   - Preserve strict type checking where the file already uses --!strict.
   ```

   Check the current Cursor documentation for supported rule metadata and behavior; editor capabilities can change. Scope rules to the relevant files when possible. A rule should guide implementation, not conceal necessary design decisions. Put architectural facts—such as where remotes are created—in the repository documentation too, so they are visible outside Cursor.

4. **Ask for a plan when a feature crosses boundaries.** Describe the player-visible behavior, the server’s authority, the client’s role, the data that crosses the network, and the conditions for success. Ask Agent to identify files and remotes before it edits. For a currency purchase, for example, the server should check the player’s balance and item eligibility, update authoritative state, and send a result; the client should display the result without deciding whether the purchase is valid. Review the plan for missing persistence, respawn handling, cleanup, and failure behavior.

5. **Implement in small, reviewable passes.** First create or change the core server and shared modules. Then update client behavior and UI integration. Finally update project mappings, configuration, and documentation if needed. Ask Agent to make a focused pass and inspect the diff after each meaningful change. This makes it easier to catch a wrong instance path or security boundary before later edits depend on it. Avoid asking for a complete game in one prompt.

6. **Treat networking as a trust boundary.** Use `RemoteEvent` for one-way client/server messages and `RemoteFunction` only when a request/response interaction is appropriate. Roblox clients can call remotes with manipulated arguments and at unexpected rates. Validate arguments on the server, including their types, allowed ranges, ownership, and current game state. Apply rate limits to actions that could be spammed. Never let a client decide its reward, damage, purchase success, or authoritative inventory. Avoid sending unnecessary data to clients; replicated objects and values are visible to the clients that receive them.

7. **Use established Roblox runtime patterns.** Prefer `task` scheduling functions over deprecated global scheduling functions. Use `RunService` only where frame-step behavior is needed; do not create an unbounded loop for work that can be event-driven. Disconnect event connections and clean up temporary instances when their lifetime ends. For collections of tagged instances, consider `CollectionService`. Use `Attributes` for suitable instance metadata, while keeping in mind that replicated attributes are observable by clients. Consider `Players.PlayerAdded`, `PlayerRemoving`, character lifecycle events, and the possibility that a character is unavailable or replaced.

8. **Handle persistence as a separate design problem.** For `DataStoreService`, make server-side calls, handle failures with `pcall`, and plan for throttling, retries, data versioning, and player departure. Roblox imposes request budgets and service limits that can change; consult the current Creator documentation instead of hardcoding remembered quotas. Avoid saving on every small state change. Use `UpdateAsync` when an update must account for the value currently stored, and design the transform so retries do not accidentally duplicate rewards. Test failure paths and session behavior in an environment appropriate for data-store testing. Do not test against live production data casually.

9. **Use Cursor for UI support and Studio for visual review.** Cursor can create or update a ScreenGui’s scripts, layout properties, and responsive behavior. State the target devices and interaction clearly: mouse, touch, gamepad, or a combination. Ask it to account for `GuiService`, safe areas, `UIScale`, layout constraints, and input handling when those matter. Then inspect the result in Studio at relevant screen sizes and test focus, activation, and input behavior. A plausible hierarchy in code is not evidence that the UI looks or feels right.

10. **Keep assets and permissions explicit.** Cursor can organize references to images, sounds, meshes, animations, and packages, but it cannot verify that an asset ID belongs to the right account, is permitted for the experience, has finished moderation, or will load for players. Record asset IDs and intended uses clearly, and verify them in Studio. Avoid copying IDs from examples as if they were project assets. For assets created outside Roblox, follow Roblox’s current import, moderation, and licensing requirements.

11. **Run the project’s existing checks, then verify in Studio.** If configured, use the project’s formatter, linter, type checker, and build or Rojo validation workflow. Do not invent a command and report it as a successful project check. Ask Cursor to state which checks it actually ran and report failures plainly. Connect Rojo and inspect the mapped hierarchy. Test server and client behavior in Studio, including multiple clients for multiplayer features, and check the Output window for errors and warnings.

12. **Prepare a release review, not an automatic publish.** Ask Cursor to summarize the diff, configuration changes, new assets, remotes, persistence changes, and manual Studio checks still needed. Review game settings, permissions, monetization behavior, localization, and platform compatibility in Studio and the Creator Dashboard. Publishing changes an experience for other people; use Roblox’s current publishing and versioning workflow, and make the final publish decision from the account and environment that own the experience.

## Prompt Templates

**Inspect a Rojo project before changing it:**

```text
Inspect this repository as a Roblox project. Find the Rojo project configuration,
source roots, shared/server/client code, package and tool configuration, and any
Cursor rules. Explain how local files map into the Roblox DataModel.

Do not edit files yet. Identify the existing patterns I should follow, any
uncertainty you cannot resolve from the repository, and the smallest checks
available for validating a future change. Cite file paths for your findings.
```

**Implement a server-authoritative feature across files:**

```text
Implement [feature] in this Rojo project.

Player-visible behavior:
[Describe what the player sees and can do.]

Authority and validation:
[State which decisions the server owns and what client input is expected.]

Constraints:
- Follow existing project patterns and applicable .cursor/rules.
- Inspect relevant files and propose the files/remotes you need to change first.
- Treat all client input as untrusted and validate it on the server.
- Do not invent asset IDs, APIs, project commands, or existing architecture.
- Keep the change focused; update callers, Rojo mappings, and documentation
  if the change requires them.

After I approve the plan, make the edits. Then summarize the files changed,
security checks, assumptions, checks actually run, and Studio steps needed to
verify behavior. Do not claim it works in Studio unless it was tested there.
```

**Review a proposed feature or diff:**

```text
Review the current diff for Roblox-specific correctness and security.

Check server/client boundaries, RemoteEvent and RemoteFunction arguments,
replication, lifecycle cleanup, persistence failure handling, type correctness,
Rojo mappings, and consistency with nearby code. Look for concrete bugs and
missing cases. Rank findings by severity and cite file paths and relevant code.

Do not rewrite the diff unless I ask. Separate verified findings from questions
that require Studio playtesting or current Roblox documentation.
```

**Prepare a Studio verification plan:**

```text
Using the changed files and project structure, write a concise Studio test plan
for [feature]. Include setup, single-player checks, multiplayer checks where
relevant, expected server/client behavior, failure cases, and Output window
checks. Identify anything that needs a real asset, account setting, or
environmental condition. Do not claim a test was run.
```

## Division of Labor With Other AIs

Cursor is strongest when it can inspect and edit the project directly. Hand work to another model or specialist tool when the task needs a different kind of evidence or capability:

- **Roblox Studio and a human reviewer:** visual composition, interaction feel, physics behavior, animations, device testing, multiplayer playtests, and final publishing decisions.
- **Roblox Creator documentation:** authoritative answers about current API behavior, engine changes, platform requirements, moderation rules, and service limits. Ask Cursor to identify what needs verification, then check the official documentation.
- **A research-oriented model with browsing:** current comparisons of Roblox services, policies, API behavior, or current Cursor plan and quota details, when sourced and dated findings are required.
- **Art, audio, and animation tools or creators:** producing finished assets, judging visual quality, and verifying asset licensing or ownership. Cursor can integrate approved asset references and write their supporting code.
- **A second code reviewer:** independent review of a security-sensitive or high-impact change, especially data persistence, trading, purchases, combat, moderation, or permissions. Give the reviewer the diff and architecture notes rather than relying on Cursor to certify its own work.
- **A data or balancing workflow:** large-scale economy simulation, statistical tuning, and analysis of playtest telemetry. Cursor can write scripts or explain results, but a suitable analysis environment and representative data are needed.

Keep one source of truth for project decisions. If another model proposes code, bring the proposal into the repository and ask Cursor to reconcile it with the actual Rojo mappings, conventions, and call sites.

## Pitfalls

- **Assuming ordinary Lua and Luau are interchangeable.** Luau has Roblox-specific APIs and language features. Verify the code in the project’s Luau tooling and runtime; do not assume generic Lua examples are drop-in replacements.
- **Putting authority in a LocalScript.** A client can alter its own execution and send forged requests. Keep consequential validation and state changes on the server.
- **Trusting a remote because the UI creates it.** An exploiter can call a remote without using your interface. Validate every server entry point independently.
- **Letting Agent guess the DataModel path.** A correct script under the wrong Rojo mapping may never run, or may run in the wrong context. Check the project file and mapped hierarchy.
- **Creating duplicate remotes or competing modules.** Agent may add a new object when the project already has a shared remote folder or service module. Search first and update all callers consistently.
- **Overbroad rules and prompts.** Vague directions such as “make it secure” do not define ownership, validation, or failure behavior. State the trust boundary and expected conditions explicitly.
- **Treating a successful edit as a successful feature.** Static code review cannot reveal all replication races, input behavior, network timing, or Studio configuration problems.
- **Ignoring persistence limits and failure cases.** Data-store operations can fail or be throttled. Design retries and save behavior deliberately; do not assume every request succeeds or that a remembered numeric quota is current.
- **Using `RemoteFunction` without considering stalls.** A yielding request/response path can complicate responsiveness and failure handling. Choose the communication pattern based on the interaction and handle errors and timeouts appropriately.
- **Leaving connections, tasks, or instances alive.** Per-player or per-character work should be cleaned up when its owner leaves or is replaced. Unbounded loops and forgotten connections can accumulate.
- **Trusting generated asset references.** An ID in code does not prove that an asset is accessible, approved, or owned by the right creator.
- **Overlooking generated files and repository noise.** Large generated folders can crowd context and slow indexing. Keep tool output and irrelevant artifacts out of AI context without excluding source files that define the project.
- **Accepting a fabricated check result.** Ask which command was actually run and inspect its output. A suggested command is not evidence that the project passed it.
- **Publishing without a release review.** Code changes do not automatically update the experience’s settings, permissions, assets, or published version. Review the target experience and publishing state in Roblox’s tools.

## Acceptance Checklist

- [ ] The repository’s Rojo project file and current DataModel mappings were inspected.
- [ ] The change follows existing project patterns and relevant `.cursor/rules`.
- [ ] Server and client responsibilities are explicit, and the server validates client input.
- [ ] New or changed remotes, module paths, and callers are consistent.
- [ ] Lifecycle cleanup, error handling, and persistence behavior are considered where relevant.
- [ ] Asset IDs, permissions, and ownership are verified separately from generated code.
- [ ] Configured formatting, linting, type checking, and build checks were run where available, with results reported accurately.
- [ ] The mapped hierarchy and runtime behavior were checked in Roblox Studio.
- [ ] UI and device behavior were inspected at the relevant sizes and input methods.
- [ ] Multiplayer behavior was tested when the feature depends on multiple players.
- [ ] Remaining assumptions and manual verification steps are documented.
- [ ] Release settings and the target experience were reviewed before publishing.