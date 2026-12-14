---
name: roblox-simulator-template
description: A complete starter template for building a Roblox simulator / incremental game from zero to launch.
---

## When to Use
- Use this template when starting a brand-new Roblox simulator project from scratch.
- Ideal for games with clicker core, auto-income, upgrades, pets, zones, rebirth, codes, and shop systems.
- Suited for teams aiming for a polished launch with data persistence, anti-cheat, and mobile-friendly UI.
- Great for iterating on numerical tuning with clear anchors and a scalable architecture.

## Core Loop
- Player session: join -> load profile -> render UI -> click/tap -> earn base currency (BASE) as 1 per click, scalable with upgrades.
- Upgrades: purchases increase click power, auto income, and multipliers.
- Auto income ticks every 1 second, scaling with level and zone multipliers.
- Zones gate progression: progress to new zones by spending zone-cost currency, unlocking new eggs and pets.
- Egg hatch: spend eggs to obtain pets with rarity odds; equip slots provide bonus boosts.
- Prestige / rebirth: when currency hits the rebirth threshold, reset currency but grant a permanent multiplier buff.
- Daily & playtime rewards: incentivize daily return and long play sessions.
- Codes: redeem to grant currency, boosts, or limited items.
- Leaderboards: track top currency, total rebirths, or pets owned.
- Trading (with anti-scam rules): players can trade limited items with safeguards.
- Offline earnings: compute offline earnings up to a cap when offline, then autosave on disconnect.
- Session autosave: frequent autosaves with DataStore profile and session locking to prevent race conditions.
- Mobile portrait UI: clean vertical layout with large tappable areas.

## Systems Checklist
- [ ] Core Currency System
  - [ ] Base currency (BASE) name, symbol, and digits
  - [ ] Suffix formatting: K, M, B, T for large numbers
  - [ ] Formatting function: formatBig(n) supports values beyond 2^53 safely
  - [ ] Currency cap safeguards to prevent overflow
- [ ] Click Power Upgrades
  - [ ] Base click value = 1
  - [ ] Upgrade cost growth factor = 1.15x per tier
  - [ ] Maximum affordable tier per zone
  - [ ] Display per-click value in UI
- [ ] Auto Income Upgrades
  - [ ] Initial auto income = 0.25/sec
  - [ ] Growth factor per tier = 1.18x
  - [ ] Soft caps at high tiers with diminishing returns
- [ ] Multiplier Upgrades
  - [ ] Multiplier base = 1.0x
  - [ ] Each tier adds +0.15x to multiplier
  - [ ] Display current multiplier separately from base currency
- [ ] Zones / World progression
  - [ ] Zone 1 cost = 1000 BASE
  - [ ] Zone 2 cost = 5000 BASE, zone scaling factor 2.0x
  - [ ] Zone 3 cost = 20,000 BASE, zone scaling factor 2.0x
  - [ ] Zone unlock: new eggs, new pets, new quests
- [ ] Eggs & Pets
  - [ ] Egg prices per zone: Zone1 200, Zone2 1,000, Zone3 5,000
  - [ ] Rarity odds: Common 60%, Uncommon 25%, Rare 10%, Epic 4%, Legendary 1%
  - [ ] Hatch rate per egg: 1 attempt per hatch, 5 hatches per 10 seconds
  - [ ] Equip slots: 4 slots for pets, with 1 extra fusion slot
  - [ ] Fusion/Evolution: combine 3 same-tier pets to upgrade to next tier 20% success
- [ ] Pets / Companions
  - [ ] Pets grant passive bonuses (e.g., +0.05x per equipped pet)
  - [ ] Pet limit per account: 20 owned, 4 equipped simultaneously
  - [ ] Pet rendering budget: cap 40 active pet instances per client to limit lag
- [ ] Trading System
  - [ ] Trade offers with item encumbrance and timer
  - [ ] Anti-scam rules: require both players to accept, confirm item existence, and log trades
  - [ ] Trading cooldowns: 60s between trades per player
- [ ] Quests
  - [ ] Daily/weekly quests with rewards
  - [ ] Progression tracking and UI indicators
  - [ ] Pseudo-quest timer to prevent abuse
- [ ] Daily Rewards
  - [ ] 24h cycle with streak bonuses
  - [ ] First-join daily reward = 50 BASE
  - [ ] Streak bonus: +10 BASE per day up to 7 days
- [ ] Playtime Rewards
  - [ ] 30-minute milestone grants 25 BASE
  - [ ] 1-hour milestone grants 60 BASE
- [ ] Codes
  - [ ] 20+ redeem codes at launch
  - [ ] Each code grants currency or boosts
  - [ ] Codes expire after 90 days or per-season
- [ ] Leaderboards
  - [ ] Top 100 players by currency
  - [ ] Top 50 players by total rebirths
  - [ ] Reset schedule per season
- [ ] Developer Products / Game Passes
  - [ ] 2x Boost for 5 minutes
  - [ ] Auto-Clicker for 10 minutes
  - [ ] VIP status with cosmetic and small currency bonus
- [ ] Offline Earnings
  - [ ] Offline cap hours: 8 hours
  - [ ] Offline rate: 0.2x of per-second auto income
  - [ ] Autosave triggers during disconnect or on exit
- [ ] Session DataStore & Autosave
  - [ ] Profile-based DataStore with locking
  - [ ] Autosave every 60 seconds during play
  - [ ] Session locking to avoid double-join conflicts
- [ ] Number Formatting & Big Numbers
  - [ ] K/M/B/T suffixes
  - [ ] Big-number formatting function for UI and logs
  - [ ] Graceful fallback for float precision when formatting
- [ ] Anti-Cheat & Server Authority
  - [ ] Server-authoritative currency validation
  - [ ] Click rate cap: 10 clicks per second per player
  - [ ] Remote throttling for burst actions
  - [ ] RemoteEvent validation: event names, argument types, and ranges
- [ ] Retention Hooks
  - [ ] Onboarding within first 60 seconds: show tutorial prompts
  - [ ] Goal ladder with milestones: every 2 hours of play
- [ ] UI / Mobile
  - [ ] Portrait-first UI for mobile
  - [ ] Responsive layout for 720p and 1080p
  - [ ] Large tap targets and accessible color contrast
- [ ] Performance & Rendering
  - [ ] Limit pet instances to 40 per client
  - [ ] Particle systems: cap at 50 active emitters
  - [ ] StreamingEnabled optimization and region loading
- [ ] Data & Persistence
  - [ ] DataStoreService for profile data
  - [ ] MemoryStoreService for cross-server caching (optional)
  - [ ] CollectionService for tagging interactive objects
- [ ] Security & Compliance
  - [ ] Avoid exploits via RemoteEvent argument checks
  - [ ] Validate purchases with MarketplaceService.ProcessReceipt
  - [ ] Anti-duplication for currency and items

## Numerical Anchors
- Base click value: 1 BASE
- Click power upgrade cost growth factor: 1.15x per tier
- Auto income per second (initial): 0.25 BASE
- Auto income upgrade growth factor: 1.18x per tier
- Multiplier upgrade growth: +0.15x per tier (multiplicative)
- Zone 1 price: 1,000 BASE
- Zone 2 price: 5,000 BASE
- Zone 3 price: 20,000 BASE
- Zone unlock multiplier: zone multiplier 1.25x for zone gaps
- Egg prices per zone: Zone1 200 BASE, Zone2 1,000 BASE, Zone3 5,000 BASE
- Rarity odds: Common 60%, Uncommon 25%, Rare 10%, Epic 4%, Legendary 1%
- Hatch rate: 1 attempt per 2 seconds per egg
- Pets cap owned: 20, equip 4
- Fusion success rate: 20% for 3 same-tier pets
- Rebirth requirement scaling: required currency = 1,000 * (1.5)^(rebirths-1)
- Rebirth multiplier grant: +0.25x permanent per rebirth
- Offline earnings cap: 8 hours max
- Offline rate: 0.2x of per-second auto income, applied over elapsed offline seconds
- Daily reward base: 50 BASE
- Daily streak step: +10 BASE per day up to 7-day cap
- Playtime reward: 30 minutes -> 25 BASE; 1 hour -> 60 BASE
- Codes: 20 active codes at launch
- Leaderboard size: Top 100 currency; Top 50 rebirths
- Robux boosts: 2x boost = 50 Robux; Auto-clicker = 100 Robux; VIP = 200 Robux
- Instance budget: pets <= 40, particles <= 50 per client
- Performance budgets: 60fps, 120ms render latency cap on mobile
- DataStore autosave: 60 seconds; session lock timeout 10 seconds
- Security thresholds: click rate cap 10 cps; remote throttle 5x burst

- Big-number formatting example:
  - 1,234 -> "1.23k"
  - 1,234,567 -> "1.23M"
  - 1,234,567,890,123 -> "1.23T"

- Target time-to-first-rebirth
  - Target: achieve first rebirth within 2 hours (7,200 seconds) of active play
  - KPI: if not achieved by 7,200 seconds, trigger onboarding nudges

## Luau Architecture & Anti-Cheat

- **Module split**: `ReplicatedStorage/Shared` (config tables: upgrades, eggs, zones, codes; number formatter), `ServerScriptService/Services` (ProfileService, CurrencyService, EggService, TradeService, ShopService), `StarterPlayerScripts/Client` (UI controllers, click input, pet rendering). Shared config is read-only data; every mutation lives server-side.
- **Remote surface** (keep it small, one RemoteEvent per verb, all rate-limited per player):
  - `Click` — client sends nothing but the fire; server computes gain. Cap 10/sec, burst bucket 15; excess fires are dropped silently, never queued.
  - `BuyUpgrade(trackId)`, `HatchEgg(eggId, count)`, `EquipPet(petUid)`, `UnlockZone(zoneId)`, `Rebirth()`, `RedeemCode(string)` — each validated for type, range, ownership, and sufficient balance before any state change; 2-5 calls/sec each.
  - Server-to-client state sync via one `ProfileChanged` event carrying deltas, or replicated attributes for currency; never let the client write currency attributes.
- **Server-authoritative economy**: the client never sends amounts. Click gain = `base * clickTier * multiplier * petBonus * boost`, computed from server profile state. Auto income accrues on a server 1-second tick, not from client timers. Any remote argument that looks like a currency amount is a design bug.
- **Profile persistence**: one DataStore key per player (`Player_<UserId>`), session-locked (lock field with job id + timestamp, steal only after 60s stale), autosave every 60s with jitter, save on `PlayerRemoving` and `BindToClose`. Version the schema (`_v` field) and migrate on load; reconcile missing fields against defaults instead of wiping.
- **Purchases**: single `MarketplaceService.ProcessReceipt` handler; check `PurchaseId` against a processed-ids ring in the profile (keep last 50) for idempotency, grant, save, and only then return `PurchaseGranted`. Gamepasses checked with `UserOwnsGamePassAsync` on join and cached.
- **Big numbers**: Luau numbers are doubles; integers lose precision past 2^53 (~9e15). If your economy passes ~1e15, store currency as `{mantissa, exponent}` pairs or cap design below 1e15 and lean on rebirth resets. Format with K/M/B/T/Qa/Qi suffixes from the same shared formatter everywhere.
- **Trading atomicity**: two-phase commit — both players lock offers, server re-validates ownership of every pet uid at confirm time, swaps in one server step, writes both profiles, logs the trade. Any disconnect mid-trade aborts with no changes. 60s cooldown, max 6 items per side.
- **Abuse thresholds**: flag accounts earning >3x the theoretical max income rate for their tier; shadow-cap their gains and log for review instead of auto-banning on first offense (false positives from lag bursts are common).

## Pitfalls

- **Trusting client currency or click counts**: the #1 simulator exploit. If the client can state an amount, it will state 1e30.
- **DataStore throttling at scale**: autosaving every player every 60s in a 50-player server is fine; saving on every click is not. Batch, jitter, and never `SetAsync` inside a click handler.
- **Float precision surprises**: costs computed as `base * 1.15^tier` drift; round costs to integers server-side and display the server's number, not a client recomputation.
- **Pet instance lag**: 4 equipped pets x 50 players = 200 animated models. Cap rendered pets per client (~40), use simple rigs, no per-pet physics, `StreamingEnabled` on.
- **Trade duping**: validating offers at offer-time instead of confirm-time lets players dupe by trading the same pet twice. Re-validate at commit.
- **Code abuse**: codes are public the minute they ship; make each code single-use per account server-side and budget total code payout (<5% of first-hour earnings).
- **Rebirth soft-lock**: if rebirth resets zone access but zone 2 costs more than a fresh run earns before boredom, players quit. First rebirth should make the second run visibly faster within 5 minutes.
- **Egg odds compliance**: paid random items require displaying odds; show the exact percentages (60/25/10/4/1) in the hatch UI and keep server roll weights identical to displayed weights.
- **Offline earnings exploits**: compute from server timestamps stored in the profile, cap at 8h, and clamp negative elapsed time (clock skew) to zero.

## Launch Checklist

- [ ] Icon + 3 thumbnails showing click target, pets, and a late zone; title states the fantasy in <= 5 words.
- [ ] Age rating / questionnaire completed; paid random items (eggs) declared with odds display in UI.
- [ ] Developer products created and ids in shared config: 2x boost 50 R$, auto-clicker 100 R$, VIP pass 200 R$; test purchase on a second account end-to-end.
- [ ] 20 launch codes active, each single-use per account, total payout budgeted.
- [ ] Analytics events wired: first_click, first_upgrade, first_hatch, first_zone, first_rebirth, purchase; funnel reviewed after soft launch.
- [ ] Soft-launch KPI targets before scaling ads: D1 retention >= 12%, median session >= 8 minutes, first upgrade within 60s for >= 80% of new players, first rebirth reachable in ~2h of active play.
- [ ] DataStore budget checked: autosave 60s + leave/close saves stay under request limits at full server size.
- [ ] Mobile portrait pass on a real phone: click target >= 25% of screen width, all panels reachable one-handed.

## Acceptance Checklist

- [ ] Firing `Click` 100 times in 1 second from an exploit-style loop credits at most 10 clicks (burst bucket 15) and no error spam.
- [ ] Editing client-side currency display or attributes changes nothing server-side; next sync overwrites it.
- [ ] Offline earnings: log out 8h+ with 100/sec auto income -> grant equals `100 * 0.2 * 28800` = 576,000 BASE, never more.
- [ ] Rebirth at exactly 1,000 BASE: currency/upgrades/zones reset, pets and multiplier (+0.25x) kept, second rebirth costs 1,500.
- [ ] Egg odds: 10,000 simulated hatches land within +/-1.5 percentage points of 60/25/10/4/1.
- [ ] Trade abort: disconnecting either side after locking leaves both inventories unchanged; completed trade swaps atomically and logs.
- [ ] Save/load round-trip: join, earn, hatch, leave, rejoin -> identical profile; killing the server mid-session loses at most 60s of progress.
- [ ] ProcessReceipt replay: delivering the same receipt twice grants the boost once.
- [ ] Full-server performance: 50 players, 4 pets each, mobile client holds >= 30 fps in the spawn zone.
