---
name: muse-for-roblox
description: Use Muse, Meta's personal AI agent with its own computer, browser and long-term memory, to run Roblox development across parallel projects; use it when work spans many sessions, many games, or needs real builds, files and verification rather than chat-only answers.
---

## When to Use

Use Muse when a Roblox project is not a one-off question but an ongoing production: several games at once, a live game that needs versioned updates, asset batches, storefront copy, Discord/community operations, and a long list of decisions that must not be re-litigated every session. Muse is a personal agent, not a code-completion box: it has its own Linux computer (filesystem, terminal, internet), a real Chromium browser with persistent sessions, long-term memory of your projects and preferences, and the ability to spawn background subagents that work in parallel while you keep talking.

It is the wrong tool for in-editor autocomplete (use Copilot/Cursor inside your editor) and it does not replace Roblox Studio: final visual judgment and device testing still happen in Studio and on a real phone.

## What This AI Is Good At (and Not Good At)

**Good at**

- **Remembering project state.** Which version is live, which is only built locally, what you rejected and why, per-game rules (for example: "packaging and publishing are separate; never publish without my explicit nod"). This is the single biggest difference from stateless chat models.
- **Doing the work, not describing it.** Writing Luau modules, running Rojo/Lune builds, merging sub-places, auditing a `.rbxl` for hidden admin scripts or leaked asset IDs, generating store icons, preparing listing copy, and delivering files you can download.
- **Parallel production.** Spawning subagents for modeling, copy, numbers and textures at the same time, and calling other free/paid AIs as helpers, then auditing their output before landing it.
- **Verification discipline.** Headless smoke tests (Lune harnesses), readback of published versions, mesh-ID counts after a build, screenshot checks at real phone viewports.
- **Cross-project bookkeeping.** Keeping several games' rules, IDs, Discord links and monetization setups separate instead of mixing them up.

**Not good at**

- **Real-time editing inside Studio.** It works through files and builds; it cannot see your Studio viewport unless you send screenshots.
- **Judging game feel.** Frame rate on a low-end phone, whether a jump "feels right", whether a horror jumpscare lands — these need your device verdict. Treat offline test passes as necessary, never sufficient.
- **Guaranteeing third-party AI output.** When it delegates to other models, arithmetic, licensing and layout errors slip in; insist on the audit step.
- **Unbounded free usage.** Quotas exist; heavy parallel rendering plus packaging on the same machine can run out of memory. Sequence heavy jobs.

## Free Tier and Limits

Muse has a free tier with a weekly usage allowance and, depending on plan, additional token budgets; exact quotas, reset times and paid tiers change — check the subscription/usage screen in the app rather than trusting any number written here. Practical limits that matter for Roblox work:

- The agent's computer is finite (CPU, RAM, disk). Blender renders, video encodes and full game packaging should not all run at once.
- Browser tasks run in a real logged-in browser; account registration is something you do yourself — the agent signs in to existing accounts, it does not create new ones for you.
- Publishing actions (uploading a place, changing a game's public status, spending Robux or money) should always be gated on your explicit approval.

## Best Roblox Workflows

1. **Set the standing rules once.** In the first session, state the non-negotiables: target platforms, age rating, monetization style (Developer Products vs Game Passes), art direction, and process rules such as "discussion is not a build order" and "packaging ≠ publishing". Muse stores these and applies them later; correct it when it drifts.
2. **Spec before code.** For a new game or system, ask for a numbered spec first (systems, numbers, scope tiers P0/P1/P2), strike or reshape items, then say "build all of it". Numbered lists make authorization unambiguous — "do 6 and 8" beats a paragraph.
3. **One sample gate per batch.** For weapons, buildings, UI screens or icons: one sample first, you judge the screenshot, then the batch. This prevents twenty copies of a wrong style.
4. **Split production lines.** Modeling (Blender scripts), copy/numbers, textures/icons and Luau systems in parallel subagents; the main agent audits and integrates. Ask for a single integrated delivery report split into "code-proven / offline-rendered / needs device judgment".
5. **Build and verify for real.** Require a real build artifact (`.rbxl`/`.rbxm`/zip) plus smoke-test output before calling anything done. For Rojo projects, verify mesh IDs and script presence by reading the built file back, not by trusting the build log.
6. **Keep live vs local explicit.** Every status report should name the line and its state: designed, code-complete, locally packed, uploaded, published, public, device-confirmed. Never let "done" blur these.
7. **Use memory deliberately.** After big decisions, confirm the summary Muse saved. If it misremembers (wrong version, wrong link, a rejected feature resurrected), correct it immediately — the correction sticks.

## Prompt Templates

New system, spec-first:

```text
Design a spec for <system> in my Roblox game <name>. Numbered list only:
each item = what it does, key numbers, scope tier (P0/P1/P2).
Constraints: <platforms, age rating, monetization, performance budget>.
Do not build anything yet — I will pick items by number.
```

Batch production with a sample gate:

```text
Make ONE sample of <asset/UI/weapon> first and send a screenshot at
normal zoom. List its flaws yourself. After I approve the sample,
produce the full batch of <N> in parallel, then deliver one zip plus
a report: what is code-proven, what is offline-rendered, what still
needs my device judgment. Do not upload or publish anything.
```

Status audit:

```text
For each of my Roblox lines, report: live version, local version,
what is built but unpublished, and what still needs device testing.
Separate functional gaps from publishing debt and user-only tasks.
Do not re-propose items I previously rejected.
```

## Division of Labor With Other AIs

- **Claude** — architecture, hard Luau code, UI/panel design (English prompts work best).
- **ChatGPT** — premium image generation (icons, thumbnails, key art) and prompt strengthening.
- **DeepSeek** — balance numbers and batch copy; every number gets recalculated before use.
- **Grok** — bulk work and second opinions; verify before adopting.
- **Perplexity** — sourced research on current Roblox policy/API changes.
- **Muse (this agent)** — orchestration, memory, real builds, file delivery, auditing everyone else's output, and remembering what you decided.

## Pitfalls

- **Treating discussion as a build order.** Picking a theme or expanding a scheme is not authorization to build; say explicitly when construction may start.
- **Publishing by momentum.** A finished local build is not a release. Keep "pack" and "publish" as two separate approvals, every time.
- **Trusting offline green lights.** Smoke tests cannot see black panels, reversed language mapping, oversized UI on a real phone, or a new player not receiving their plot. Device-check the first minute of a new player's experience.
- **External AI output landing unaudited.** Other models produce wrong arithmetic, unlicensed assets and portrait-layout bugs. Audit item by item; disclose which AI actually produced what, including failures and fallbacks.
- **Asset visibility traps.** Meshes/audio owned by other accounts may render invisible or silent for players; audio uploaded via Open Cloud needs a Universe Use permission grant before it plays in-game. Verify ownership and permissions before wiring assets in.
- **Memory drift across lines.** Similar games (two horror titles, several tycoons) invite cross-contamination of IDs, links and rules. Name the exact line in every instruction.

## Acceptance Checklist

- [ ] Standing rules (platforms, rating, monetization, publish discipline) stated and confirmed saved
- [ ] Spec numbered and approved before construction started
- [ ] Sample approved before any batch production
- [ ] Real build artifact delivered and read back (scripts, mesh IDs, file size)
- [ ] Smoke tests run; results reported separately from device judgment
- [ ] Live vs local vs unpublished state stated per game line
- [ ] External AI contributions attributed honestly, failures disclosed
- [ ] Nothing uploaded, published or spent without explicit approval
- [ ] Remaining device checks listed with exact retest steps
