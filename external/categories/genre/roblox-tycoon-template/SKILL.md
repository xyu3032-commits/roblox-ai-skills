---
name: roblox-tycoon-template
description: A practical build plan for a server-authoritative Roblox dropper, conveyor, and collector tycoon with persistence, monetization, and rebirths.
---

## When to Use

- Use this skill when planning or building a Roblox tycoon where players claim plots, buy pads, produce collectible drops, and reset progress for rebirths.
- Treat it as a small-team production template: ship one complete plot loop first, then add persistence, monetization, and content.
- Keep currency, purchases, ownership, earnings, rebirths, and saved progress authoritative on the server.
- Decide early whether plots are solo instances or shared team bases; the team variant changes ownership and saving rules.

## Core Loop

1. A player joins, loads a validated profile, and claims an available plot.
2. The server restores the player’s purchased layout by cloning unlocked objects from a plot template.
3. The player earns starting cash, buys a first dropper, and watches drops travel to a collector.
4. Each collected drop awards cash based on its tier and the player’s multipliers.
5. The player buys pads to unlock better droppers, conveyors, and production upgrades.
6. The player reaches a rebirth requirement, confirms the reset, and receives a permanent multiplier or other persistent reward.
7. The player returns later and receives capped offline earnings based on saved production.
8. On leave, the server saves progress, clears the plot, and makes it available to another player.

## Systems Checklist

### MVP

- [ ] Create a fixed set of plots, each with a spawn point, claim marker, template, and owner state.
- [ ] Claim the first unowned plot on join; show its owner and disable other players’ purchase pads.
- [ ] On player removal, save first, clear owner state, destroy runtime objects, and reset the plot to its template state.
- [ ] Add one dropper, one conveyor, one collector, starting cash, and a visible cash display.
- [ ] Implement pad prerequisites and one-time purchases on the server.
- [ ] Award drop value only when a server-tracked drop reaches its owner’s collector.
- [ ] Add leaderstats with an `IntValue` named `Cash`; mirror server state into it for display.
- [ ] Validate a complete new-player loop and plot reuse before adding more content.

### v1

- [ ] Add at least three dropper tiers and clear pad unlock chains.
- [ ] Add persistent bought-item IDs, cash, rebirth count, and last-seen timestamp.
- [ ] Add a safe profile load path, session lock, periodic autosave, and save-on-leave handling.
- [ ] Add a rebirth screen with a server-checked requirement and an explicit confirmation step.
- [ ] Add offline earnings with a cap, a defined rate, and clear UI showing the calculation.
- [ ] Add gamepasses for 2x cash, auto-collect, and an offline earnings boost.
- [ ] Add purchase prompts and receipt handling for any developer products.
- [ ] Set a per-plot part budget and profile with several clients on a low-end mobile device.

### live-ops

- [ ] Add new dropper tiers by extending data tables, not duplicating purchase logic.
- [ ] Track pad purchases, rebirths, session length, and drop collections without logging personal data.
- [ ] Add timed events or limited upgrades only after checking their effect on first-rebirth pacing.
- [ ] Test balance changes against existing profiles and keep saved item IDs backward compatible.
- [ ] Review gamepass ownership, developer-product receipts, and DataStore error rates after each release.
- [ ] Keep a documented rollback value for rebirth requirements, costs, and offline caps.

## Numerical Anchors

| System | Starting anchor | Formula or target |
|---|---:|---|
| Starting cash | $25 | Enough for the first pad; avoid buying the first dropper automatically. |
| First purchase | 15–45 seconds | `time = first_pad_cost / starting_cash_rate`; target under 60 seconds. |
| First dropper | $25 | Starter drop value $1 every 2 seconds; first upgrade should quickly beat idle waiting. |
| Dropper tier cost | $25, $100, $450, $2,200 | `cost(n) = round(cost(1) * 1.20^(n-1) * tier_factor)`; tune tier factors around milestone pads. |
| General upgrade curve | 1.15–1.25x | `cost_next = round(cost_current * 1.20)`; use 1.15x for frequent small buys and 1.25x for major tiers. |
| Drop value curve | $1, $3, $9, $27 | `value(tier) = base_value * 3^(tier-1)`; reduce the ratio if cash growth outruns pad costs. |
| Drop interval | 2.0 seconds | `drops_per_second = 1 / interval`; avoid intervals below 0.5 seconds per dropper. |
| Collector award | $1 per starter drop | `award = base_drop_value * rebirth_multiplier * gamepass_multiplier * upgrade_multiplier`; round once at the end. |
| First rebirth target | 2–4 hours of active play | Measure a fresh account from join to requirement; lower costs or raise late-tier income if it exceeds 4 hours. |
| Rebirth requirement | $250,000 | `requirement(r) = 250000 * 2.5^r`; adjust after measuring the first rebirth, not by guessing late-game rates. |
| Rebirth cash multiplier | +25% per rebirth | `multiplier(r) = 1 + 0.25*r`; cap or soften growth if it invalidates early progression. |
| Offline earnings | 25% of saved income rate | `offline_cash = min(elapsed_seconds, 8 hours) * saved_cash_per_second * 0.25`; calculate once at load. |
| Offline boost pass | 2x offline rate | `offline_rate = 0.25 * pass_multiplier`; keep the same 8-hour cap. |
| Autosave interval | 60 seconds | Save with `UpdateAsync`; stagger player saves to avoid simultaneous write spikes. |
| Session lock lease | 180 seconds | Refresh the lock during play; reject a second active session until the lease expires or is safely released. |
| Gamepass price anchors | 2x cash: 399–499 R$, auto-collect: 249–399 R$, offline boost: 149–299 R$ | Confirm the final price in the creator dashboard and evaluate conversion after launch. |
| Plot part budget | 300–500 BaseParts | Count cloned machinery, decorations, and effects together; keep a simple plot under 500 parts. |
| Mobile lighting budget | 0–2 local lights per plot | Prefer baked-looking materials and a small number of lights; avoid many shadow-casting lights. |

- Treat these values as a first playable balance pass, then measure actual play sessions.
- Use a single currency calculation path so drop awards, offline earnings, and purchase checks agree.
- If drops are worth fractional cash, store integer currency in the profile and round at a defined boundary.

## Luau Architecture

- `ReplicatedStorage/Shared/TycoonConfig`: item IDs, costs, prerequisites, drop values, and intervals.
- `ReplicatedStorage/Remotes`: purchase requests, rebirth requests, and server-to-client state updates.
- `ServerScriptService/Services/ProfileService`: load, validate, lock, autosave, and release player profiles.
- `ServerScriptService/Services/PlotService`: claim, build, reset, and release plots.
- `ServerScriptService/Services/EconomyService`: cash awards, costs, multipliers, and rebirth rules.
- `ServerScriptService/Services/DropService`: spawn drops, track ownership, detect collection, and clean up.
- `ServerScriptService/Services/MonetizationService`: pass ownership checks and developer-product receipts.
- `StarterGui`: cash, pad prompts, rebirth confirmation, offline earnings summary, and purchase feedback.
- Keep plot templates and unlockable models in `ServerStorage`; clone only unlocked models into a claimed plot.
- Save stable item IDs and progression values, not serialized Instances or arbitrary workspace paths.
- Store bought item IDs as a set or sorted list; validate every ID against the current config when loading.
- Set leaderstats on the server and update `Cash` whenever the authoritative profile changes.
- Use `MarketplaceService:UserOwnsGamePassAsync()` for pass checks; cache results per player for the session.
- Use `MarketplaceService.ProcessReceipt` for developer products, and make receipt handling idempotent.

A minimal profile shape:

```lua
local defaultProfile = {
    Cash = 25,
    Rebirths = 0,
    Bought = {},
    LastSeen = 0,
    Session = { Id = "", ExpiresAt = 0 },
}
```

- Use `DataStoreService:GetDataStore()` for player profiles and `UpdateAsync()` for atomic profile updates and lock acquisition.
- On load, acquire a session lock with a unique server-session ID and expiry; if another unexpired ID owns it, retry briefly or fail cleanly.
- Refresh the lease during autosaves. Release it with `UpdateAsync()` only if the stored session ID still matches.
- If loading fails, do not create a blank profile and later overwrite the player’s real save; show a retry or safe join error.
- Save `LastSeen` on a successful save, then calculate offline time as `clamp(now - LastSeen, 0, cap)`.
- Never allow a client to submit cash, drop value, purchase cost, ownership, or rebirth count.
- Validate remote arguments, plot ownership, pad ID, prerequisites, price, and balance on every purchase request.
- Rate-limit purchase and rebirth requests per player; return a clear server result for the UI to display.

RemoteEvent list:

- `RequestPurchase(padId)`: client asks to buy; server checks ownership, requirements, and cash.
- `RequestRebirth()`: client asks to rebirth; server checks requirement and resets eligible progress.
- `StateUpdate(state)`: server sends cash, bought IDs, multipliers, and rebirth result to that player.
- `OfflineSummary(amount, elapsedSeconds)`: server reports the already-awarded offline amount for display.

- For physical drops, use small unanchored parts with server-owned movement where practical, a short lifetime, and collision groups that prevent player interference.
- For fake drops, keep them anchored and animate with `TweenService`; award only from a server timer or server overlap check, never from a client tween completion.
- Use physical drops for a small number of visible, interactive items; use tweened drops for predictable performance at higher throughput.
- Keep the collector’s server check tied to the drop’s plot and owner. A drop from one plot must never pay another plot’s owner.
- Clone plot templates for each claim and rebuild from saved IDs on load; do not try to save every part’s position and property.
- A team tycoon can share plot ownership and team cash, but define who may buy, who receives rebirth credit, and how disconnects affect the team before implementation.

## Pitfalls

- `Touched` can fire multiple times or from many character limbs; mark a drop collected before awarding and destroying it.
- Network ownership can make unanchored drop motion client-influenced; do not use client physics as proof that a drop reached a collector.
- A tween ending on the client is not a trustworthy purchase or collection event.
- A player leaving during a save can race with a later save; serialize saves per profile and verify the session ID on every write.
- DataStore calls can fail or throttle; use `pcall`, bounded retries with backoff, and a dirty flag rather than saving every cash tick.
- Studio API access and published experience permissions affect DataStore behavior; test persistence in a published test place as well as Studio.
- `PlayerRemoving` and server shutdown can happen close together; make saves idempotent and use `BindToClose` for a bounded final save pass.
- `MarketplaceService` ownership checks can fail temporarily; handle errors without granting a pass permanently or blocking ordinary play.
- Do not grant developer products from a client prompt callback; grant them through `ProcessReceipt` and persist receipt IDs or equivalent idempotency state.
- Destroying and recloning a whole plot on every pad purchase can cause stutter; clone only the newly unlocked model and track runtime instances.
- StreamingEnabled can make distant plot parts unavailable to clients; keep purchase validation and plot state on the server.
- Too many unanchored drops, particle emitters, point lights, and shadow-casting lights can hurt mobile frame rate.
- Avoid one server loop per drop; use a shared update loop, short lifetimes, and a hard cap on active drops per plot.
- Do not infer pad ownership from visible transparency or collision settings; store purchased IDs in server state.
- Leaderstats are a display surface, not the profile authority; ignore client attempts to change replicated values.

## Launch Checklist

- [ ] A new player can claim a plot, buy the first dropper in under 60 seconds, collect cash, and buy a second item.
- [ ] Leaving clears all plot runtime objects and ownership; a second player can claim the same plot cleanly.
- [ ] Rejoining restores bought items and cash without duplicating pads or dropping saved progress.
- [ ] A failed load does not overwrite an existing profile with defaults.
- [ ] Autosaves are staggered, writes are protected with `pcall`, and the session lock prevents two active servers from writing the same profile.
- [ ] Offline earnings display the elapsed time, apply the configured rate, and stop at the cap.
- [ ] Pass benefits are granted only after server ownership checks; product grants are receipt-driven and idempotent.
- [ ] All purchase, rebirth, and collection awards are checked on the server.
- [ ] A mobile device can run a full plot with the target part and light budgets.
- [ ] The first rebirth has been timed by a tester from a fresh profile and falls within the chosen target range.
- [ ] Saved item IDs remain readable after a content update or removed item.
- [ ] Production DataStore names and monetization IDs are configured separately from test values.

## Acceptance Tests

- [ ] In Studio with two players, each player claims a different plot and cannot buy from the other player’s pads.
- [ ] After a player leaves, verify their plot has no drops, unlocked models, owner label, or stale purchase state.
- [ ] Rejoin the same player and verify the saved cash and purchased item IDs rebuild exactly once.
- [ ] Send an invalid pad ID and a valid pad ID from another player’s plot; verify both requests are rejected without changing cash.
- [ ] Send concurrent purchase requests for the same pad; verify it is granted once and cash is deducted once.
- [ ] Attempt to collect a drop from another plot; verify no currency is awarded.
- [ ] Force repeated collector touches on one drop; verify it awards exactly once.
- [ ] Change a client-side leaderstats value; verify server cash and purchase eligibility do not change.
- [ ] Use a fresh profile and time the first pad purchase; verify it occurs before 60 seconds under normal play.
- [ ] Play to the first rebirth on a fresh profile; verify the target time and multiplier match the configured balance.
- [ ] Rebirth at the requirement, then verify cash and eligible plot unlocks reset while rebirth count and permanent rewards persist.
- [ ] Disconnect for less than and more than the offline cap; verify earnings use the configured rate and never exceed the cap.
- [ ] Simulate a DataStore load or save error; verify the player is not silently saved over with defaults.
- [ ] Join the same profile from two server sessions in a test setup; verify only the lock holder can save.
- [ ] Verify an owned pass grants its benefit after a successful ownership check and an unowned pass does not.
- [ ] Process a developer-product receipt more than once in a test path; verify the product reward is applied once.
- [ ] Profile a full plot on a low-end mobile device; verify part count stays within budget and frame rate remains playable.