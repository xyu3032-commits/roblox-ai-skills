---
name: roblox-screen-effects
description: Use when developers need to implement damage red flashes, low-health visual effects, toxic fog erosion, underwater environments, day-night atmospheric transitions, or performance tier toggles, serving to standardize and conservatively configure Lighting post-processing effects in Roblox projects while ensuring smooth performance across all graphics settings.
---

# Roblox Screen Effects and Post-Processing Implementation Guide

## Trigger Conditions
- When a player takes damage, has low health, is poisoned, or enters an underwater area, requiring dynamic switching or blending of screen visual effects.
- When implementing time-based or gameplay-driven day-night lighting transitions.
- When adding screen effects for horror games or strong visual style projects while accounting for photosensitive epilepsy warnings and performance degradation on low-end devices.

---

## Steps

### 1. Centralized Management and Service Architecture Initialization
1. **Step Description**: Create an effect configuration folder under `ReplicatedStorage`, and write a unified effect management client script (`Client`) in `StarterPlayerScripts`.
2. **Input Actions**:
   - Write a `ScreenEffectManager` script responsible for centrally caching references to effect instances under the `Lighting` service.
   - Ensure all post-processing effect instances (`ColorCorrectionEffect`, `BloomEffect`, `DepthOfFieldEffect`, `SunRaysEffect`, `BlurEffect`) are explicitly attached as children under `Lighting`, prohibiting frequent creation and destruction of instances at runtime.
3. **Output**: Establish an extensible, singleton-architecture effect controller.
4. **Checkpoint**: Print `Lighting` children to confirm all post-processing objects are ready when the client loads.

### 2. Restrained Configuration of Basic Post-Processing Properties
1. **Step Description**: Set safe thresholds for the global base environment according to Roblox engine physics and visual standards to prevent overexposure or color distortion.
2. **Input Actions**:
   - Adjust `BloomEffect`: keep `Intensity` between `0.1` and `0.4`, set `Threshold` between `0.9` and `1.2` to avoid large-area highlight bleeding.
   - Adjust `ColorCorrectionEffect`: keep the absolute value of individual changes to `Saturation` and `Contrast` within the `[-0.2, 0.3]` range.
   - Configure `DepthOfFieldEffect`: enable only during cinematic cutscenes or high-precision aiming, dynamically adjusting `InFocusRadius` and `FarIntensity`.
3. **Output**: A set of eye-friendly, aesthetically modern base global filter parameters.
4. **Checkpoint**: Toggle preview between high graphics (Graphics Level 21) and low graphics (Graphics Level 1) to confirm no large area of harsh white spots appears.

### 3. Implement Status Filters: Damage Red Flash and Low-Health Pulsing
1. **Step Description**: Dynamically drive the color tint of `ColorCorrectionEffect` and the blurriness of `BlurEffect` using `TweenService` or `RunService`.
2. **Input Actions**:
   - Damage red flash: Instantly change `ColorCorrectionEffect.TintColor` to a reddish value (e.g., `Color3.fromRGB(255, 180, 180)`), and smoothly restore it to pure white `Color3.fromRGB(255, 255, 255)` within `0.2` seconds via `TweenService`.
   - Low-health state: When health drops below the threshold, enable `BlurEffect` (set `Size` to `2` through `5`), and use `math.sin` combined with `os.clock()` to make `ColorCorrectionEffect.Saturation` or `TintColor` pulse periodically.
3. **Output**: Immersive dynamic negative status feedback that does not cause severe player discomfort.
4. **Checkpoint**: Trigger a damage event to confirm the red flash animation is smooth without stuttering, and that filters completely reset with no leftover effects upon exiting the low-health state.

### 4. Implement Environmental Filters: Toxic Fog and Underwater Immersion
1. **Step Description**: Simulate extreme environments using `BlurEffect`, `ColorCorrectionEffect`, and `Atmosphere`.
2. **Input Actions**:
   - Toxic fog area: Set `ColorCorrectionEffect.TintColor` to a fluorescent green (e.g., `Color3.fromRGB(180, 255, 180)`), and simultaneously increase `BlurEffect.Size` to around `8`.
   - Underwater area: Enable a deep blue/cyan `ColorCorrectionEffect.TintColor`, significantly lower `SunRaysEffect.Intensity`, and coordinate with `Terrain` water physical properties.
3. **Output**: Spatial-aware area effect switching logic.
4. **Checkpoint**: Ensure smooth transitions with no sudden jumps or visual glitches when character enters or exits specific zones.

### 5. Smooth Day-Night Atmosphere and Time Transition
1. **Step Description**: Smoothly transition `Lighting.ClockTime`, `Lighting.Brightness`, and properties of various post-processing objects via script to achieve natural day-night cycles.
2. **Input Actions**:
   - Use `TweenService` on `Lighting.ClockTime` to shift from daytime (e.g., `14`) to nighttime (e.g., `0`).
   - During the time transition, simultaneously reduce `SunRaysEffect.Intensity` to `0` and enhance night-specific `BloomEffect`.
3. **Output**: Seamless time progression of lighting and atmospheric ambiance.
4. **Checkpoint**: Fast-forward time during testing to verify that shadow directions, Sky, and post-processing intensity change in sync without logical conflicts.

### 6. Performance Tiering and Player Preference Toggle Integration
1. **Step Description**: Implement quality tier degradation strategies and mandatorily provide photosensitivity warnings and effect attenuation toggles to meet horror game and accessibility requirements.
2. **Input Actions**:
   - Listen to `UserSettings():GetService("UserGameSettings").SavedQualityLevel` or monitor client frame rates (`RunService.RenderStepped` frame intervals).
   - When a low-end device is detected or the player enables "Reduce Flashing / Disable Screen Effects" in settings, dynamically disable `BlurEffect` and `DepthOfFieldEffect`, and set high-cost `BloomEffect` intensity to zero.
   - Horror game specific: Provide options at game launch or in the settings menu to ensure extreme flashing effects (e.g., lightning flashes, high-frequency red flashes) can be completely turned off, while maintaining a minimum visibility floor (Ambient brightness must not remain pitch black `0,0,0` indefinitely).
3. **Output**: An options control system that balances low-spec performance and compliance.
4. **Checkpoint**: Toggle switches in the settings menu to confirm all full-screen post-processing effects instantly unrender or stop rendering without errors.

---

## Roblox Platform Pitfalls
- **Mobile and Low-End Device Rendering Overhead**: `DepthOfFieldEffect` and high-intensity `BlurEffect` impose heavy GPU fill rate overhead on mobile and low-end devices, causing severe frame drops. They must be disabled or attenuated by default under low graphics settings.
- **Replication Latency from Modifying Lighting Instance Properties**: Frequently modifying post-processing properties directly on the server will cause noticeable network latency and visual jitter on clients. All dynamic post-processing effects **must** be calculated and executed locally on the client (Client Script).
- **Exposure Conflicts**: When `Lighting.Technology` is set to Future, excessive brightness or exposure compensation in `ColorCorrectionEffect` can easily cause localized extreme overexposure (blinding white). Carefully calibrate in conjunction with `Lighting.ExposureCompensation`.
- **Photosensitivity Compliance Risk**: High-frequency, intense full-screen red/white flashing can trigger photosensitive seizures. Games violating accessibility guidelines or failing to provide a flash toggle face compliance review risks on the Roblox platform, so strict adherence is required.

---

## Verification Methods

### Device Scenario Steps
1. **PC High Graphics Test**: Set `GraphicsMode` to Automatic in Roblox Studio, manually max out the graphics level (Level 21), enter Play mode to trigger effects, and visually inspect color blending and transition smoothness.
2. **Mobile/Low-End Emulation Test**: Set the graphics level to minimum (Level 1) in Studio's device emulator, trigger damage red flashes and toxic fog, and check for screen tearing, severe stuttering, or lingering effects that fail to clear.
3. **Setting Toggle Test**: Open the in-game settings menu, check "Disable Screen Effects" or "Reduce Flashing," and verify that full-screen blur and intense red flashes are successfully removed without impacting core game interactions.

### Acceptance Criteria
- All post-processing transitions occur smoothly on the client without visual latency caused by server synchronization.
- Under low graphics or with effects disabled, frame rate (FPS) remains stable with no redundant rendering pipeline overhead.
- Horror games or intense visual scenarios include clear photosensitivity warnings, and core flashing/effects provide a toggle option to disable them.

### Troubleshooting
- **Symptom**: The screen flickers or momentarily turns completely black during effect transitions.
  - **Troubleshooting**: Check whether the client and server are concurrently modifying the same `Lighting` property. Ensure logic is consolidated into a single client script.
- **Symptom**: Frame rate drops below 20 FPS on low-end devices when toxic fog or underwater effects are enabled.
  - **Troubleshooting**: Check whether `BlurEffect.Size` exceeds the safe range (recommended not to exceed `10`), or if depth of field and heavy blur failed to automatically downgrade/disable under low graphics quality.
