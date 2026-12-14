---
name: roblox-obby-template
description: A practical starter guide for building, saving, testing, and launching a checkpoint-based Roblox obstacle course.
---

# Roblox Obby / Parkour Game Starter Template

## When to Use
Use this guide to plan a Roblox experience built around a sequence of obstacle stages, checkpoints, and repeatable progression.
It suits solo developers and small teams starting a new place in Roblox Studio.
The examples assume players can rejoin at their latest saved checkpoint and that the server decides which stages they have completed.

## Core Loop
1. The player spawns at the lobby or their latest unlocked checkpoint.
2. They read a short instruction and attempt the next obstacle.
3. Touching a valid checkpoint asks the server to advance their stage.
4. Falling or touching a hazard sends them back to their latest checkpoint after a short delay.
5. Completing a stage grants its configured reward and updates progress.
6. Completing the course records a finish time and offers a replay or return to the lobby.
7. Optional cosmetics and fair convenience purchases support continued play.
Do not require a purchase to reach or finish the main course.

## Systems Checklist
- [ ] **Stage and checkpoint progression**
  - Give each stage a server-owned integer ID and a clearly defined order.
  - Place checkpoint parts in the world and tag them with `CollectionService`.
  - On `Touched`, verify the touching character belongs to a player and the stage is the next valid stage.
  - Validate stage IDs against the server's configured stage list; reject missing, repeated, skipped, or out-of-order IDs.
  - Update the player's stage on the server, then notify their client to refresh the UI.
  - Debounce touches per player and checkpoint to prevent duplicate awards.
  - On respawn, move the character to the saved checkpoint using server-controlled character handling.
- [ ] **Kill bricks and hazards**
  - Tag hazards with `CollectionService` and connect them from a server script.
  - Confirm the touched part belongs to a living character before applying damage or a reset.
  - Avoid relying on client-only touch detection for deaths or progress.
- [ ] **Moving platforms and conveyors**
  - Animate platforms on the server when their position affects gameplay.
  - Use `TweenService` for predictable paths or carefully controlled constraints.
  - Set network ownership deliberately for physics assemblies; test how ownership affects responsiveness and fairness.
  - Conveyors should use a controlled server-side velocity or force, not an unvalidated client request.
  - Test moving obstacles with multiple players and under network latency.
- [ ] **Difficulty curve and stage count**
  - Start with safe movement, then introduce one mechanic at a time.
  - Mix familiar obstacles with occasional new combinations.
  - Track completion and failure rates by stage before increasing difficulty.
  - Keep the first release compact enough to finish and polish; expand after testing.
- [ ] **Skip-stage monetization**
  - Use a `Developer Product` for repeatable purchases such as skipping one stage.
  - Process receipts with `MarketplaceService.ProcessReceipt` on the server.
  - Grant the product only after validating the player's current stage and the requested skip.
  - Make the price and effect clear before purchase; keep a free route through the course.
  - A `Game Pass` is for a one-time entitlement, such as permanent access to a cosmetic perk.
  - Never grant paid benefits from a client-side purchase confirmation alone.
- [ ] **Timer, speedrun, and leaderboards**
  - Start and stop timers on the server using a consistent clock such as `os.clock()`.
  - Define whether deaths, pauses, and stage skips invalidate a run.
  - Save personal bests only after a valid finish.
  - Use `OrderedDataStore` for global ordered rankings when appropriate.
  - Do not claim a client-submitted time is a verified record.
- [ ] **Daily rewards and streaks**
  - Grant rewards on the server and store the last claim time and streak state.
  - Use UTC timestamps and define how missed days affect a streak.
  - Prevent repeated claims by checking saved state before granting currency or items.
- [ ] **Trails, pets, and cosmetics**
  - Keep cosmetic ownership and equip state server-validated.
  - Use `MarketplaceService` for purchases and server-side checks for entitlements.
  - Make cosmetic effects readable and avoid obscuring platforms or hazards.
- [ ] **Troll items and player safety**
  - Avoid tools that trap players, force unwanted movement, or disrupt checkpoint progress.
  - Restrict any player-targeting effects with cooldowns, clear feedback, and safe zones.
  - Do not allow items to bypass server validation or cause unbounded physics forces.
- [ ] **Anti-cheat**
  - Keep stage progression, rewards, purchases, and records on the server.
  - Check implausible stage changes, flight, speed, and teleport movement against server-observed character state.
  - Allow for legitimate latency, moving platforms, respawns, and physics variation before taking action.
  - Never trust a `RemoteEvent` argument just because it came from the game's client.
- [ ] **Saving stage and best time**
  - Use `DataStoreService` from server scripts and handle throttling, errors, and retries.
  - Save a versioned record containing at least stage, best time, and any required reward state.
  - Use `UpdateAsync` when changes must be made safely against the latest stored value.
  - Add a session-lock lease so two servers do not write the same player's progress concurrently.
  - Give locks an expiry, renew them during play, and release them on orderly shutdown.
  - Treat a failed load as unknown data; do not overwrite a potentially valid save with defaults.
- [ ] **Mobile controls and camera**
  - Test touch controls on an actual phone or tablet in portrait orientation.
  - Keep jump and interaction targets large, spaced, and away from screen edges and system gestures.
  - Use `ContextActionService` for actions that need consistent touch, keyboard, and gamepad support.
  - Keep the camera clear of walls and make narrow landings visible on a small screen.
- [ ] **Onboarding: first 60 seconds**
  - Show the movement controls near the spawn point.
  - Put a simple first jump within view and make its safe route obvious.
  - Explain checkpoints before the first difficult obstacle.
  - Keep prompts brief and dismiss or update them after the player demonstrates the action.
- [ ] **Build workflow with `CollectionService` tags**
  - Define consistent tags such as `Checkpoint`, `KillBrick`, and `MovingPlatform`.
  - Build reusable obstacle modules and configure instances with attributes where useful.
  - Have server scripts discover tagged parts with `CollectionService:GetTagged()` and handle `GetInstanceAddedSignal()`.
  - Keep stage order in a server configuration rather than inferring it from arbitrary client-visible names.

## Numeric Anchors

| System | Starting number | Tuning notes |
|---|---:|---|
| Easy stage time | 10–20 seconds | Teach one movement idea with a forgiving landing. |
| Medium stage time | 20–40 seconds | Combine two familiar ideas; include a visible recovery point. |
| Hard stage time | 40–75 seconds | Use sparingly and provide a checkpoint before a long sequence. |
| Initial course size | 20–30 stages | Ship a polished course, then add stages from playtest evidence. |
| Checkpoint spacing | Every 1–3 stages | Put checkpoints before demanding sections and after long runs. |
| WalkSpeed baseline | 16 studs/second | Roblox `Humanoid.WalkSpeed` default; validate speed changes server-side. |
| JumpPower baseline | 50 | Roblox `Humanoid.JumpPower` default when `UseJumpPower` is enabled. |
| Easy horizontal gap | 4–6 studs | Test with default movement, different avatars, and mobile controls. |
| Medium horizontal gap | 6–8 studs | Use a broad landing and test repeated jumps at the actual approach speed. |
| Hard horizontal gap | 8–10 studs | Treat as an upper starting range; validate with real devices and latency. |
| Vertical rise per jump | 2–4 studs | Keep early rises modest; combine vertical and horizontal demands carefully. |
| Respawn delay | 1.0–1.5 seconds | Long enough to read failure feedback, short enough to retry quickly. |
| Checkpoint touch debounce | 0.5–1.0 seconds | Prevent duplicate touches without blocking a legitimate next checkpoint. |
| Skip price, first | 15 Robux | Set through a `Developer Product`; make the free route clear. |
| Skip price, later | 25–50 Robux | Test the ladder for clarity and avoid pressuring stuck players. |
| Daily reward, first claim | 10–25 soft currency | Keep rewards useful without making purchases necessary. |
| Daily streak increment | 5–10 soft currency | Set a cap or defined reset rule and explain it in the UI. |
| Session lock lease | 120–180 seconds | Renew during play; recover expired locks after server failure. |
| Session lock renewal | 30–60 seconds | Keep renewal comfortably earlier than lease expiry. |
| Onboarding target | First checkpoint within 60 seconds | Confirm with new players who have not seen the course. |

The jump ranges are starting points, not guarantees. Character scaling, avatar state, latency, platform motion, and device input change what a jump feels like.

## Luau Architecture
Keep authoritative progression and persistence in server scripts. Use client scripts for interface, camera presentation, and input.
A simple layout can separate server services, shared configuration, and player interface:
- `ServerScriptService/Services/StageService`
- `ServerScriptService/Services/DataService`
- `ServerScriptService/Services/ReceiptService`
- `ReplicatedStorage/Shared/StageConfig`
- `ReplicatedStorage/Remotes/StageUpdated`
- `StarterGui/HUD`
- `StarterPlayer/StarterPlayerScripts/ClientController`
Example checkpoint handling:

```lua
local Players = game:GetService("Players")
local function getPlayerFromHit(hit)
	local character = hit:FindFirstAncestorOfClass("Model")
	return character and Players:GetPlayerFromCharacter(character)
end
local function onCheckpointTouched(checkpoint, hit)
	local player = getPlayerFromHit(hit)
	if not player then return end
	local stageId = checkpoint:GetAttribute("StageId")
	if typeof(stageId) ~= "number" then return end
	local current = player:GetAttribute("Stage")
	if typeof(current) ~= "number" or stageId ~= current + 1 then return end
	player:SetAttribute("Stage", stageId)
end
```

Example server validation for a client request:

```lua
local request = game.ReplicatedStorage.Remotes.RequestAction
request.OnServerEvent:Connect(function(player, action, targetId)
	if typeof(action) ~= "string" or typeof(targetId) ~= "number" then
		return
	end
	if action ~= "EquipTrail" then return end
	if targetId % 1 ~= 0 or targetId < 1 then return end
	-- Check ownership and allowed trail IDs on the server before equipping.
end)
```

Do not accept client-provided currency, stage completion, prices, or save data as proof.
Example safe save update:

```lua
local DataStoreService = game:GetService("DataStoreService")
local progressStore = DataStoreService:GetDataStore("PlayerProgress_v1")
local function saveProgress(userId, progress)
	local key = "player_" .. userId
	return progressStore:UpdateAsync(key, function(old)
		old = typeof(old) == "table" and old or {}
		old.version = 1
		old.stage = math.max(1, math.floor(progress.stage))
		old.bestTime = progress.bestTime
		return old
	end)
end
```

Enable `Workspace.StreamingEnabled` for large or spatially spread courses, then test checkpoint and hazard behavior as parts stream in and out.

## Pitfalls
- Letting a client set its stage or report a completed checkpoint creates an easy progression exploit.
- A checkpoint touch without stage order, ownership, and debounce checks can grant unintended progress.
- Gaps that work on a desktop may be impossible with thumb controls, camera framing, or a different avatar.
- Moving parts can feel laggy when network ownership and server simulation are not planned and tested.
- Missing or duplicate stage IDs can strand players or allow invalid progression.
- A DataStore failure must not cause a default record to overwrite a valid saved stage.
- A leaderboard that trusts client-submitted times can be filled with fabricated records.
- Avoid copyrighted music and unlicensed brand or character assets; use assets you have rights to publish.
- An early paywall makes players leave before they understand the course.
- Do not use a `Game Pass` for a benefit players should be able to purchase repeatedly.
- Excessive visual effects, pets, and trails can hide platforms and reduce performance on mobile.
- Publish an appropriate experience age rating and content questionnaire in Creator Dashboard; review content after major updates.
- Plan localization with short, translatable UI strings and avoid embedding essential instructions only in images.
- `StreamingEnabled` can change when parts exist on a client; server progression must not depend on a client reporting streamed geometry.
- Test character resets, disconnects, and rejoining during a save or purchase receipt.

## Launch Checklist
- [ ] Publish a private test version and verify the experience starts at the intended spawn.
- [ ] Test every stage in order and confirm checkpoints cannot be skipped by touching later parts.
- [ ] Test falling, hazards, character reset, death, and rejoining at saved progress.
- [ ] Verify DataStore access in a published test environment; Studio API access settings alone do not prove live behavior.
- [ ] Simulate load and save errors, throttling, server shutdown, and expired session locks.
- [ ] Test `MarketplaceService.ProcessReceipt` with the configured products and confirm receipts are idempotent.
- [ ] Check `StreamingEnabled` behavior across distant stages and respawns.
- [ ] Review performance with multiple players, moving platforms, particles, and pets active.
- [ ] Test on keyboard, gamepad if supported, and a real phone or tablet in portrait orientation.
- [ ] Check text size, touch target spacing, safe-area margins, and camera visibility on the device.
- [ ] Complete the Creator Dashboard age rating and content questionnaire.
- [ ] Check that music, images, models, and other assets are original or licensed for use.
- [ ] Record a clean run from a new account and confirm the finish, reward, and best time.
- [ ] Set a useful experience icon, thumbnail, description, and supported-device details.
- [ ] Keep a rollback copy of the published place before a substantial course update.

## Acceptance Checklist
- [ ] In Studio, a new player spawns at the lobby and sees clear movement instructions.
- [ ] In Studio, the first checkpoint can be reached within about 60 seconds without a purchase.
- [ ] In Studio, touching the next valid checkpoint advances the server-owned stage exactly once.
- [ ] In Studio, touching a future checkpoint out of order does not change stage or grant rewards.
- [ ] In Studio, touching a hazard resets the character and returns them to their latest checkpoint.
- [ ] In Studio, a saved player rejoins at their saved stage after leaving and returning.
- [ ] In Studio, a simulated save failure does not replace valid saved progress with defaults.
- [ ] In Studio, two sessions for the same user cannot silently overwrite each other's progress.
- [ ] In Studio, client requests with malformed arguments or unowned cosmetic IDs are rejected.
- [ ] In Studio, skip-stage receipts grant only the configured valid skip and cannot be redeemed twice.
- [ ] In Studio, the timer starts, stops, and records results according to the documented run rules.
- [ ] On a real phone or tablet, the player can jump, steer, read the HUD, and reach a checkpoint in portrait orientation.
- [ ] On that device, tested jumps are reachable with default movement settings and the camera shows landing areas.
- [ ] On that device, hazards, checkpoints, and moving platforms behave correctly after respawn and streaming.
- [ ] On a real device, the first minute explains movement and checkpoints without covering the play area.
- [ ] In Studio and on the device, cosmetic effects do not hide hazards or make the course unreadable.
