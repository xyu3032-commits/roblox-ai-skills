---
name: roblox-fps-gunfeel-camera
description: Builds and tunes responsive first-person gun feel and camera behavior in Roblox, for use when implementing recoil, aiming, viewmodels, camera motion, or platform-specific sensitivity in a Luau FPS.
---

## When to Use

Use this skill when implementing or tuning the parts of a Roblox first-person shooter that affect how aiming, firing, and moving feel to the player. This includes:

- Camera recoil and recoil recovery.
- Aim-down-sights (ADS) transitions and field-of-view (FOV) changes.
- First-person viewmodel positioning, sway, and movement bob.
- Camera shake and other effects triggered by firing, explosions, or movement.
- Sensitivity scaling between hipfire and ADS.
- Input and camera differences between desktop, controller, and mobile.

Use it alongside the game’s weapon, input, and networking systems. Determine which script owns camera control before changing it. A Roblox experience may use the default camera scripts, a custom camera controller, or a framework. Two systems writing `CurrentCamera.CFrame` or `FieldOfView` at the same time will fight and produce jitter, unexpected easing, or inconsistent aiming.

This skill concerns presentation and input feel. Camera and viewmodel effects may run on the client, but the server must remain responsible for validating shots and deciding whether they hit. A client’s recoil animation, aim state, or reported camera direction is not authoritative evidence of a hit.

## Core Principles

### Keep presentation and hit validation separate

Run recoil, sway, bob, FOV animation, and cosmetic camera shake locally. These effects exist to make the weapon feel responsive; they do not establish where a shot hit. The server must validate firing requests using the game’s server-side weapon rules, such as fire rate, ammunition, range, and the server’s hit-detection approach.

Do not let a client send “I hit this target” as proof. Do not use the camera’s visually recoiled direction as a substitute for server-side shot validation. Decide explicitly whether gameplay shot direction follows the player’s aim before recoil, after recoil, or a separate server-approved spread model. Keep that rule consistent and documented.

### Give each camera property one owner

Make one camera system responsible for the final camera transform and FOV. If the game uses Roblox’s default camera controls, apply visual offsets after those controls have updated. `RunService:BindToRenderStep()` lets a client schedule an update relative to the camera render priority; `Enum.RenderPriority.Camera.Value + 1` is a common point for effects that read the camera result and then add a visual offset.

Use a unique binding name, and call `RunService:UnbindFromRenderStep()` when the owning controller is destroyed or replaced. Avoid creating a new render binding on every equip, respawn, or ADS transition.

The active camera is available through `Workspace.CurrentCamera`. It can be replaced during play, so code that caches it should detect when `CurrentCamera` changes or read it when updating. A first-person viewmodel can be placed under the camera and positioned from the camera’s current `CFrame` each frame. A `ViewportFrame` is another option for rendering a separate viewmodel, but it needs its own camera and synchronization logic. Choose one rendering approach and account for its animation, lighting, and depth behavior.

### Make recoil readable and recoverable

Treat recoil as a controlled movement with three parts:

1. **Kick:** a fast visual movement when the weapon fires.
2. **Pattern:** a deliberate sequence or bounded variation across repeated shots.
3. **Recovery:** a smooth return toward the player’s aim.

Define recoil values in documented units, such as degrees of pitch and yaw. As a starting point, test a single-shot pitch kick around 0.4–1.2 degrees, with yaw variation around 0.1–0.5 degrees. A heavier weapon may use more, but confirm that the sight remains readable and the player can still track a target. Recoil should not snap back instantly, oscillate indefinitely, or accumulate without a clear cap.

Use a spring or exponential decay for recovery. Tune the response so a short burst settles promptly while sustained fire still communicates weapon weight. For a spring, keep velocity and displacement bounded, and use `deltaTime` so recovery behaves consistently at different frame rates. Avoid frame-count-based decay such as subtracting a fixed amount every render frame.

Decide whether recoil controls only the viewmodel, the camera, or both. Small viewmodel movement can communicate firing while camera recoil communicates aim disruption. If both are used, coordinate their directions and magnitudes; independent large impulses often look like the gun is separating from the player’s aim.

### Treat ADS as a coordinated transition

ADS should change the weapon pose, sight alignment, sensitivity, and optionally FOV as one coherent state transition. Use a short, smooth transition, commonly about 0.12–0.25 seconds for a responsive rifle. Heavier or slower weapons can take longer. If the player releases aim during the transition, reverse from the current value rather than snapping to either endpoint.

Roblox exposes `Camera.FieldOfView` in degrees. Keep FOV in a known range and interpolate it intentionally. For example, a game might use 80 degrees at hipfire and 65 degrees while aiming; these are starting values, not universal defaults. Lower FOV makes the image appear more zoomed and can also make motion feel more intense. If the weapon already aligns visually through its ADS pose, a large FOV reduction may over-zoom the sight and make tracking uncomfortable.

Do not change FOV in one script while another camera or zoom system is also changing it. Establish a base FOV and have the camera owner calculate the final value from the current state.

### Scale sensitivity by angular intent

ADS sensitivity should be chosen by how much the player must move their input to rotate the camera, rather than by matching a particular screen-space distance at only one resolution. If a custom camera controller consumes input deltas, a simple starting rule is:

`ADS angular sensitivity = hipfire angular sensitivity × ADS multiplier`

A multiplier between 0.5 and 0.8 is a useful initial range. Tune it with the actual ADS FOV and sight picture. Lower multipliers give finer control, but can make target switching feel sluggish.

For default Roblox camera controls, verify how the experience’s existing sensitivity settings work before adding another multiplier. Do not multiply the same input in both the input handler and camera controller. Keep sensitivity scaling in one place, preserve the player’s configured sensitivity, and expose separate hipfire and ADS values only if the game supports them clearly.

Desktop mouse input, gamepad input, and touch input do not arrive in identical forms. A desktop implementation can use `UserInputService:GetMouseDelta()` when the mouse is appropriately locked. Mobile camera rotation is usually driven by touch gestures and Roblox’s camera controls; do not assume mouse delta represents touch movement. If implementing a custom touch camera, process touch movement through the game’s input handling and test it on an actual device.

### Keep viewmodel motion subordinate to aiming

Viewmodel sway and bob should add weight without making the weapon obscure the target or move away from the reticle. Start with small offsets: roughly 0.2–0.8 degrees of rotational sway and a few hundredths to a few tenths of a stud of positional movement. Tune against the actual weapon, screen size, and camera FOV.

Use smoothed motion and clamp offsets. Mouse-driven sway should respond to camera input and ease toward a bounded target; movement bob should respond to movement speed and return to rest when stationary. Avoid adding independent random noise every frame. Random motion is difficult to track, can look like replication jitter, and is more likely to cause discomfort.

### Use restrained camera shake

Camera shake should communicate an event without preventing the player from aiming. Prefer small, brief offsets that decay smoothly. For routine firing, a starting camera rotation of about 0.1–0.4 degrees and positional movement below 0.05 studs is often enough to test. Large explosions may need more, but use a short duration and compare against a no-shake option.

Keep shake low-frequency and bounded. Avoid fast repeated roll, vertical oscillation, or large positional movement, especially when effects stack. Combine simultaneous shake sources into one camera effect with a total amplitude cap. Offer a setting to reduce or disable nonessential camera shake, and ensure critical aim information does not depend on the shake.

## Workflow

1. **Inspect the existing camera and weapon architecture.** Find scripts that read input, set `Workspace.CurrentCamera.CFrame`, set `FieldOfView`, position the viewmodel, and send firing requests. Identify the single camera owner and the server’s shot-validation path before editing.

2. **Write down the intended behavior.** Record the hipfire and ADS FOV, ADS transition duration, recoil units and recovery time, viewmodel offsets, and sensitivity rules. Specify whether recoil affects the visual camera, weapon model, or both. State which client values are presentation only.

3. **Choose the viewmodel rendering method.** For a camera-attached viewmodel, parent the model to the current camera and use `Model:PivotTo()` to position it relative to the camera. Ensure the model and its parts are configured for local presentation and do not interfere with world collision or shot detection. For a `ViewportFrame`, provide a separate camera and update it to track the player’s view; verify that the frame’s lighting and depth behavior fit the intended look.

4. **Build a stable update loop.** Use one `BindToRenderStep` binding for camera-dependent presentation, scheduled after Roblox’s camera update when appropriate. Update the camera offset and viewmodel from a stable base each frame. Use `deltaTime` for smoothing and recovery. Unbind when the controller is removed, and handle camera replacement.

5. **Implement recoil as state, not accumulated camera edits.** Store recoil displacement and recovery velocity, or store a bounded target offset. On each shot, add a controlled kick. On each update, recover toward the baseline. Apply the resulting visual transform once per frame. Test single shots, short bursts, long bursts, and interrupted firing.

6. **Implement ADS as a reversible transition.** Track the current ADS blend between 0 and 1. Use that blend to interpolate weapon pose, FOV, and ADS sensitivity. When aim input changes, update the target and continue smoothly from the current blend. Do not restart from an endpoint on every input event.

7. **Add motion in layers.** Add idle sway first, then movement bob, then firing motion, then environmental shake. Test each layer alone before combining them. Set a total bound for camera rotation and position so simultaneous effects cannot exceed a comfortable range.

8. **Tune input on each target platform.** On desktop, check mouse lock state, sensitivity settings, and high-DPI behavior. On gamepad, tune stick dead zones, response curves, and ADS scale separately. On mobile, test thumb reach, touch-camera interaction, UI overlap, and whether viewmodel motion masks the center of the screen. Avoid assuming one input scale works across all three.

9. **Check the server boundary.** Confirm that recoil, camera CFrame, viewmodel state, and client hit claims cannot directly authorize damage. Verify that the server applies fire-rate, ammunition, range, and hit-validation rules independently of cosmetic camera animation.

10. **Tune through repeatable scenarios.** Use the same target distance and weapon for each pass. Record the settings, compare hipfire and ADS, and change one category at a time. Ask a tester to track a moving target and make repeated small corrections; a camera effect that looks good while standing still can feel poor during tracking.

## Luau Patterns

The following examples show client-side presentation patterns. Integrate them into the game’s existing camera and weapon controllers, and avoid binding multiple controllers that write the same camera.

**Camera recoil with bounded, time-based recovery:**

```lua
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local recoil = Vector2.zero -- X = pitch degrees, Y = yaw degrees
local recoveryRate = 10
local bindingName = "WeaponCameraRecoil"

local function addRecoil(pitchDegrees: number, yawDegrees: number)
	recoil += Vector2.new(pitchDegrees, yawDegrees)
	recoil = Vector2.new(
		math.clamp(recoil.X, -8, 8),
		math.clamp(recoil.Y, -5, 5)
	)
end

RunService:BindToRenderStep(
	bindingName,
	Enum.RenderPriority.Camera.Value + 1,
	function(deltaTime: number)
		local camera = Workspace.CurrentCamera
		if not camera then
			return
		end

		-- Exponential recovery is stable across frame rates.
		local decay = math.exp(-recoveryRate * deltaTime)
		recoil *= decay

		camera.CFrame *= CFrame.Angles(
			math.rad(-recoil.X),
			math.rad(recoil.Y),
			0
		)
	end
)

-- Call addRecoil from the local firing presentation code.
-- Call RunService:UnbindFromRenderStep(bindingName) when this controller ends.
```

This example is intentionally simple. A production weapon may use a spring with velocity, a pattern indexed by shot number, and controlled per-shot variation. Ensure the camera controller updates its base camera transform before this binding applies the visual offset. Keep the server’s hit validation independent of this client-only transform.

**Camera-attached viewmodel with smoothed desktop sway:**

```lua
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local viewmodel = script.Parent :: Model
local bindingName = "FirstPersonViewmodel"
local baseOffset = CFrame.new(0.65, -0.65, -1.15)

local sway = Vector2.zero
local maxSwayDegrees = 0.8
local swayResponse = 14

viewmodel.Parent = Workspace.CurrentCamera

RunService:BindToRenderStep(
	bindingName,
	Enum.RenderPriority.Camera.Value + 1,
	function(deltaTime: number)
		local camera = Workspace.CurrentCamera
		if not camera then
			return
		end

		if viewmodel.Parent ~= camera then
			viewmodel.Parent = camera
		end

		-- Use mouse delta only for a mouse-driven camera.
		local mouseDelta = UserInputService:GetMouseDelta()
		local target = Vector2.new(
			math.clamp(-mouseDelta.Y * 0.04, -maxSwayDegrees, maxSwayDegrees),
			math.clamp(-mouseDelta.X * 0.04, -maxSwayDegrees, maxSwayDegrees)
		)

		local alpha = 1 - math.exp(-swayResponse * deltaTime)
		sway = sway:Lerp(target, alpha)

		local swayRotation = CFrame.Angles(
			math.rad(sway.X),
			math.rad(sway.Y),
			0
		)

		viewmodel:PivotTo(camera.CFrame * baseOffset * swayRotation)
	end
)

-- Unbind when the viewmodel controller is removed.
```

Provide a separate touch or gamepad sway source when those platforms need one. Do not treat `GetMouseDelta()` as a general touch-input API. If the camera is replaced, this loop reparents the model to the new camera; production code should also manage viewmodel lifecycle and avoid leaving old model instances behind.

**ADS FOV transition with Roblox’s `TweenService`:**

```lua
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local hipfireFov = 80
local adsFov = 65
local adsDuration = 0.18
local activeTween: Tween? = nil

local function setAiming(isAiming: boolean)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end

	if activeTween then
		activeTween:Cancel()
	end

	local targetFov = if isAiming then adsFov else hipfireFov
	activeTween = TweenService:Create(
		camera,
		TweenInfo.new(adsDuration, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ FieldOfView = targetFov }
	)
	activeTween:Play()
end
```

Use this pattern only if the same camera system owns FOV. If another system changes FOV for sprinting, vehicles, or other effects, calculate one final FOV from those states instead of starting competing tweens.

## Platform Pitfalls

- **Multiple camera writers:** A default camera update, custom controller, recoil script, and ADS script can overwrite each other. Assign camera transform and FOV ownership explicitly. Bind visual effects at a deliberate render priority and test for one-frame jitter.

- **Camera replacement and respawn:** `Workspace.CurrentCamera` may change. A cached camera reference or viewmodel parent can become stale. Recheck the current camera in the update loop or listen for camera changes, then restore the viewmodel and FOV state as needed.

- **FOV drift:** Repeatedly adding to `FieldOfView` can make it drift over time. Derive FOV from a stable base and current state, or tween to a defined target. Restore the appropriate base value when the weapon or camera controller is removed.

- **Desktop mouse assumptions:** `GetMouseDelta()` depends on the mouse input mode and is not a universal camera input source. Verify mouse locking and the game’s configured sensitivity. Do not apply hipfire or ADS scaling twice.

- **Mobile camera conflicts:** Roblox touch camera controls and custom touch controls can overlap. Test touch gesture areas alongside fire and ADS buttons. A custom camera should consume touch movement in a deliberate way and should not accidentally interpret UI presses as camera movement. Keep important buttons reachable and avoid forcing large, rapid camera motion during normal play.

- **Gamepad response:** Stick input may need a dead zone and a response curve. Mouse and stick sensitivity numbers are not directly comparable. Tune stick turn speed and ADS precision with a controller, including slow corrections and fast turns.

- **Motion discomfort:** Fast roll, repeated vertical shake, large FOV pulses, and unbounded stacked shake can make the camera hard to tolerate. Provide reduced shake where appropriate, keep recoil recovery smooth, and check the effect while moving and aiming.

- **Viewmodel clipping and obstruction:** A camera-attached model may intersect walls or cover the center of the screen. Test near walls, with different weapon lengths, and at the game’s minimum and maximum FOV. Keep weapon geometry out of the reticle area unless the design intentionally uses a sight picture.

- **Frame-rate dependence:** Fixed per-frame offsets or decay behave differently at 30, 60, and 120 FPS. Use `deltaTime` for smoothing, recovery, and timed effects. Check that a hitch does not cause a large single-frame camera jump.

- **Replication confusion:** Cosmetic viewmodels and camera effects belong on the local client. Do not assume a camera transform is replicated as reliable shot authority. Keep server firing and hit decisions separate from local visual feedback.

## Verification

Verify the feature in Roblox Studio and on the devices the game supports. Use a test place with a stationary target and a moving target, and test one weapon at a time.

In Studio, confirm that a single shot causes one bounded recoil response and that the camera returns smoothly to baseline. Fire a short burst and a sustained burst; verify that recoil does not grow without limit, reverse direction unexpectedly, or shake between frames. Stop firing midway through recovery and confirm that the camera settles from its current state.

Check ADS from hipfire and back. Confirm that weapon pose, sensitivity, and FOV begin transitioning together, can reverse mid-transition, and reach their intended endpoints. Check the actual `Camera.FieldOfView` values and make sure no other script changes them unexpectedly. Compare target tracking at the same distance in hipfire and ADS.

Inspect the viewmodel while idle, moving, jumping, turning rapidly, and standing near a wall. It should stay attached to the active camera, remain visible, and avoid obstructing the reticle. Test after respawn and after changing weapons to catch duplicate render bindings or stale camera parents.

Test at multiple Studio client window sizes and frame rates. Compare motion at approximately 30, 60, and 120 FPS, including a brief frame hitch. Recovery duration and sway response should remain close in real time, without a large jump after the hitch.

Use Studio’s device emulation to catch layout and basic input issues, then verify camera feel on physical mobile hardware and a gamepad where available. Test thumb reach, camera gestures, aiming, firing, and simultaneous input. Desktop emulation does not prove mobile touch feel, and a mouse test does not prove stick response.

Finally, inspect the firing path. Confirm that disabling or modifying local recoil does not change the server’s fire-rate checks, ammunition rules, range limits, or hit validation. Client-side recoil is a visual effect; a valid gameplay result must still be determined by the server’s weapon logic.

## Tuning Checklist

- [ ] One system owns the camera transform and one system owns the final FOV.
- [ ] Render-step bindings have unique names and are removed when their controller ends.
- [ ] Viewmodel positioning follows the active `Workspace.CurrentCamera`.
- [ ] Single-shot recoil is noticeable but keeps the target trackable; begin around 0.4–1.2 degrees of pitch.
- [ ] Recoil pattern is bounded, documented in degrees, and consistent with the weapon’s intended weight.
- [ ] Recovery uses elapsed time and settles smoothly after single shots and bursts.
- [ ] ADS transition is reversible and usually begins around 0.12–0.25 seconds.
- [ ] Hipfire and ADS FOV values are explicit, measured in degrees, and do not drift.
- [ ] ADS sensitivity is applied once; begin testing around 0.5–0.8 of hipfire angular sensitivity.
- [ ] Sway and bob remain small, smoothed, and bounded; they do not obscure the reticle.
- [ ] Camera shake is brief, capped when effects stack, and reducible where appropriate.
- [ ] Desktop mouse, gamepad, and touch input have been tuned with their own input behavior in mind.
- [ ] Respawn, weapon changes, camera replacement, and interrupted ADS transitions work cleanly.
- [ ] The server validates firing and hits independently of local recoil, camera state, and viewmodel animation.
