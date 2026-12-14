---
name: roblox-horror-template
description: A practical build plan for a chapter-based Roblox horror game with a lobby place, monster AI, objectives, co-op revive, and multiple endings.
---

## When to Use

- Use this skill when building a solo or co-op horror game structured as a lobby plus one or more chapter places (school, hospital, house, asylum).
- Treat atmosphere, pacing, and monster behavior as the product; combat is usually absent or limited to hiding, stunning, and escaping.
- Decide the player count first (solo, 2, or 4 co-op): it changes objective counts, monster targeting, revive rules, and difficulty scaling.
- Plan for a Moderate (16+) age rating from day one; it governs how dark, violent, and disturbing the content may be.

## Core Loop

1. Players gather in the lobby place, pick a chapter and difficulty, and ready up.
2. The server teleports the party to the chapter place with teleport data (chapter id, difficulty, party size).
3. Players explore in near-darkness with a flashlight, learning the map while ambient scares build dread.
4. Players complete an objective chain (find fuses, restore power, collect ritual items, open the exit) while the monster patrols.
5. Noise, light, or scripted triggers start chases; players sprint, hide in lockers, or break line of sight to survive.
6. Downed players are revived by teammates (co-op) or trigger a game-over / checkpoint respawn (solo).
7. The party reaches an ending determined by choices and collected secrets; rewards and chapter completion are saved.
8. Players return to the lobby, unlock the next chapter or cosmetics, and replay for other endings.

## Systems Checklist

### MVP

- [ ] Lobby place with chapter select, difficulty select, and a ready-up pad or UI.
- [ ] One chapter place with a complete objective chain and one ending.
- [ ] Monster with patrol and chase states, line-of-sight detection, and a catch/kill radius.
- [ ] Flashlight with battery drain and spare battery pickups.
- [ ] Sprint with stamina, plus crouch or locker hiding that breaks detection.
- [ ] Ambient loop, chase music, and a jumpscare sting with volume control in settings.
- [ ] Death screen, checkpoint respawn, and return-to-lobby path.
- [ ] Save chapter completion and endings unlocked per player.

### v1

- [ ] Monster search state (last known position), hearing radius for sprinting noise, and a stun tool or trap.
- [ ] Downed-and-revive for co-op, with a bleed-out timer and revive channel time.
- [ ] Two or more endings gated by optional collectibles or a final choice.
- [ ] Difficulty modes that scale monster speed, detection range, and objective counts.
- [ ] Sanity/fear meter that distorts audio and vision when staring at the monster or staying in darkness.
- [ ] Scripted scare director: fake-outs, distant sounds, lights flickering, objects moving off-screen.
- [ ] Gamepasses/dev products: extra flashlight skins, revive token, chapter skip, cosmetic auras (never pay-to-win scares).
- [ ] Settings: brightness floor, reduce flashing, mute jumpscare sounds, camera shake intensity.

### live-ops

- [ ] New chapters as separate places sharing the same core modules; never fork the monster AI per chapter.
- [ ] Seasonal events that reskin the lobby and add a limited objective variant, not a new core loop.
- [ ] Track chapter completion rate, death locations, and average clear time; rebalance chases from data.
- [ ] Rotate a weekly challenge (no flashlight, faster monster, extra objectives) with a cosmetic reward.
- [ ] Keep a scare budget per chapter and retire scares that players have memorized into ambience.

## Numerical Anchors

| System | Starting anchor | Formula or target |
|---|---:|---|
| Player walk speed | 16 studs/s | Roblox default; keep it so map scale math stays predictable. |
| Player sprint speed | 24 studs/s | `sprint = walk * 1.5`; faster makes corridors feel small and breaks chase tension. |
| Monster patrol speed | 10–12 studs/s | Slower than walk so players can reposition; dread comes from sound, not speed. |
| Monster chase speed | 20–22 studs/s | Between walk and sprint: `walk < chase < sprint`, so sprinting escapes but walking does not. |
| Chase speed vs sprint | chase = sprint − 2 | A 2 stud/s deficit means a 40-stud head start survives ~20 s of straight sprinting. |
| Stamina pool | 100, drain 20/s | 5 s of sprint; regen 12/s after a 1 s delay, so full recovery takes ~9 s. |
| Detection range (sight) | 45 studs, 70° cone | Raycast line of sight; halve range when the player crouches or hides. |
| Hearing radius | sprint 30, walk 12, crouch 4 studs | Noise events only; never let hearing see through walls beyond the radius. |
| Lose-target timer | 4 s without sight | Then monster enters search at last known position for 8 s before patrol. |
| Catch radius | 3.5 studs | Slightly beyond arm's reach; larger feels unfair through doorways. |
| Flashlight battery | 240 s full, drain 1/s | One battery pickup restores 50%; place 1 pickup per ~90 s of expected route. |
| Objective count | 5–8 items per chapter | `items = 4 + partySize` capped at 8; more players, more parallel fetching. |
| Chapter length | 15–25 min first clear | Under 10 min feels like a demo; over 30 min kills replay and co-op completion. |
| Jumpscare budget | 3–5 real scares/chapter | At least 90 s between real scares; fake-outs (sound/light only) every 30–45 s. |
| Downed bleed-out | 60 s | Revive channel 4 s standing still; monster ignores downed players. |
| Sanity drain | −2/s in darkness, −6/s looking at monster | 0–100 scale; effects start below 40, never hard-kill from sanity alone. |
| Fog | FogStart 10, FogEnd 60–90 | Corridor visibility ~2 rooms; FogEnd above 120 reads as a normal dark map. |
| ClockTime / brightness | 0, Brightness 0.5–1 | Pair with Atmosphere density 0.3–0.45 and a ColorCorrection saturation −0.2. |
| Dynamic lights | ≤ 12 shadow-casting per area | Mobile budget; fake the rest with emissive materials and light cookies via decals. |
| Part budget | ≤ 15,000 parts per chapter | StreamingEnabled on; keep the playable area loaded, decorative wings streamed. |
| Difficulty scaling | Hard: chase +1.5, sight +10, items +2 | Scale numbers, never add a second monster as the only difficulty change. |
| Gamepass anchors | revive token 49 R$, flashlight skin 79–149 R$, chapter skip 99 R$ | Cosmetics and convenience only; scares and endings stay earnable. |

- Tune chase numbers on a straight corridor test: from equal start, a sprinting player must gain distance slowly, a walking player must lose it.
- If testers die at the same doorway repeatedly, fix pathing or detection before touching speeds.

## Luau Architecture

- `ReplicatedStorage/Shared/HorrorConfig`: speeds, stamina, battery, scare timings, difficulty tables.
- `ServerScriptService/Services/ChapterService`: objective state machine, win/lose, ending selection.
- `ServerScriptService/Services/MonsterService`: AI state machine (patrol/chase/search/stunned), targeting, catch checks.
- `ServerScriptService/Services/PlayerStateService`: stamina, battery, sanity, downed/revive, checkpoint respawns.
- `ServerScriptService/Services/ScareDirector`: schedules fake-outs and scripted scares with per-player cooldowns.
- `ServerScriptService/Services/ProfileService`: chapter completion, endings, cosmetics, settings; session-locked saves.
- `StarterPlayerScripts`: flashlight aim, camera effects, sanity distortion, scare camera moves (visual only).
- Lobby and chapters are separate places in one experience; pass `{chapterId, difficulty, partySize}` via `TeleportService` teleport data and validate it on arrival.
- The server owns monster position, detection, catches, objective completion, and battery/stamina values; clients only render effects and send input intents (sprint on/off, interact, revive hold).
- Interactables (fuses, keys, levers) use server-checked `ProximityPrompt` triggers or remotes with distance and state validation.

Monster state sketch:

```lua
local State = { Patrol = "Patrol", Chase = "Chase", Search = "Search", Stunned = "Stunned" }

local function canSee(monster, player)
    local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
    if not root then return false end
    local origin = monster.Head.Position
    local offset = root.Position - origin
    if offset.Magnitude > Config.SightRange then return false end
    if monster.Head.CFrame.LookVector:Dot(offset.Unit) < math.cos(math.rad(Config.SightAngle / 2)) then
        return false
    end
    local params = RaycastParams.new()
    params.FilterType = Enum.RaycastFilterType.Exclude
    params.FilterDescendantsInstances = { monster }
    local hit = workspace:Raycast(origin, offset, params)
    return hit ~= nil and hit.Instance:IsDescendantOf(player.Character)
end
```

- Use `PathfindingService:CreatePath` with waypoints for patrol/chase; recompute on target loss, not every frame. Cache paths and cap recomputes to ~2/s per monster.
- Give the monster a navigation-friendly collision box; test doorways, stairs, and locker rows, where pathing usually breaks.
- Profile shape: `{ Chapters = { [chapterId] = { Completed = true, Endings = {} } }, Cosmetics = {}, Settings = {} }`, saved with `UpdateAsync` and a session lock like any progression game.
- Uploaded audio needs universe use permission granted to the experience, or sounds silently fail to load in-game; verify every sound id in a live server, not just Studio.
- RemoteEvent list: `Interact(objectId)`, `ReviveHold(targetUserId, holding)`, `SprintState(on)`, `ObjectiveUpdate(state)`, `ScareEvent(scareId)` (server tells clients to play a visual scare), `EndingReached(endingId)`.

## Pitfalls

- A monster faster than sprint is unwinnable; a monster slower than walk is a pet. Keep `walk < chase < sprint` and test it.
- Detection through walls (no raycast, or hearing radius ignoring geometry) is the fastest way to make chases feel rigged.
- Jumpscare spam desensitizes players within one session; enforce the budget and cooldowns in the director, not by author discipline.
- Full-screen flashing and strobe effects risk photosensitivity complaints and moderation; cap flash rate, add a reduce-flashing setting, and never strobe above ~3 flashes/second.
- Pure black maps with no brightness floor are unplayable on phones in daylight; keep a minimum ambient so silhouettes read.
- Gore, realistic corpses, and torture imagery push past Moderate into rejection; imply horror with sound, shadow, and aftermath props instead.
- Client-authoritative stamina, battery, or revive timers invite speed/fly exploits that trivialize chases; validate speed server-side with position deltas and tolerance for lag.
- Teleport data can be spoofed by exploiters joining a chapter place directly; validate party/difficulty server-side and default safely.
- One `Heartbeat` loop per scare, light, and monster adds up; centralize updates and use distance-based activation for ambience.
- StreamingEnabled can unload the monster's surroundings or objective props for far players; set streaming radius and `ModelStreamingMode` deliberately for gameplay-critical models.
- Long unskippable intro cutscenes kill replay; cap intros at ~20 s and make them skippable after first view.
- Saving progress only at chapter end loses everything on disconnect; save endings/completion immediately when earned.

## Launch Checklist

- [ ] Age rating questionnaire answered honestly (Moderate/16+ expected); content matches the rating.
- [ ] Lobby → chapter → ending → lobby loop works for solo and a full party, including mid-chapter disconnects.
- [ ] Every sound id verified audible in a published live server (universe audio permission granted).
- [ ] Flashlight, stamina, sanity, and revive values match the config table on all difficulties.
- [ ] Reduce-flashing, brightness, volume, and camera-shake settings persist across sessions.
- [ ] A low-end phone holds playable frame rate in the most light-dense room.
- [ ] Death, downed, and game-over paths all return players to a sane state with no soft-locks.
- [ ] Chapter completion and each ending save immediately and unlock the next chapter in the lobby.
- [ ] Icon, thumbnails, and description show the actual monster/map mood without gore or misleading renders.
- [ ] Monetization is cosmetic/convenience only; no paid item skips scares for other party members.

## Acceptance Tests

- [ ] In a corridor test, a sprinting player gains distance from the monster and a walking player is caught.
- [ ] Break line of sight around two corners; verify the monster searches the last known position, then returns to patrol.
- [ ] Crouch behind cover inside sight range; verify detection range halves and the monster does not aggro through the wall.
- [ ] Sprint near the monster behind a wall within hearing radius; verify it investigates the noise position.
- [ ] Drain the flashlight fully; verify darkness, battery pickup restore, and no negative battery values.
- [ ] Trigger every scripted scare; verify real scares respect the 90 s minimum gap and never stack two at once.
- [ ] Get downed in co-op; verify bleed-out timer, 4 s revive channel, and monster ignoring the downed player.
- [ ] Reach each ending; verify the correct ending id saves and shows in the lobby collection.
- [ ] Join a chapter place directly without teleport data; verify safe defaults instead of errors or free rewards.
- [ ] Force a client speed exploit in a test place; verify server validation flags or rubber-bands it.
- [ ] Disconnect mid-chapter after earning an ending; verify the ending is still saved on rejoin.
- [ ] Play a full chapter on a low-end mobile device; verify frame rate, light count, and readability in darkness.
