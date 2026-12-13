---
name: roblox-tycoon
description: Build, review, reskin or tune Roblox tycoon games that are fun, bring players back the next day, and earn fairly from skins and power-ups. Use for any tycoon design, build, code review, economy, saves, retention or monetisation task.
---

# Roblox Tycoon

A tycoon is good when three things are true:
1. **Fun now.** Every action feels great, and there is always something to do, not only wait.
2. **A reason to come back tomorrow.** Something is waiting, growing or unlocking for the player.
3. **It earns fairly.** Skins and power-ups save time or show off. They never lock out free players.

Patterns here come from what players can see in top tycoons (public listings, badges, passes and
game APIs; see `references/benchmarks.md`) plus standard Roblox practice. Every number is a
**starting target**. Your own playtests and analytics replace it.

**Project override:** if `PROJECT.local.md` exists next to this file, read it first. It holds your
project's decided numbers and rules, and those win over this file.

## Five-prompt build (new game)

A user gets a finished, playable tycoon in **5 messages or fewer**. At most 3 of them answer your
questions; if the first message already describes the idea, ask nothing and build.

| User message | You do |
|---|---|
| 1. The idea | If it names the theme, what the player builds and the hook (or says "you pick"), build now. Otherwise ask round 1. |
| 2–4. Answers (only if needed) | Each round is one message with 1–3 questions. Every question has 2–4 short choices and a recommended default. Stop asking the moment you can build. "Go" or "you pick" means take the defaults and build. |
| Next. Build turn | Build the whole game in one turn (below). |
| Last. Feedback | Fix everything asked in one turn. |

Ask only what changes the game, in this order, skipping what the idea already says:
1. **Theme:** what does the player build or run? (candy factory, space port, pet shop)
2. **Hook:** the one thing that makes it different (co-op, pets, weather, vehicles, a boss).
3. **Look:** cartoon or realistic (`references/feel.md` §4.8).

Each question is one single choice; never pack two questions into one. Pick the paid extras yourself
(fair ones from `references/monetisation.md`) and list them in the build report so the user can change them.

Never ask about prices, numbers, paid extras, code, saves or folder layout. Decide those from the references.

**The build turn** (no check-ins; never spend a user message on "shall I continue?"):
1. Start from the project template if `PROJECT.local.md` names one, else `references/architecture.md`.
   Get code into the game the way the project already does: Rojo files if `default.project.json`
   exists, else the Roblox Studio MCP tools if connected, else paste-ready scripts with where each goes.
2. Config with the full unlock tree (20–30 stations) priced from `references/economy.md`; run
   `references/sim.luau` and retune until it passes.
3. Server services, remotes, saves and receipts that follow the non-negotiable rules below.
4. Plot dressing, lighting (`references/feel.md` §4), HUD with next goal, first-10-seconds guide, sounds.
5. 2–4 fair extras (`references/monetisation.md`), placed at moments of need.
6. Run the checks (selene, stylua, luau-lsp, sim). End with what was built, how to playtest it in
   Studio, what still needs a Studio test, and one question: "What should change?"

## Compelling, not compulsive

Most tycoon players are under 13. Build hooks that respect them:
- Yes: clear goals, fair surprise rewards, offline earnings, streaks, co-op, collections.
- No: paid random items (loot boxes), countdown pressure on paid offers, pay-to-progress walls,
  rewards for off-platform actions. These break Roblox policy (`references/monetisation.md` §8)
  and parents' trust.
- If the user asks for a paid random item (mystery box, gacha, crate for Robux): do not design it and
  do not offer to build it later. Say why in one line, then give the same price as a see-before-you-buy
  item (the player sees exactly what they get).
- No paid offer that rotates (daily or weekly), is sold as "today only", or is framed as a gamble. Free
  rotating rewards are fine; paid ones are pressure.
- Robux never buys a random roll, even indirectly: no pass or product that grants free crates, spins
  or rerolls. Random rewards stay earned with in-game cash or play time.

## Non-negotiable rules

1. The server owns cash, prices, ownership and position. Clients send **intent only**.
2. Every remote handler checks type, rate, ownership and distance before any change.
3. Every number lives in one Config module. Code never hard-codes prices.
4. Saves are session-locked (ProfileStore). A dev product counts as granted only once it is saved.
5. The first purchase comes within 10 s of spawn. No wait in run 1 is over 3 min (prove it with
   `references/sim.luau`).
6. A free player can finish run 1 in the target time.

## Anti-patterns (each one kills retention)

| Anti-pattern | Limit |
|---|---|
| A long wait in run 1 | none over 3 min; most under 1 min |
| Text tutorial | arrows, glowing buttons, beams only |
| Walking between buttons | under 5 s |
| A second currency before minute 10 | no |
| A purchase prompt on spawn or in the tutorial | no |
| A plot that looks empty or dead at the start | dress it; show the silhouettes of what's coming |
| A rebirth that looks the same afterwards | every rebirth changes the world visibly |
| Pure idle with nothing to do | add active earning, 1.5–2x idle (`references/feel.md` §C) |

## Where things are (read only what the task needs)

| Need | File |
|---|---|
| Folder layout, boot, purchase code, plots, co-op, conveyor | `references/architecture.md` (§1, §2, §6, §7) |
| Saves, migration, auto-save | `references/saves.md` (§5) |
| Economy formulas, payback targets, rebirth math | `references/economy.md` (§3) + `references/sim.luau` |
| Game feel, next-goal UI, surprise rewards, active play, visual polish | `references/feel.md` (§4, §C) |
| Realistic look that stays readable (light, sky, materials, scale, phones) | `references/feel.md` (§4.8) |
| Writing any Luau: strict types, deprecated APIs, remotes, hot paths, module shape | `references/luau.md` |
| Return hooks, rebirth, collections, social, discovery, LiveOps, metrics | `references/retention.md` (§11) |
| Skins, power-ups, receipts, game passes, placement, policy | `references/monetisation.md` (§8) |
| Agent team, lanes, prompts, creative judgment, solo flow, ECC | `references/team.md` (§10, §12–§16) |
| What top tycoons actually do (with sources) | `references/benchmarks.md` (§18, §19) |
| Common bugs and fixes | `references/troubleshooting.md` (§20) |

## Optional: the agent team

The skill works alone. For multi-lane work (a new game, a big feature, a full review), a team helps. The agents come from [agency-agents](https://github.com/msitarzewski/agency-agents) (MIT), game-dev
and engineering divisions. Install them once with `team.txt`:

```bash
git clone https://github.com/msitarzewski/agency-agents.git && cd agency-agents
./scripts/install.sh --tool claude-code --agents-file <path-to>/roblox-tycoon/team.txt
```

| Lane | Agent (`subagent_type`) | Owns | Group |
|---|---|---|---|
| Producer | Studio Producer | scope, priorities, decision log, ship call | Lead |
| Game design | Game Designer | core loop, unlock tree, fun test | Design |
| Economy | Economy Designer | Config prices, `sim.luau`, rebirth math | Design |
| Plot layout | Level Designer | plot flow, sightlines, walking time | Design |
| Theme and names | Narrative Designer | theme, station names, store copy | Design |
| Server code | Roblox Systems Scripter | services, remotes, saves, receipts | Build |
| Retention and money design | Roblox Experience Designer | return hooks, passes, products, offers | Build |
| Skins | Roblox Avatar Creator | skin and UGC specs, trails, pets | Build |
| UI | UI Designer | HUD, shop, prompts, mobile layout | Build |
| Look | Technical Artist | lighting rig, materials, VFX, juice | Build |
| Sound | Game Audio Engineer | purchase sound, music, mix | Build |
| Data | Analytics Reporter | funnel, economy and offer events, D1/D7 | Build |
| Security | Application Security Engineer | remote audit, exploit cases (read-only) | Verify |
| Performance | Performance Benchmarker | mobile fps, memory, part budgets (read-only) | Verify |
| QA | Evidence Collector | ship checklist with evidence (read-only) | Verify |
| Release gate | Reality Checker | "is it actually ready?" verdict (read-only) | Verify |
| Code review | Code Reviewer | every diff before merge (read-only) | Verify |
| Accessibility | Accessibility Auditor | text size, contrast, controls (read-only) | Verify |

**How to run it when this skill loads:**
1. Check that the agents are installed (`ls ~/.claude/agents/**/roblox-systems-scripter.md`). If
   they are missing, show the install command above and fall back to `general-purpose` agents
   briefed with the lane row and the prompts in `references/team.md` §15.
2. Pick the lanes the task needs. **New game kickoff:** all Design lanes, then all Build lanes.
   **Feature:** its design lane + its build lanes + Code review + QA. **Review:** the Verify lanes only.
3. Launch every independent lane **in one message, in parallel** (one Agent call per lane). Lanes
   that touch the same file run one after another. Split work by file, not by role.
4. Brief each agent with: the task, its lane row, the files it may edit, the reference file to
   read, and "report files changed, what ran, how to test".
5. Verify lanes never edit. A change merges only after Code review passes and the check
   (lint/type/sim) actually ran. One agent at a time edits the open Studio place.
6. Report per lane: files changed, what ran, open risks. No transcripts.

Cost guard: a full 18-lane run is expensive. Launch only the lanes the task needs; say which you
picked and why.

### Optional: run the team on ruflo

If [ruflo](https://github.com/ruvnet/ruflo) tools are already in the session, you may run the picked
lanes as one ruflo swarm (same lanes, file ownership and Verify gate) and store decisions in its
memory. Run each lane in ruflo or as an Agent call, never both. Never install ruflo yourself.

## Optional: project graph (graphify)

If the game project already has `graphify-out/graph.json`, answer "where is X / what calls Y / what
breaks if I change Z" with `graphify query "<question>"` first and read files only for what it
missed; give agents the query output instead of whole files. If the graph is stale, `graphify update .`
(code only, no model, about a second) refreshes it. Do not build a graph or install git hooks unless
the user asks.

## Companion skills (use them when installed)

Call each one with the Skill tool at the moment shown. If one is missing, skip it and say so.

| Moment | Skill | What it adds |
|---|---|---|
| Big feature, before any build (a new game uses the five-prompt build instead) | `superpowers:brainstorming`, then `superpowers:writing-plans` | the idea is pinned down and the plan written before the team starts |
| Money, saves, receipts, economy math | `superpowers:test-driven-development` | a failing test first for every risky rule |
| A bug | `superpowers:systematic-debugging` | root cause before any fix |
| Several independent lanes | `superpowers:dispatching-parallel-agents` | how to brief and merge parallel agents |
| Before saying "done" | `superpowers:verification-before-completion` | proof that the check actually ran |
| A diff is ready | `superpowers:requesting-code-review` or `ecc:code-review` | an independent review pass |
| Planning, gates, long sessions | `ecc:plan`, `ecc:quality-gate`, `ecc:verification-loop`, `ecc:security-scan`, `ecc:save-session` / `ecc:resume-session` | plan files, quality gates, a security pass, picking work back up |
| A game-dev question outside the roster above (AI, networking, live-ops, localization) | `game-dev-team` | routes to its `gs-*` specialists. Those agents must be installed; if they are not, use the roster above |
| HUD, shop, menus, and the game's web or store page | `unslop:unslop` | removes the "AI look". It is built for web UI: run it fully on web pages, and apply its rules to Roblox UI (below) |

**Unslop rules for Roblox UI** (from `unslop:unslop`; keep its credit: Damir Sokolovsky, CC BY 4.0):
- One bright element per screen (the price, the next goal or the hero item). Everything else is quiet.
- No glow, gradient or stroke on every frame; no emoji labels; no "NEW ✨" badges everywhere.
- One spacing scale (for example 4/8/12/16/24 px) and one corner radius across all frames.
- Plain, short copy: "Buy Candy Factory — $1,200", not "🔥 UNLOCK EPIC FACTORY NOW!! 🔥".
- Two fonts at most; numbers in a tabular or monospace style so counters don't jump.

## Metrics targets (Creator Dashboard -> Analytics)

| Band | D1 | D7 | Verdict |
|---|---|---|---|
| Fail | < 9.4 % | < 1.1 % | Fix the game before you build more content |
| Pass (median) | ≥ 11.5 % | ≥ 1.6 % | Keep going |
| Good (P75) | ≥ 13.5 % | ≥ 2.8 % | Scale content and updates |
| Hit (P90) | ≥ 18.2 % | ≥ 5.2 % | Chart candidate |

When a number is low, **measure before you build**: funnel events (`references/retention.md` §11) show
the exact step where players leave. Fix that step before adding any content. Then look here:
- **D1 low:** the first 10 minutes (funnel step drop, longest wait, the first reveal moment) and
  a reason to come back tomorrow (end-of-session teaser, offline earnings, streak). More content
  rarely fixes D1.
- **D7 low:** return hooks (streak, offline, weekly event) and the rebirth payoff.
- **Session length short:** dead time between purchases, and nothing to do while waiting.
- **Conversion low:** where the offers appear, not what they cost. Offer at the moment of need.

## Ship checklist

1. Every remote validates type, rate, ownership and distance. No client-trusted numbers.
2. Join, leave, rejoin, fast server hop and shutdown: data survives.
3. `ProcessReceipt` is idempotent and returns Granted only after the save. Passes are re-checked on join.
4. `sim.luau`: no wait over target; first purchase within 10 s.
5. Plot release resets cleanly. 2 players plus a co-op guest join and leave cleanly; a full server never kicks.
6. Mobile: 60 fps on a mid phone; HUD readable at 375 px wide; buttons ≥ 44 px.
7. StreamingEnabled on; emitter and part budgets met; no memory growth over 30 min.
8. Analytics funnel, economy and offer events show in the dashboard.
9. Thumbnail, icon, title and description final; Experience Questionnaire done honestly.
10. selene, stylua and luau-lsp clean; a 15-min playtest by someone who never saw the game.

## Verification status

The snippets are written against the documented Roblox and ProfileStore APIs. **None is verified
in Studio yet.** Before you rely on one, check these names in Studio or the docs: ProfileStore
`OnAfterSave`, `LinearVelocity` Line mode, `PolicyService` fields, `AnalyticsService` event methods.
After checking, mark each one `verified YYYY-MM-DD` here.
