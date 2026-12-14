---
name: roblox-rpg-template
description: A production-minded starter blueprint for building a Roblox RPG with server-authoritative combat, persistent progression, quests, loot, and optional party dungeons.
---

# Roblox RPG Starter Template

## When to Use
- Use this when you are starting a Roblox RPG from zero and need a hub-based or open-world vertical slice with levels, combat, quests, loot, and optional party dungeons.
- Choose hub-based first if you are solo: one safe town, three wilderness zones, one dungeon, and one shop NPC keep scope shippable.
- Choose open-world only when you can stream at least three biome areas, maintain 20+ minutes of traversal content, and budget for mobile memory.
- Use it for RPGs with server-authoritative combat; do not use client-trusted damage, client-owned currency, or pay-to-win stat products.

## Core Loop
- Spawn in a safe hub, choose a class, and receive a starter weapon, three potions, and one nearby quest.
- Accept a quest from an NPC, travel to a marked zone, and fight 8-12 enemies with cooldown-based abilities.
- Loot drops roll on the server; common gear is auto-equipped if it is an upgrade, rare gear requires a confirmation prompt.
- Return to the hub, turn in the quest, spend currency on potions or cosmetics, and unlock the next zone or dungeon.
- Repeat with a party: invite up to three friends, scale enemy health, clear a dungeon, and split boss loot by need/greed.
- Every 10-15 minutes the player should see a level, gear, quest, or cosmetic milestone; if not, tighten rewards or travel time.

## Systems Checklist
- Character creation and classes: three classes at launch (Vanguard tank, Ranger ranged DPS, Mystic healer); class sets base stats, one passive, and two abilities.
- Stats and leveling: server-owned XP, level, stat points, and derived stats; level cap 30 at launch, with a soft cap after 25.
- Progression gates: level 5 unlocks the second ability, level 10 unlocks the first dungeon, level 15 unlocks the second zone, and level 20 unlocks daily quests.
- Combat: server validates target, range, line of sight, attack cooldown, and ability resource; client sends input intent only, never final damage.
- Cooldowns and status effects: store cooldown end times on the server; statuses use a table such as burn, slow, stun, shield with stack limits and duration.
- Enemies and AI: use PathfindingService for chase paths, CollectionService tags for spawners, and server respawn timers; leash enemies back to spawn after 40 studs.
- Loot and rarity: server rolls drop tables, assigns rarity, and writes inventory in one transaction; never trust a client-reported drop.
- Inventory and equipment: 24 backpack slots, six equipment slots (weapon, off-hand, head, chest, legs, accessory); validate class restrictions server-side.
- Quests: data-driven definitions in ModuleScripts with objectives (kill, collect, talk, clear), progress counters, turn-in rewards, and daily reset hooks.
- Quest rewards: grant XP, gold, and one choice of item on turn-in; show the exact reward before accepting so players can plan.
- NPC dialogue and shop: server-owned shop stock, prices, and restock timers; a RemoteFunction returns a filtered view and a RemoteEvent handles purchase.
- Currency and sinks: one soft currency (gold) and one premium cosmetic currency (gems); sinks include potions, repairs, travel, cosmetics, and dungeon entry.
- Economy anti-inflation: cap daily vendor sales per account, bind high-value loot on pickup, and audit faucet-to-sink ratio weekly.
- Party: invite, accept, leave, kick, and promote through server-validated Remotes; party size 4; leader cannot transfer ownership without confirmation.
- Dungeon or instance: reserve a server-side dungeon slot, teleport the party to a copied place or reserved region, and clean up on completion or timeout.
- Save schema versioning: every profile has schemaVersion, migrations run under UpdateAsync, and unknown future versions are refused rather than overwritten.
- Anti-exploit: rate-limit Remotes, validate argument types, check character ownership, reject impossible movement, and log suspicious damage events.
- Monetization: sell cosmetics, extra loadout presets, and convenience (inventory sorting) with Developer Products and GamePasses; never sell stats, damage, or loot odds.
- Paid product split: GamePasses cover permanent cosmetics or loadout slots; Developer Products cover consumable cosmetic tokens or non-stat convenience.
- Onboarding first 10 minutes: class choice, movement tutorial, first kill, first loot, first quest turn-in, and one shop interaction within ten minutes.
- UI and input: build mobile portrait first with large touch buttons, safe-area padding, and a scalable HUD; desktop and gamepad are additive layouts.
- Localization and safety: use LocalizationService for text, configure age rating and content maturity, and test asset permissions before publishing.
- Server lifecycle: player joins load profile, leave saves, `BindToClose` saves, and crashed-session locks expire after the MemoryStore TTL.

## Numeric Anchors

| Anchor | Starting value | Tuning note |
| --- | --- | --- |
| XP to next level | `xpNext = math.floor(80 * level^1.35 + 20 * level)` | At levels 1-3 this is ~100-200 XP; at level 20 it is ~4,800 XP. |
| Time to level | 8-12 min for levels 1-5, 15-20 min for levels 6-15, 25-35 min for levels 16-30 | If a level takes over 40 min before cap, add quest XP or lower the exponent. |
| DPS bands | Level 1: 18-24 DPS; level 10: 70-90 DPS; level 20: 150-190 DPS; level 30: 250-320 DPS | Keep class DPS within 12% of each other; healers trade DPS for sustain. |
| TTK bands | Normal enemy: 4-7 s; elite: 12-18 s; dungeon boss: 90-150 s for a party of four | If normal TTK is under 3 s, health bars and cooldowns feel pointless. |
| Drop rates | Common 70%, Uncommon 20%, Rare 8%, Epic 1.8%, Legendary 0.2% | Bosses add one guaranteed Rare+ and pity after 25 dry boss kills. |
| Currency faucet | 120-180 gold per 10 minutes of questing at level 10 | Faucet includes quests, enemy drops, and daily rewards; do not add passive AFK gold. |
| Currency sink | 60-90 gold per 10 minutes on potions, repairs, and travel | Target sink/faucet ratio of 0.55-0.75; cosmetics absorb the rest. |
| Enemy respawn | Normal 20-30 s; elite 90-120 s; world boss 900-1,200 s | Respawn only when no player is within 80 studs to avoid pop-in combat. |
| Party scaling | Enemy health x1.0 solo, x1.7 duo, x2.3 trio, x2.8 full party; damage x1.0-1.25 | Scale health before damage so parties feel faster, not just spongier. |
| Dungeon timer | 20 min clear timer; 5 min grace before forced cleanup | Reserve slots for 30 min and return players to the hub on timeout. |
| Session lock TTL | 60 s MemoryStore lock, refreshed every 20 s | DataStore save must wait for lock ownership; release on leave and BindToClose. |
| Autosave cadence | Every 60 s plus on level-up, purchase, quest turn-in, and leave | Batch writes to one profile key; never write multiple keys per action. |

## Luau Architecture
- Put gameplay authority in `ServerScriptService` services: CombatService, InventoryService, QuestService, PartyService, DungeonService, EconomyService, and ProfileService.
- Keep shared data modules in `ReplicatedStorage/Shared`: class definitions, item tables, quest tables, damage formulas, and remote names.
- Keep server-only templates and loot tables in `ServerStorage`; never place admin tools or drop rates in ReplicatedStorage.
- Use one validated RemoteEvent per command, not one giant remote; include an action string, sequence number, and typed payload.
- Persist with `DataStoreService` and `UpdateAsync`; use `MemoryStoreService` HashMap locks with TTL for session locking, and save on leave plus `game:BindToClose`.
- Enable `Workspace.StreamingEnabled` for open-world maps; set `StreamingMinRadius` and `StreamingTargetRadius` so combat targets are not streamed out mid-fight.
- Build UI in `StarterGui` with `ScreenGui`, `UIScale`, `UIAspectRatioConstraint`, and safe-area padding; test portrait 360x800 and landscape 800x360.
- Separate client presentation from server state: the client may predict an animation or cooldown ring, but the server result always overwrites it.
- Use `CollectionService` tags for spawners, interactables, and quest markers so designers can place content without editing scripts.

```lua
-- ServerScriptService/CombatService.lua: validate before damaging.
local lastAttack = {}
local function onCombat(player, target, attackId)
    if typeof(target) ~= "Instance" or typeof(attackId) ~= "string" then return end
    if not target:IsDescendantOf(workspace) or not target:FindFirstChild("Humanoid") then return end
    local character = player.Character
    if not character or not character.PrimaryPart then return end
    if (character.PrimaryPart.Position - target.PrimaryPart.Position).Magnitude > 18 then return end
    if os.clock() - (lastAttack[player] or 0) < 0.45 then return end
    lastAttack[player] = os.clock()
    target.Humanoid:TakeDamage(12)
end
```

```lua
-- ServerScriptService/ProfileService.lua: schema-safe save with UpdateAsync.
local DataStoreService = game:GetService("DataStoreService")
local store = DataStoreService:GetDataStore("PlayerProfile_v3")
local ok, result = pcall(function()
    return store:UpdateAsync("player_" .. player.UserId, function(old)
        old = old or { schemaVersion = 3, level = 1, xp = 0, gold = 0 }
        if old.schemaVersion < 3 then old.schemaVersion = 3 end
        return old
    end)
end)
```

```lua
-- ReplicatedStorage/Remotes: validate every purchase on the server.
shopRemote.OnServerEvent:Connect(function(player, itemId, quantity)
    if typeof(itemId) ~= "string" or typeof(quantity) ~= "number" then return end
    if quantity ~= math.floor(quantity) or quantity < 1 or quantity > 10 then return end
    EconomyService:Purchase(player, itemId, quantity) -- rechecks price, stock, and funds
end)
```

- Treat client hit reports as intent, then run a server-side hitbox or raycast; the snippet above is a minimal gate, not a full combat system.
- Rate-limit each RemoteEvent per player (for example 10 combat actions per second, 3 purchases per second) and disconnect repeat offenders.
- Version every persistent table and migrate in a single `UpdateAsync` callback so two servers cannot write different schemas.
- Use `PolicyService:GetPolicyInfoForPlayerAsync` before showing paid offers or external links; respect age and region restrictions.
- Prefer `RemoteFunction` only for read requests with short timeouts; all state-changing actions use validated RemoteEvents.
- Keep one canonical server module per system and expose small functions such as `CombatService:ApplyDamage`, `InventoryService:AddItem`, and `QuestService:Progress`.
- Load profiles in `Players.PlayerAdded`, block gameplay until the profile and session lock are ready, and save in `Players.PlayerRemoving`.
- Keep admin commands behind a server-only allowlist and never expose them through a client-accessible remote.
- Keep `HttpService` disabled unless a reviewed server-only feature needs it; never proxy arbitrary URLs for clients.
- Use `task.spawn` for long-running server loops and wrap them in `pcall` so one broken system does not stop saves or combat validation.

## Pitfalls
- Client-trusted damage: if the client sends damage, speed, or loot IDs, exploiters will one-shot bosses and duplicate items; only the server computes results.
- DataStore data loss: `SetAsync` overwrites races, so use `UpdateAsync`, session locks, autosave every 60 s, and a shutdown save via `BindToClose`.
- Level curve wall: a steep exponent creates dead zones; test time-to-level at 1, 10, 20, and 30, and add quest XP before raising enemy health.
- Empty world: a large map with no density feels dead; target one encounter, one resource, or one landmark every 8-12 seconds of travel.
- Unskippable tutorial: first-time players will leave if forced through a long cutscene; make tutorial steps short, skippable after the first kill, and replayable.
- Asset-permission invisible meshes: uploaded meshes, images, and animations can fail for other users; test in a published place with a second account before launch.
- Audio universe-use permission: Roblox audio must be granted universe use or it plays silently for players; verify every Sound asset in the published experience.
- Pay-to-win drift: selling damage, drop boosts, or exclusive best gear destroys trust; keep paid items cosmetic or convenience-only and document the rule.
- Mobile portrait neglect: desktop-first HUDs overflow on phones; test 360x800, thumb reach, and touch targets at least 44x44 pixels.
- Remote spam and spoofing: unvalidated RemoteEvents can spam purchases, quest turn-ins, or party invites; validate types, ownership, cooldowns, and sequence numbers.
- Streaming conflicts: with `StreamingEnabled`, distant targets and markers may not exist on the client; keep quest markers server-confirmed and use persistent UI indicators.
- Race conditions in trading: two players can trade the same item if inventory writes are not atomic; lock both profiles, validate both sides, then commit.
- Overbuilding before retention: do not add five classes and ten zones before the first 10-minute loop is fun; ship one class and one zone, then expand.

## Launch Checklist
- Publish to a private place, enable `Workspace.StreamingEnabled`, and set stream radii appropriate to your largest combat zone.
- Configure DataStoreService, MemoryStoreService, and a test universe; verify saves across two Studio Play Solo sessions and one live server.
- Create a schemaVersion migration test that loads a version 2 profile, upgrades it to version 3, and rejects version 99 without writing.
- Add rate limits and server validation to every RemoteEvent; log rejected actions with player UserId and action name.
- Verify Developer Products and GamePasses grant only cosmetics or convenience; test receipt handling idempotently with `MarketplaceService`.
- Set the experience age rating and content maturity accurately; run `PolicyService` checks for paid offers where required.
- Localize all player-facing strings through LocalizationService; test English plus one additional locale for truncation.
- Confirm every mesh, image, animation, and audio asset has correct permissions, including universe-use permission for audio.
- Test mobile portrait and landscape on a real phone; check safe areas, touch targets, text size, and battery/heat during 10 minutes of play.
- Run a four-player party through the first dungeon on a live server; verify scaling, loot split, timeout cleanup, and rejoin behavior.
- Set up a feedback loop: analytics for first-session length, level 2 conversion, first purchase, and dungeon completion.
- Prepare moderation and support paths: report UI, ban appeal text, and a way to restore a corrupted profile from a backup snapshot.
- Review the first 10 minutes with three new testers; if any tester asks “what do I do now,” add a signpost or quest marker.

## Acceptance Checklist
- [ ] In Studio Play Solo, a new player can choose a class, receive starter gear, accept a quest, kill eight enemies, loot an item, and turn in the quest within 10 minutes.
- [ ] In Studio, combat damage is applied only after server range, cooldown, and target checks; a client sending a fake target or damage value changes nothing.
- [ ] In Studio, two clients cannot both buy the last shop stock item; the second purchase is rejected with a visible message.
- [ ] In Studio, a quest objective increments once per valid kill and never increments from a client-reported kill event.
- [ ] In Studio, a version 2 saved profile migrates to version 3 on join and survives a leave/rejoin cycle with level, XP, gold, inventory, and equipment intact.
- [ ] In Studio, force a server shutdown with `BindToClose` and confirm the player profile saves; then rejoin and confirm no rollback.
- [ ] In Studio, a party of four enters the dungeon, enemy health scales to x2.8, the boss dies, loot is distributed, and all players return to the hub.
- [ ] In Studio, test a client with `StreamingEnabled` on: quest markers, enemy health bars, and party frames remain usable when distant parts are streamed out.
- [ ] In Studio, verify every RemoteEvent rejects wrong types, missing character, out-of-range targets, and rapid spam without erroring the server.
- [ ] On a real phone in portrait, the HUD fits 360x800, touch buttons are at least 44x44 pixels, and the first quest can be completed without pinch-zoom or hidden UI.
- [ ] On a real phone, play for 10 minutes on mobile data and Wi-Fi; confirm no invisible meshes, silent audio due to missing universe permission, or unsafe-area overlap.
- [ ] On a real device, open the shop, buy a cosmetic Developer Product, rejoin, and confirm the cosmetic persists and no stat advantage was granted.
- [ ] In Studio and on device, verify the age rating and paid-offer policy flow; underage or restricted accounts do not see disallowed offers.
- [ ] In Studio, run a 30-minute soak test with four players, check server memory, RemoteEvent rejection logs, autosave timing, and dungeon cleanup.
- [ ] In Studio, confirm all player-facing text uses LocalizationService keys and that one non-English locale renders without clipping in portrait.
- [ ] In Studio, complete a full loop with `StreamingEnabled` and mobile portrait emulation, then repeat the same loop on one real phone without developer-only shortcuts.