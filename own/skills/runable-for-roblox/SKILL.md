---
name: runable-for-roblox
description: Use Runable's general agent to create coordinated websites, slide decks, images, videos, and documents for Roblox projects from a shared brief. Apply this skill when planning a game, exploring presentation and UI concepts, producing supporting materials, or preparing a release while validating code and platform requirements separately.
---

## When to Use

Use Runable when a Roblox project needs several related deliverables built from the same context. A useful request might combine a game concept document, a promotional website, a pitch deck, interface concepts, an onboarding storyboard, and a production checklist. Its role is to coordinate that package and produce supported artifacts with consistent terminology, visual direction, and assumptions.

Runable is a general agent with multiple output tools, rather than a Roblox-specific programming environment. Its available models, generators, export options, and integrations may change. Describe the required deliverables and inspect the actual outputs instead of assuming that every account exposes the same capabilities.

Good starting points include:

- Turning an existing Roblox game brief into a playable-feature specification and launch materials.
- Exploring a small set of visual directions before building interfaces in Studio.
- Preparing a collaborator pitch with a deck, production plan, and budget assumptions.
- Creating a companion website, documentation, or tutorial materials.
- Producing image concepts, video storyboards, and promotional drafts around verified gameplay.
- Organizing an existing code review, economy spreadsheet, and release notes into a coherent handoff.

Use a narrower request when the objective is a single difficult Luau bug, an engine performance issue, or a production data migration. Runable can help document these tasks, but its broad artifact workflow offers less advantage there.

Before starting, establish the intended audience, game genre, development stage, target devices, source materials, required exports, and credit budget. Identify which materials are authoritative: an existing design document, repository, Studio hierarchy, screenshots, or measured gameplay data.

## What This AI Is Good At (and Not Good At)

Runable's useful characteristic is coordinating different kinds of output from one instruction. A shared brief can carry the same feature names, audience assumptions, art direction, and release scope into a website, presentation, document, image set, and video treatment. This reduces repeated briefing, although consistency still requires review.

It is well suited to converting rough notes into structured artifacts: a feature specification, slide outline, production schedule, comparison table, or onboarding script. It can also generate visual alternatives and explain how a concept might translate into Roblox UI components.

For coding, use it to draft bounded Luau modules, explain existing code, prepare implementation plans, or assemble documentation around code supplied by the developer. Provide the relevant scripts and instance hierarchy. A request such as “add a client countdown to this server-controlled round system” is more useful than “make a complete simulator.”

Treat these limitations as part of the workflow:

- **A finished-looking artifact can contain incorrect facts.** A polished deck does not establish that its player counts, revenue estimates, API names, or performance claims are correct.
- **A web preview is not a Roblox interface.** HTML and CSS must be translated into Roblox instances, layout constraints, input handling, and responsive behavior.
- **A generated image is not automatically a production asset.** It may contain unreadable text, inconsistent characters, unsuitable transparency, or details that disappear at game scale.
- **A video is not evidence of gameplay.** Generated footage may depict movement, interfaces, or features the experience does not support.
- **Generated code is unverified until run.** Do not assume Runable has opened Studio, executed Luau, or tested multiplayer behavior unless the session provides evidence.
- **Agent autonomy depends on available tools.** Access to websites, files, exports, or deployment actions must be established in the current session.

Avoid claiming a specific underlying model, context window, benchmark score, or generation engine unless the current product explicitly identifies it.

## Free Tier and Limits (be honest about quotas; say figures change and where to check)

Runable advertises daily free credits. Treat the allowance as an account-specific resource, not a permanent promise of a particular number of messages, videos, or completed projects.

This skill deliberately does not specify a credit count or subscription price. Figures change, and an unverified number quickly becomes misleading in a public repository. Check [Runable's official website](https://runable.com/), the pricing information linked there, and the signed-in account's credits or billing panel. The account interface should establish current entitlement; task estimates or billing details should establish expected consumption where available.

Before starting a substantial job, verify:

- The current free-credit allowance and eligibility.
- Whether credits refresh daily, and the applicable reset time.
- Whether unused credits expire or accumulate.
- Which models, generators, exports, and integrations the free tier includes.
- Whether image or video generation consumes credits differently from text tasks.
- Whether retries, revisions, failed tasks, or external services incur additional costs.
- Any commercial-use terms relevant to generated outputs.

Do not assume a daily credit allowance means unlimited access, that one prompt costs one credit, or that a multi-output request has a single flat price. Do not assume website hosting, custom domains, third-party APIs, asset licensing, or Roblox advertising are included.

Spend free credits on a small approved brief, a rough artifact, and one focused revision before attempting an entire launch package. For video, approve the script and storyboard before rendering. For images, approve one representative composition before requesting a batch.

When reporting costs, label figures as estimates and include the date and source. If current account details are unavailable, state that the quota is unverified and design a workflow that does not depend on a particular allowance. Never invent a precise figure to fill the gap.

## Best Roblox Workflows (numbered, concrete: code, UI, assets, numbers, publishing prep as relevant)

1. **Create one source brief for every deliverable.**

   Give Runable the working title, audience, core loop, session structure, supported devices, art direction, monetization boundaries, and current development status. Separate implemented features from planned features.

   Ask it to produce a compact source brief with a feature vocabulary, visual rules, confirmed facts, assumptions, and open decisions. Use that brief as the reference for subsequent documents, websites, slides, and media.

   For a round-based obstacle game, define whether players compete simultaneously, what ends a round, how rewards are earned, and whether eliminated players spectate. Otherwise, different outputs may quietly describe different games.

   Approve this brief before requesting expensive media. When the design changes, update the brief and explicitly identify which artifacts need revision.

2. **Draft small Luau features with a Studio handoff.**

   Supply the relevant scripts, their instance paths, existing remotes, and expected behavior. Ask for typed Luau where practical, installation steps, dependencies, and a manual test procedure.

   Require appropriate execution contexts: server logic in `ServerScriptService`, shared modules or remotes in `ReplicatedStorage` where appropriate, and player UI logic in a suitable client context such as `StarterPlayerScripts` or `StarterGui`.

   For networked actions, use actual Roblox APIs such as `RemoteEvent:FireServer()` and `OnServerEvent`. The server must validate requests and determine rewards, purchases, damage, and inventory changes. Client-provided amounts or target instances are requests to inspect, not authoritative facts.

   For persistence, ask for `DataStoreService`, error handling with `pcall`, and a clear update strategy. `UpdateAsync` callbacks may run more than once; they must not yield or perform external side effects. Request budgets vary, so avoid invented universal requests-per-minute guarantees.

   Run and review the result in Studio before integration.

3. **Translate UI concepts into Roblox layouts.**

   Ask Runable for a visual concept and a separate implementation specification. A screenshot alone does not define usable controls.

   Map the design to `ScreenGui`, `Frame`, `TextLabel`, `TextButton`, `ImageLabel`, and appropriate layout objects. Request `UIListLayout` or `UIGridLayout` for repeated content, `UIPadding` for spacing, and `UISizeConstraint` or `UIAspectRatioConstraint` where needed. Use `ScrollingFrame` for lists that can exceed the available space.

   Specify mouse, touch, and gamepad behavior. `GuiButton.Activated` is useful for cross-input activation; controller selection and focus still need deliberate testing. Account for device insets and Roblox interface elements.

   Test narrow phone screens, tablets, desktop windows, long labels, empty states, and loading states. Generated text inside an image should usually become editable Roblox text rather than remain baked into artwork.

4. **Produce asset concepts and an import specification.**

   Request images with a defined purpose: inventory icon, loading illustration, badge concept, environment reference, or promotional composition. Specify framing, silhouette, background treatment, visual consistency, and intended display size.

   Ask for variants that differ along a meaningful dimension, such as shape language or palette, rather than several unrelated styles. Review at the size players will actually see.

   For each approved asset, record the actual filename, format, dimensions, intended destination, and unresolved edits. Confirm transparency from the exported file; a checkerboard drawn into an image is not transparency.

   Generated images do not automatically become usable Roblox asset IDs. Upload approved files through Roblox's supported workflows, review moderation results, and verify permissions. For meshes, rigs, animation, collision, UVs, and texture optimization, hand the concept to an appropriate production tool or artist.

5. **Model progression and economy with explicit assumptions.**

   Provide measurable variables: round length, reward per round, upgrade costs, expected failure rate, and target sessions to unlock a feature. Ask for formulas, a small table of scenarios, and sensitivity analysis.

   A simple baseline is `coinsPerHour = coinsPerCompletedRound × completedRoundsPerHour`. Include queue time, failures, breaks, and reward eligibility before treating the result as realistic.

   Label all simulated retention, conversion, and revenue figures as hypothetical. Runable cannot infer your game's actual performance from a concept description.

   Keep Robux prices, earned currency, and any currency conversion assumptions separate. For developer products, the server's `MarketplaceService.ProcessReceipt` handler must safely handle repeat processing and establish fulfillment before acknowledging a purchase. A client purchase prompt result is not proof that a reward should be granted.

   Validate arithmetic independently and compare balance assumptions with playtest measurements.

6. **Build companion websites and practical documents.**

   Use Runable to create a project landing page, collaborator guide, press kit, onboarding document, or player-facing help content. Supply confirmed game links and approved screenshots.

   Make website requirements concrete: responsive layout, accessible text contrast, descriptive links, working navigation, and a clear route to the Roblox experience. Request source files and an export manifest if the current tool supports them.

   Distinguish a rendered preview, downloadable source, and deployed website. Verify each claimed deliverable. Website code does not run inside a Roblox `ScreenGui`.

   Keep forms and account features out of the scope unless there is an approved need and a suitable data-handling design. Never ask players to enter Roblox passwords or copy authentication cookies into a companion site.

   For documents, request editable text or a supported export and check tables, links, page breaks, and missing images.

7. **Create decks and video from verified gameplay.**

   For a pitch deck, supply the audience and decision: recruit a builder, explain a playtest, or seek production support. Ask for one point per slide, readable charts, speaker notes, and clear labels on projections.

   For video, begin with a shot list containing duration, source footage, captions, audio requirements, and the feature each shot demonstrates. Prefer actual captured gameplay when making factual claims about the experience.

   Use generated clips for concept exploration or clearly identified illustrative material. Check character continuity, legibility, sound rights, and whether the output invents actions or UI.

   Approve a short sample before rendering a longer sequence. Confirm the actual resolution, aspect ratio, duration, watermark status, and export availability in the current tool. These should not be assumed from the prompt.

8. **Assemble publishing preparation and verify it in Roblox.**

   Ask for a release packet containing the final description, change log, known issues, image inventory, device test matrix, and rollback notes. Include existing experience configuration and asset ownership details where relevant.

   Verify current Roblox requirements through Creator Hub and Creator Dashboard. Advertising specifications, discovery guidance, questionnaires, and asset requirements can change; generated memory is not an authoritative policy source.

   Check that experience links point to the correct place and that badges, passes, developer products, audio, and animations are configured for the intended experience and owner. Test permissions using the actual publishing arrangement.

   Use Studio's server-and-client testing tools for multiplayer behavior, then perform appropriate published-experience checks. Test persistence separately from production data where possible; Studio access to API services can affect real data if configured that way.

   Obtain authorization before publishing, deploying, spending Robux, or changing live configuration. Existing explicit authorization covers its stated scope.

## Prompt Templates (at least 2 copy-paste templates in code blocks)

These templates use complete example briefs. Replace the example facts with project facts before executing actions or presenting outputs as final.

**One brief, several coordinated outputs**

```text
Use your available Runable tools to prepare a coordinated concept package
for a Roblox game called Lantern Relay.

Game facts:
- Teams carry a lantern through a changing obstacle course.
- Rounds last approximately four minutes.
- Target inputs are touch, keyboard/mouse, and gamepad.
- The prototype contains one course and a working team checkpoint system.
- Cosmetics and additional courses are planned, not implemented.
- Visual direction: warm lantern light, dark blue environments, clear silhouettes.

First produce a one-page source brief and a deliverable plan. Identify any
claims that need evidence and any output tools unavailable in this session.

After the brief is approved, create:
1. A six-slide collaborator deck with speaker notes.
2. A responsive landing-page draft with a link area for the Roblox experience.
3. Two loading-screen image concepts with a shared art direction.
4. A 20-second trailer script and storyboard.
5. An editable production checklist.

Label concept art and planned features clearly. Use no invented player
metrics, testimonials, asset IDs, or gameplay footage.

Keep copy and terminology consistent. Estimate credit use if the interface
provides an estimate. Stop before paid generation, deployment, or publishing
unless those actions have been explicitly authorized.

Report actual files and exports separately from proposed deliverables.
```

**Bounded Luau feature and UI specification**

```text
Draft a Roblox round countdown for Lantern Relay.

Architecture:
- The server owns round state.
- A Script in ServerScriptService publishes the round end time through a
  RemoteEvent named RoundStateChanged in ReplicatedStorage.
- A LocalScript in StarterPlayerScripts controls a ScreenGui countdown.
- Use Workspace:GetServerTimeNow() to compare with the server's end time.
- A newly joined player must receive the current state.

Produce the server script, client script, required instance hierarchy, and
installation instructions. Explain how the client obtains its initial state
without relying on an event that may already have fired.

Show waiting, active, and finished states. Clamp the displayed remaining time
at zero. Keep winner selection and rewards on the server.

Use current Roblox APIs and flag uncertainty. Do not claim Studio execution.

Provide a concise manual test plan covering two clients, a late join,
consecutive rounds, respawn, and a narrow mobile display. Include expected
results and any assumptions that still require project-specific decisions.
```

**Economy analysis with restrained credit use**

```text
Analyze a hypothetical cosmetic progression system for a Roblox obstacle game.

Assumptions:
- Successful round: 40 coins.
- Average round plus intermission: 5 minutes.
- Successful completion rate: 65%.
- Failed round: 10 coins.
- First cosmetic: 300 coins.
- Later cosmetics: 900 and 1,800 coins.
- No paid currency or trading.

Produce a short document and a spreadsheet-compatible CSV table.
Calculate expected coins per hour and expected time to each purchase.
Show formulas and explain whether purchase times are independent targets
or cumulative progression.

Compare completion rates of 40%, 65%, and 85%.
Explain the limitations of using averages and suggest playtest measurements.

Treat every result as a model, not measured player behavior. Check arithmetic.
Do not create images or video. Use a text-first pass to conserve credits.
Report any file-generation limitation instead of inventing a download link.
```

## Division of Labor With Other AIs (what to hand off to other models instead)

Choose handoffs by verified capability and context access, rather than assuming one model is always better.

| Task | Runable's useful role | Better handoff when needed |
|---|---|---|
| Coordinated launch materials | Maintain a shared brief across documents and media | A reviewer checks factual consistency and final exports |
| Complex Luau changes | Draft a bounded solution and explain integration | A coding agent with repository access reviews dependencies, edits files, and runs available checks |
| Engine debugging | Organize symptoms, logs, and reproduction steps | A Roblox developer or specialist assistant uses Studio evidence and current engine documentation |
| Current API or policy research | Turn verified findings into readable guidance | A browsing-capable research assistant checks official sources and dates |
| Production visual assets | Generate concepts and art direction | A specialist image tool, 3D workflow, or artist produces consistent final assets |
| Economy and analytics | Explain assumptions and summarize scenarios | A spreadsheet, executable analysis environment, or data specialist verifies calculations against real data |
| Final video editing | Produce scripts, storyboards, and draft sequences | An editor or dedicated video tool manages precise timing, footage, sound, and delivery formats |

Package each handoff with the approved brief, actual files, assumptions, constraints, and acceptance criteria. Include relevant errors or measurements. Do not make the next tool reconstruct project context from a promotional summary.

## Pitfalls (real failure modes)

- **Requesting everything before settling the concept.** Revisions propagate across several artifacts and may consume additional credits. Approve the brief and representative samples first.
- **Assuming shared context guarantees consistency.** Compare feature names, dates, prices, and implemented-versus-planned status across outputs.
- **Treating a preview as a completed export.** Open the files and verify editability, media playback, fonts, links, and missing dependencies.
- **Accepting plausible but nonexistent APIs.** Check unfamiliar members in Roblox Creator Hub and test execution contexts in Studio.
- **Trusting client-side authority.** Validate remotes on the server, including types, bounds, permissions, and request frequency.
- **Using production persistence during experiments.** Establish a safe test arrangement before exercising data writes or migrations.
- **Publishing concept imagery as gameplay.** Ensure promotional claims match the released experience.
- **Ignoring ownership and permissions.** An asset's existence does not establish that the intended experience can use it.
- **Overloading mobile UI.** Review readability, touch interaction, scrolling, and performance on representative devices.
- **Submitting secrets as context.** Exclude credentials, authentication cookies, private player records, and unnecessary personal data.
- **Assuming generated media is automatically cleared for use.** Review current tool terms and the rights associated with source material.
- **Confusing generated projections with evidence.** Keep hypothetical economy and business figures visibly labeled.

## Acceptance Checklist (checkbox list)

- [ ] The source brief separates implemented features, planned features, and assumptions.
- [ ] Every requested deliverable exists in an accessible, verified form.
- [ ] Export formats and limitations are recorded accurately.
- [ ] Terminology, visual direction, and factual claims agree across artifacts.
- [ ] Current free-credit availability and relevant tool limits were checked or marked unverified.
- [ ] Costs and quotas are dated estimates where applicable.
- [ ] Luau uses real Roblox APIs and documented execution contexts.
- [ ] Code has been reviewed and tested in Studio before integration.
- [ ] Multiplayer tests cover late joins, repeated actions, and server authority.
- [ ] Persistence and purchase handling account for failures and repeat processing.
- [ ] UI has been checked across the supported inputs and screen sizes.
- [ ] Asset files, permissions, ownership, and moderation status are verified.
- [ ] Calculations are reproducible and hypothetical metrics are labeled.
- [ ] Websites, decks, documents, and videos have been opened and inspected.
- [ ] Promotional media accurately represents the game's current state.
- [ ] Current publishing requirements were checked in official Roblox sources.
- [ ] Deployment, publishing, spending, and live changes have appropriate authorization.
- [ ] The final handoff identifies unresolved decisions without claiming unperformed tests.