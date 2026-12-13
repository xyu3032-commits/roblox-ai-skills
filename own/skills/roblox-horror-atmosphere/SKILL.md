---
name: roblox-horror-atmosphere
description: Used when building or tuning lighting, fog effects, flashlights, ambient and false directional audio, jumpscare budgets, hallucination systems, weathered textures, monster close-up encounters, and ordinary person prop aesthetics in Roblox horror games. Outputs directly implementable client/server atmosphere architecture and Studio acceptance standards.
---

# Roblox Horror Game Atmosphere Development Skill

This skill targets Roblox horror gameplay, focusing on building a controllable, reusable, low-performance-overhead atmosphere system centered around an **ordinary person protagonist perspective**. All runtime visual/audio/hallucination performances are driven on the client, with the server handling only state synchronization and budget validation. Fullscreen menu interfaces are reserved exclusively for the Lobby, and complex menu UIs are strictly prohibited during gameplay.

## Trigger Conditions

Execute this skill when any of the following conditions are met:

- Creating or refactoring `Lighting`, fog effects (`Atmosphere`), global illumination, and flashlight systems for a Roblox horror level.
- Scripting ambient audio layering, false directional audio triggers, or jumpscare schedulers and variant pools.
- Implementing frequency-restricted hallucination systems (standard normal tier: maximum of 4 triggers within 10 minutes).
- Creating gore-free weathered horror texture material specifications, monster close-up encounters, or ordinary person everyday/emergency prop visual appearance and feel.

## Execution Steps

### 1. Configure Lighting, Fog, and Flashlight Minimum Visibility Floor

- **Input**: Level scene region configuration, protagonist flashlight parameters, ambient baseline light minimum floor requirements.
- **Action**: Configure `Atmosphere` and ambient light parameters in `Lighting`, retaining a discernible minimum visibility floor (strictly avoid pure pitch black; ensure wall outlines, door frames, and floor alignment remain distinguishable under close-range or weak ambient light). Control the flashlight `SpotLight` brightness, cone angle, and subtle swaying in a client `LocalScript`, toggling state based on in-game status (refer to official documentation for `Lighting` `Atmosphere` and `SpotLight` property details).
- **Output**: `ReplicatedStorage/Modules/AtmosphereConfig.lua` and client flashlight control script.
- **Checkpoints**: Whether pure pitch black `0,0,0` areas completely lack visibility in dark and foggy zones; whether toggling the flashlight on/off is smooth and adheres to the in-game no-menu-UI principle.

```lua
-- ReplicatedStorage/Modules/AtmosphereConfig.lua
local AtmosphereConfig = {
	MinAmbientFloor = Color3.fromRGB(22, 24, 30), -- Minimum visibility floor, not pitch black
	FogDensityNormal = 0.28,
	FogDensityTension = 0.45,
	Flashlight = {
		Brightness = 2.2,
		Angle = 52,
		Range = 36,
		SwayAmplitude = 0.015,
	},
}

return AtmosphereConfig
```

### 2. Build Ambient Audio Layers and False Directional Audio System

- **Input**: Spatial audio source anchors, ambient background noise assets, false directional audio trigger zones and cooldown times.
- **Action**: Separate audio into persistent ambient noise layers (wind, aging pipes, low-frequency distant sounds) and single/short event layers. Spawn temporary `Part`s or `Attachment`s to the front-left or rear-left/right of the player to play "false directional audio" (such as footsteps, knocking, whispers), destroying the audio source after a short lifespan upon reaching or triggering, without binding to real dangerous entity locations.
- **Output**: `ReplicatedStorage/Modules/AudioCueRegistry.lua` and client spatial audio player.
- **Checkpoints**: Whether clipping/distortion or uncontrolled volume occurs during multi-source stacking; whether false directional audio is distinguishable from real threat directions to prevent players from forming mechanical conditional reflexes.

### 3. Establish Jumpscare Budget and Variant Scheduler

- **Input**: Match duration, jumpscare cooldown window, available jumpscare variant list (audio spikes, lighting flashes, falling objects, occluder flashes).
- **Action**: Maintain a jumpscare budget counter and minimum interval timer on the client, enforcing rotation across different variants (strictly prohibiting identical back-to-back jumpscare routines); insert calm buffer periods after high-intensity events to prevent sensory fatigue.
- **Output**: `ReplicatedStorage/Modules/JumpscareBudget.lua` and variant scheduler module.
- **Checkpoints**: Whether high-frequency back-to-back jumpscares occur within a short period; whether the same variant is mindlessly and repetitively triggered.

```lua
-- ReplicatedStorage/Modules/JumpscareBudget.lua
local JumpscareBudget = {
	MaxPerFiveMinutes = 2,
	MinIntervalSeconds = 45,
	Variants = { "AudioSpike", "LightFlicker", "PropDrop", "ShadowPeek" },
}

function JumpscareBudget.canTrigger(lastTriggerClock: number, recentCount: number, nowClock: number): boolean
	if (nowClock - lastTriggerClock) < JumpscareBudget.MinIntervalSeconds then
		return false
	end
	return recentCount < JumpscareBudget.MaxPerFiveMinutes
end

return JumpscareBudget
```

### 4. Implement Normal-Tier Hallucination System (Max 4 Times per 10 Minutes)

- **Input**: Player's current sanity/tension state, trigger records of hallucinations within a 10-minute sliding time window, hallucination manifestation types (visual ghosting/afterimages, spatial audio offsets, local lighting distortions).
- **Action**: Strictly enforce the **normal-tier budget: maximum 4 triggers within 10 minutes** in the client hallucination controller. Timed-out hallucinations must clean up temporary special effects/audio upon ending, ensuring real collision boxes or core level puzzle states are not altered; retain only minimal status cues during gameplay without popping up menu UIs.
- **Output**: `ReplicatedStorage/Modules/HallucinationController.lua` (client-executed).
- **Checkpoints**: Verify whether hallucination trigger counts strictly remain `<= 4` in any continuous 10-minute window; verify whether the scene and player state cleanly recover after the hallucination ends.

```lua
-- ReplicatedStorage/Modules/HallucinationController.lua
local HallucinationController = {}
HallucinationController.WINDOW_SECONDS = 600
HallucinationController.MAX_PER_WINDOW_NORMAL = 4

local triggerTimestamps: { number } = {}

local function pruneOld(nowSec: number)
	local kept = {}
	for _, ts in ipairs(triggerTimestamps) do
		if (nowSec - ts) <= HallucinationController.WINDOW_SECONDS then
			table.insert(kept, ts)
		end
	end
	triggerTimestamps = kept
end

function HallucinationController.tryTrigger(nowSec: number, variantName: string): boolean
	pruneOld(nowSec)
	if #triggerTimestamps >= HallucinationController.MAX_PER_WINDOW_NORMAL then
		return false
	end
	table.insert(triggerTimestamps, nowSec)
	-- Execute non-lethal hallucination manifestations on the client (e.g., brief afterimages/localized audio), then clean up
	return true
end

return HallucinationController
```

### 5. Standardize Gore-Free Weathered Textures and Material Aesthetics

- **Input**: Texture asset list and weathering rules for walls, floors, furniture, doors, windows, and props.
- **Action**: Express age and oppressiveness using mold spots, peeling paint, water stains, dust, rust, cracks, and old dirt; **strictly prohibit gore, severed limbs, entrails, and other bloody depictions**. Uniformly control texture resolution, surface roughness, and normal map details to balance atmosphere and rendering frame rate.
- **Output**: Art texture and material naming/review checklist (embedded in project specification documentation or configuration tables).
- **Checkpoints**: Whether all scene textures and models contain zero gore elements; whether damp/metal/wooden surfaces look natural without overexposure under flashlight beam reflections.

### 6. Choreograph Monster Close-Up Encounters and Ordinary Person Prop Aesthetics

- **Input**: Monster close-up encounter trigger distance, camera/viewpoint constraint parameters, ordinary person prop list (e.g., aging flashlights, lighters, dry batteries, keys, notebooks, emergency glow sticks).
- **Action**:
  - **Monster Close-Up Encounter**: During close-range encounters, guide camera focus and short intense pressure while avoiding locking the player's perspective for too long or breaking basic movement responsiveness. Smoothly return control after the encounter ends.
  - **Ordinary Person Prop Aesthetics**: Props must use mundane, inexpensive, or emergency civilian appearances, **strictly prohibiting tactical gear aesthetics** (e.g., military-spec tactical vests, military rail firearms, special forces night vision goggles, special forces radios); hand-holding and inspection animations should reflect an ordinary person's unfamiliarity, slight trembling, and battery/consumable limitations.
- **Output**: `ReplicatedStorage/Modules/EncounterConfig.lua` and prop visual/feel configurations.
- **Checkpoints**: Whether prop visuals and animations align with "ordinary person survival" rather than "tactical squad raid"; whether the monster close-up encounter transitions smoothly into subsequent escape/interaction.

## Roblox Platform Pitfalls

- **Pure Pitch Black Causes Disorientation and Frustration**: Adjusting ambient light or fog until structures are completely invisible causes players to repeatedly hit walls and get stuck in complex indoor environments; you must retain a "minimum visibility floor that is not pitch black."
- **Erroneously Stuffing Lobby Menu UIs into Gameplay**: Placing large pause menus, settings panels, or mode selection UIs inside gameplay breaks immersion and increases input conflicts; menu UIs belong exclusively in the lobby.
- **Confusing Client and Server States**: Hallucinations, false directional audio, and jumpscare camera twitches are heavily client-side experiences. If all of them go through server broadcasting or tamper with server physics collisions, latency and anti-cheat/sync risks will easily arise.
- **Tactical Gear Style Disruption**: Horror atmosphere relies on vulnerability and uncertainty; once tactical gear props appear, player character power expectations rise, diluting horror tension.
- **Frame Drops from Stacking High-Frequency FX and Audio**: Excessive dynamic light sources, high-frequency particles, and uncollected `Sound` instances easily cause lag on low-end mobile devices (refer to official documentation: Roblox Mobile Performance Optimization and Sound Playback Management).

## Verification Methods

| Dimension | Verification Item | Execution Steps | Pass Criteria | Troubleshooting |
| :--- | :--- | :--- | :--- | :--- |
| **Devices** | Frame rate and touch/mouse-keyboard responsiveness on PC and low-to-mid-end mobile devices | Play continuously for 10 minutes in Studio Emulator and on physical low-end target devices | Controlled frame rate fluctuations; flashlight, movement, and interaction show no obvious frame drops or keybinding conflicts | Check the number of simultaneously active dynamic light sources, particle emission rates, and un-destroyed temporary instances |
| **Scene** | Dark area minimum visibility floor, gore-free weathered textures, separation of lobby and gameplay UIs | Traverse the darkest corridors, fog zones, and core prop points; enter the lobby and gameplay scenes respectively | Spatial outlines remain discernible in dark areas; zero gore textures present; menu UIs displayed only in the lobby | Increase `MinAmbientFloor` or adjust fog density curves; review texture libraries and clean up in-game menu GUIs |
| **Steps** | Lighting/fog/flashlight, false directional audio, jumpscare variants, hallucination cap, monster close-up encounters, ordinary person props | Trigger full encounter flow and record hallucination and jumpscare trigger timestamps over 10 minutes | Hallucinations `<= 4` times in 10 minutes; jumpscare variants are not consecutively monotonous; close-up encounters exit smoothly; props lack tactical aesthetics | Check time window cleanup logic, variant rotation weights, and camera/state recovery callbacks |
| **Pass Criteria** | Overall atmosphere and rule compliance | Check item by item against all checkpoints in this skill | All checkpoints passed with no blocking error messages | Locate non-compliant modules and revert to corresponding execution steps for re-tuning |
| **Troubleshooting** | Locating trigger count overruns or control handling anomalies | Print timestamp logs and state machine transition logs for `HallucinationController` and `JumpscareBudget` | Logs show budget interception taking effect and state machine closing loops without leftover state | Fix window calculation boundaries, duplicate listener bindings, or uncleaned `Tween`/`Sound` references |
