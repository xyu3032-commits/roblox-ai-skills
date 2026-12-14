---
name: roblox-fps-template
description: Production-ready Luau architectural blueprint and numerical specification for building and launching a competitive multi-platform Roblox FPS.
---

## When to Use
- Building a session-based first-person shooter in Roblox with dedicated match instances.
- Architecting authoritative server hit validation, weapon handling, and client viewmodels from scratch.
- Setting up cross-place matchmaking (Lobby Place -> Match Place) using `TeleportService.ReserveServer`.
- Establishing balanced weapon tuning, monetization loops, anti-cheat limits, and multi-platform inputs (PC/Touch/Gamepad).

## Core Loop
1. **Lobby**: Queue solo or in parties via `MemoryStoreService` queues; select loadouts, inspect skins, purchase crates.
2. **Teleport**: Dispatch match payload to reserved server instance with assigned teams, map vote, and game mode.
3. **Round Cycle**: Intermission (warmup/loading) -> Countdown -> Combat Phase (TDM/FFA/Domination) -> End-of-Game Screen.
4. **Post-Match**: Calculate XP, rank MMR, and weapon masteries; write profile via `DataStoreService`; teleport back to Lobby.

## Systems Checklist

### Match & Round Architecture
- [ ] Teleport pipeline: Lobby dispatches `TeleportService:TeleportToPrivateServer` with `TeleportOptions:SetTeleportData()`.
- [ ] Match states: Enum-driven state machine (`Waiting`, `Countdown`, `Active`, `SuddenDeath`, `PostMatch`).
- [ ] Game modes: Team Deathmatch (ticket drain), Free-For-All (kill cap), Domination (3 control points via `CollectionService`).
- [ ] Map rotation: 3 active maps dynamically loaded/unloaded via `ServerStorage` templates with `StreamingEnabled` targets.

### Weapon & Combat Mechanics
- [ ] Viewmodel engine: Spring-based procedural sway, bobbing, ADS lerping, and camera recoil running in `RenderStepped`.
- [ ] Hitscan weapons: Client casts local visual raycast, server receives shot claim and replicates cosmetic tracer to peers.
- [ ] Projectile weapons: Physics-simulated projectiles via client ray-stepping with server validation of launch point and velocity.
- [ ] Reload logic: Tactical vs. full reload state trees; reload cancellation triggers on weapon swap or sprint.
- [ ] Damage calculation: Base damage * distance falloff lerp * hit-zone multiplier (Head: 1.75x–2.5x, Body: 1.0x, Limbs: 0.8x).

### Hit Registration & Anti-Cheat Validation
- [ ] Client shot claim payload: `{ Origin: Vector3, Target: BasePart, HitPosition: Vector3, Timestamp: number, ShotId: string }`.
- [ ] Server verification steps:
  1. Fire-rate cap: Enforce interval > `(60 / RPM) * 0.90` (10% ping jitter forgiveness).
  2. Origin check: Enforce `(ServerCharacter.Head.Position - Origin).Magnitude <= 8` studs.
  3. Max distance: Enforce `(HitPosition - Origin).Magnitude <= WeaponMaxRange + 5` studs.
  4. Ping history: Server maintains circular buffer of player positions for 1.0s to perform lag compensation raycasts.
  5. Line of Sight (LoS): Re-raycast on server using `Workspace:Raycast` ignoring cosmetic collections; fail if occluded by static geometry.

### Health, Spawning & HUD
- [ ] Health model: Max Health 100, Regen Delay 5.0s, Regen Rate 10 HP/s.
- [ ] Spawn system: Weighted spawn selection choosing points maximizing distance from enemies; 3.0s spawn shield (force field visual).
- [ ] HUD & Feed: Dynamic crosshair (spread visualizer), hitmarkers (color-coded for armor/body/head/kill), kill feed, dynamic scoreboard.

### Progression, Economy & Monetization
- [ ] Profile persistence: Save weapon loadouts, skins, level, credits, and XP using a session-locked `DataStoreService` wrapper.
- [ ] Developer products: Currency bundles, Weapon EXP Boosters (1 hour, 24 hour) handled in `MarketplaceService.ProcessReceipt`.
- [ ] Gamepasses: VIP (+20% XP), KillFX Pack, Extra Loadout Slots, Custom Reticle Pack.
- [ ] Daily quests: 3 daily objectives stored with UTC midnight reset timestamps (e.g., "50 AR Kills", "Win 2 Matches").

### Multi-Platform & Optimizations
- [ ] Input abstraction: Unified input mapper handling Keyboard/Mouse, Gamepad (Aim Assist sticky box), and Mobile Dynamic Thumbstick.
- [ ] Mobile optimizations: Auto-fire toggle option (fires when crosshair hovers target < 60 studs), dedicated ADS and jump touch buttons.
- [ ] Performance budgets: Low-spec mobile target (iPhone 8 / 2GB RAM device).

## Numerical Anchors

| Metric / Parameter | Value | Notes |
| :--- | :--- | :--- |
| **AR (Assault Rifle)** | 24 Dmg / 650 RPM / 30 Mag | Body TTK: 0.369s (5 shots), Head TTK: 0.184s (3 shots). Falloff: 60-150 studs. |
| **SMG (Submachine Gun)**| 18 Dmg / 900 RPM / 35 Mag | Body TTK: 0.333s (6 shots), Head TTK: 0.200s (4 shots). Falloff: 30-80 studs. |
| **Shotgun (Pump Action)**| 10 pellets x 11 Dmg / 75 RPM / 6 Shells | 1-shot potential point-blank (< 25 studs). Falloff: 20-50 studs. |
| **Sniper (Bolt Action)**| 95 Dmg / 45 RPM / 5 Mag | Body TTK: 1.33s (2 shots), Head TTK: 0.00s (1 shot, 2.5x = 237.5 Dmg). |
| **Sidearm (Pistol)** | 34 Dmg / 400 RPM / 12 Mag | Body TTK: 0.450s (3 shots), Head TTK: 0.300s (2 shots). Falloff: 40-100 studs. |
| **LMG (Light Machine Gun)**| 22 Dmg / 550 RPM / 100 Mag | Body TTK: 0.436s (5 shots). Heavy recoil, ADS time 0.40s. Falloff: 80-200 studs. |
| **Movement Speed** | Walk: 16 studs/s, Sprint: 24 studs/s | Crouch: 10 studs/s, JumpPower: 50, Slide duration: 0.65s. |
| **Round Timers** | Warmup: 20s, Match: 480s, Post: 15s | Respawn Delay: 5.0s, Spawn Shield: 3.0s. |
| **Score Thresholds** | TDM: 75 kills, FFA: 30 kills | Domination: 500 tickets (1 tick/sec per captured flag). |
| **Economy Rewards** | Kill: 100 XP / 15 Credits | Assist: 40 XP / 5 Credits, Win: 1,500 XP / 150 Credits, Loss: 500 XP / 50 Credits. |
| **Level XP Formula** | `XP_Required = 1000 * (Level ^ 1.25)` | Lvl 1->2: 1,000 XP; Lvl 25: 55,900 XP; Lvl 50: 132,800 XP. |
| **Weapon Unlock Gates** | SMG: Lvl 1, AR: Lvl 3, Shotgun: Lvl 7 | Sniper: Lvl 12, LMG: Lvl 20. |
| **Monetization Tiers** | Tier 1: 99 R$, Tier 2: 249 R$ | Tier 3: 799 R$ (Battle Pass), Tier 4: 1,499 R$ (Legendary Weapon Bundle). |
| **Performance Limits** | Raycasts: <= 60/sec (Client), <= 250/sec (Server) | Total parts per map: <= 12,000 instances; Active viewmodel bones <= 32. |

## Luau Architecture & Anti-Cheat

### Server / Client Directory Structure
```
ReplicatedStorage/
  Network/
    FireWeapon (UnreliableRemoteEvent)
    HitConfirm (RemoteEvent)
    ReloadWeapon (RemoteEvent)
    ReplicateTracer (UnreliableRemoteEvent)
  Configs/ (Weapons, Skins, GameSettings)
ServerScriptService/
  Core/
    GameManager (Round FSM)
    HitscanValidator (Anti-Cheat Raycasting)
    MovementSanity (Anti-Fly/Teleport)
    ProfileManager (DataStore Session Locking)
StarterPlayerScripts/
  Controllers/
    CameraController (Recoil + FOV lerping)
    ViewmodelEngine (Springs + RenderStepped)
    InputManager (PC/Gamepad/Touch routing)
```

### Server Validation Logic
- **Remote Design**: Shot requests must use `UnreliableRemoteEvent` to avoid head-of-line blocking on high-frequency firing. Weapon reload, equip, and state changes use reliable `RemoteEvent`.
- **Validation Pipeline**:
  ```luau
  -- Server Hitscan Claim Verification
  local function ValidateHit(player: Player, weaponId: string, origin: Vector3, hitPos: Vector3, targetPart: BasePart): boolean
      local char = player.Character
      if not char or not char:FindFirstChild("Head") then return false end
      
      -- 1. Distance from character to claimed origin
      if (char.Head.Position - origin).Magnitude > 8 then return false end
      
      -- 2. Range validation
      local weaponData = WeaponConfig[weaponId]
      local shotDist = (hitPos - origin).Magnitude
      if shotDist > (weaponData.MaxRange + 5) then return false end
      
      -- 3. Rate-of-fire enforcement
      local lastFire = player:GetAttribute("LastFireTime") or 0
      local minInterval = (60 / weaponData.RPM) * 0.90
      local now = os.clock()
      if (now - lastFire) < minInterval then return false end
      player:SetAttribute("LastFireTime", now)
      
      -- 4. Line-of-sight check
      local rayParams = RaycastParams.new()
      rayParams.FilterType = RaycastFilterType.Exclude
      rayParams.FilterDescendantsInstances = {char, Workspace.Debris}
      local result = Workspace:Raycast(origin, (hitPos - origin), rayParams)
      if result and result.Instance:IsDescendantOf(targetPart.Parent) then
          return true
      end
      return false
  end
  ```
- **Movement & Physics Sanity**:
  - Run server-side check every 0.5s per player.
  - Compute horizontal velocity: `(CurrentPos.XZ - LastPos.XZ) / DeltaTime`. Reject and rollback if `> 32 studs/s` (Base sprint 24 + 33% margin).
  - Compute vertical displacement: track grounded state via server raycast downward (4 studs). If ungrounded for > 2.5s without jumping downward, flag for fly-hacking and teleport to ground.

### Data Persistence
- Use session locking with `DataStoreService`: write acquire timestamp on join, clear on leave.
- Block save calls if lock is held by a different job ID.
- Retry budget: 3 attempts with exponential backoff (2s, 4s, 8s) before kicking player to prevent unsaved state loss.

## Pitfalls
- **Authoritative Client Hits**: Never trust client-submitted damage values. Client sends only `{Origin, HitPosition, TargetPart, ShotId}`; server looks up all damage tables and registers hit confirmations.
- **Reliable Remotes for Firing**: Using reliable `RemoteEvents` for automatic weapons at 900 RPM causes network buffer stalls on high-packet-loss networks; strictly use `UnreliableRemoteEvent`.
- **Viewmodel Shadow Casting**: Viewmodel parts parented to the client camera cast shadows onto the world if `CastShadow = true`. Force all viewmodel parts to `CastShadow = false`.
- **StreamingEnabled Desync**: If server raycasts against a target character that was streamed out on client, false negatives occur. Mitigate by setting `Player.Character` models to `ModelStreamingMode = Persistent`.
- **DataStore Throttle on Match End**: When 16 players exit a match simultaneously, calling `DataStore:SetAsync` concurrently triggers queue exhaustion. Stagger match-end saves with random delays (0.0 to 1.5s).

## Launch Checklist
- [ ] Configure `TeleportService` access permissions and cross-place communication API keys.
- [ ] `MarketplaceService.ProcessReceipt` returns `Enum.ProductPurchaseDecision.PurchaseGranted` only after successful DataStore write.
- [ ] Spatial audio profiles active: Gunshot sounds utilize `Sound.RollOffMaxDistance = 250` and `Sound.RollOffMinDistance = 15`.
- [ ] Test mobile UI safe-insets on notch devices using `GuiService:GetGuiInset()`.
- [ ] Verify `StreamingEnabled` is active with `StreamingMinRadius = 64` and `StreamingTargetRadius = 256`.
- [ ] Memory footprint on low-spec device profile is verified strictly under 1,200 MB during full 16-player combat.

## Acceptance Checklist
- [ ] Client firing at 900 RPM sends max 15 requests per second over network (grouped/batching or unreliably streamed without frame drops).
- [ ] Server drops 100% of hit claims where line of sight passes through static terrain or non-destructible map parts.
- [ ] Teleporting from Lobby Place creates a valid Reserved Server and moves party of 4 players into identical Match Place without dropping.
- [ ] Spawn camping prevented: Newly spawned character takes zero damage from enemy fire for exactly 3.0s or until their weapon is discharged.
- [ ] Disconnecting mid-match frees the DataStore profile lock within 60s, allowing immediate re-entry in Lobby Place without profile lock error.
- [ ] Weapon TTKs fall precisely within defined range: AR body kills consistently require 5 shots at < 60 studs in live playtesting.
