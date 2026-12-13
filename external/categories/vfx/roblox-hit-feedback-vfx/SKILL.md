---
name: roblox-hit-feedback-vfx
description: Used when developers need to build a hit feedback system for action, fighting, or shooter games to implement hitstop, screen shake, hit flash, audio-visual sync, and VFX throttling while ensuring server security and mobile performance.
---

# Roblox Hit Feedback and Hit VFX Pipeline

## Trigger Conditions

In Roblox experience development, execute this specification when the following requirements arise:
- Characters/entities receive damage interactions such as melee strikes, firearm hits, or explosion collateral.
- High-impact feedback components need to be implemented: hit flash, hitstop, tiered screen shake, floating damage direction indicator (Damage Indicator), damage popups, and dynamic knockback.
- Issues caused by high-frequency attacks need to be resolved, such as client particle explosion, Draw Call overload, Fillrate plunge, and cross-platform stuttering.

## Action Steps

### Step 1: Server-Authoritative Validation and Channel Separation

- **Input**: Interaction request initiated by the attacker (position, target identifier, skill/weapon ID).
- **Action**:
  1. The server performs validity checks (distance, line of sight occlusion, cooldown, state machine checks).
  2. After calculating stats, split network communication into two channels:
     - **Reliable Channel (Reliable RemoteEvent)**: Sends damage values and critical states (death, poise break) to settle health and damage popups.
     - **Unreliable Channel (UnreliableRemoteEvent)**: Sends purely visual/auditory data (hit body part, knockback impulse, attack intensity tier), broadcasting to clients in the surrounding area (e.g., within 100 studs).
- **Output**: Server-side validation logic; client-side network packet event dispatcher.
- **Checkpoint**: Observe `Data Ping` and packet bandwidth during high-frequency attacks via the Network stats panel (Ctrl+F7). Dropping non-critical visual packets must not affect health synchronization.

### Step 2: Client VFX Throttling and Resource Budget Control (Throttle Layer)

- **Input**: Hit broadcast data received by the client, target `Model`, hit intensity tier.
- **Action**:
  1. Maintain a hit target dictionary and timestamp tracking table `targetCooldowns[targetInstance]`.
  2. If the same target triggers effects repeatedly within 0.05 seconds (shotguns, multi-hit slashes, etc.), retain only the damage number and micro-shake, discarding the hit flash and heavy particles.
  3. Enforce hard budgets for mobile particles and fillrate:
     - Limit maximum total particles emitted per hit on mobile (`ParticleEmitter:Emit(count)`) to 5–8.
     - Limit the number of particle emitter instances coexisting in a single scene. Repeating `Instance.new("ParticleEmitter")` at high-frequency hit points is strictly prohibited; an Object Pool must be used.
- **Output**: Throttle controller module `FeedbackThrottle.lua`.
- **Checkpoint**: When 10 players on screen are hit simultaneously, the number of client `ParticleEmitter:Emit()` calls per second remains controlled with no script execution timeout warnings.

### Step 3: Hitstop / Micro-Freeze Implementation

- **Input**: Hit tier (Light 0.03s, Medium 0.06s, Heavy/Critical 0.1s).
- **Action**:
  1. On the local clients of the attacker and victim, retrieve their currently active `AnimationTrack` instances.
  2. Pause the animation speed of both attacker and victim: `animTrack:AdjustSpeed(0)`.
  3. For heavy hits, slightly adjust the current camera Field of View (FieldOfView - 1–2 degrees) on the client for visual impact.
  4. Use `task.delay(hitstopDuration, function() ... end)` to restore the original animation playback speed `animTrack:AdjustSpeed(1)` and revert the FOV.
- **Output**: Local hitstop controller `HitstopManager.lua`.
- **Checkpoint**: Do not suspend the entire process using `task.wait()` on the server; hitstop must execute strictly on the client and must not exceed 0.12 seconds, or players will perceive it as network latency.

### Step 4: Hit Material Flash and Hit Direction Indicator

- **Input**: Hit character `Model`, world position of the damage source.
- **Action**:
  1. **Hit Flash**:
     - Reuse the `Highlight` instance attached under the Character (or retrieve an instance from the object pool if it does not exist).
     - Set `Highlight.FillColor = Color3.fromRGB(255, 255, 255)`, `Highlight.FillTransparency = 0.3`, and `Highlight.OutlineTransparency = 1`.
     - Hold for 0.04 seconds, then immediately set `FillTransparency` back to 1 (to avoid exceeding Roblox's global limit of 31 visible Highlights).
  2. **Hit Direction Indicator**:
     - If the victim is the local player, calculate the angle between `Camera.CFrame.LookVector` and `(AttackerPosition - VictimPosition).Unit`.
     - Map this to the rotation angle (`UI.Rotation`) of an arched pointer on the screen UI, fading transparency from 0 to 1 and back out via `TweenService`.
- **Output**: Flash and direction feedback components.
- **Checkpoint**: When hits occur across the entire screen simultaneously, the active `Highlight` instance count must remain < 31; any excess must degrade to modifying only the base part `Color` or be skipped entirely.

### Step 5: Tiered Screen Shake and Physical Knockback Impulse

- **Input**: Hit intensity enum (Light, Medium, Heavy), target `HumanoidRootPart`, knockback vector.
- **Action**:
  1. **Camera Shake**:
     - Superimpose camera offsets within the `RunService.RenderStepped` pipeline; directly overwriting `Camera.CFrame` is forbidden. Use a Spring model or Perlin noise to generate CFrame increments:
       ```lua
       local offsetCFrame = CFrame.Angles(pitchNoise, yawNoise, rollNoise) * CFrame.new(xOffset, yOffset, 0)
       workspace.CurrentCamera.CFrame = workspace.CurrentCamera.CFrame * offsetCFrame
       ```
     - Tier parameters: Light (amplitude 0.2, duration 0.1s), Medium (amplitude 0.5, duration 0.2s), Heavy (amplitude 1.2, duration 0.35s).
  2. **Knockback**:
     - Victim knockback physics should be applied by its Network Owner, or on the server using `BasePart:ApplyImpulse(impulseVector)`.
     - Initial knockback velocity must include a slight upward angle (e.g., adding 15%–25% impulse on the Y axis) to break ground friction lockup and generate airborne or pushed-back momentum.
- **Output**: Camera shake spring module `CameraShaker.lua` and physical impulse application logic.
- **Checkpoint**: When a player is hit while jumping or moving, the camera experiences no severe frame skipping or detachment; `LinearVelocity` or `ApplyImpulse` does not cause heavy network rubberbanding of the character.

### Step 6: Microsecond Audio-Visual Alignment and Spatialization

- **Input**: Hit material (Metal/Flesh/Armor/Wood), 3D hit point coordinates.
- **Action**:
  1. Retrieve a hit sound `Sound` from a preloaded audio cache pool.
  2. Randomize pitch modulation: `sound.PlaybackSpeed = Random.new():NextNumber(0.92, 1.08)` to prevent audio fatigue during combos.
  3. Attach the sound to a non-collidable miniature `Attachment` instantiated at the hit point (returned to the object pool after 0.5s), enabling 3D spatial roll-off (`RollOffMaxDistance` set to 80–120 studs).
  4. Emit particles simultaneously with audio playback, ensuring the particle lifespan is triggered on the exact same frame as the audio Attack Phase.
- **Output**: Sound effect generator `HitAudioManager.lua`.
- **Checkpoint**: No audio popping, cracking, or sound throttling occurs during high-frequency combos (e.g., miniguns, rapid jabs).

## Roblox Platform Pitfalls

1. **Global Limit of 31 Highlights**:
   The Roblox engine limits rendering to a maximum of 31 `Highlight` instances on screen simultaneously. If multiple targets are hit at once, Highlights exceeding this limit will randomly fail to render or break visual consistency. You must strictly control flash duration (≤ 0.05s) or switch to temporarily modifying individual part material colors instead.
2. **Mobile Fillrate and Particle Budgets**:
   Mobile devices are extremely sensitive to large-area semi-transparent overlapping. Particle textures must not exceed 256x256, and using large-scale (Size > 10 studs) multi-layer smoke particles overlapping the hit point is strictly prohibited. Strictly enforce mobile budgets: halve particle emissions and disable high-cost lighting particles.
3. **CameraScript Race Conditions and Overrides**:
   Directly assigning `Camera.CFrame` inside `RenderStepped` without accounting for default camera scripts causes severe camera jitter. You must apply shake as a multiplied increment after default camera calculations finish, or set the priority in `BindToRenderStep` to `Enum.RenderPriority.Camera.Value + 1`.
4. **Network Physics Ownership Conflicts**:
   The victim's `NetworkOwnership` belongs to its client. If the server forcefully modifies `AssemblyLinearVelocity` directly, visual rubberbanding ("teleporting back then snapping back into place") occurs due to client-reported physics state. The preferred approach is for the server to sync only knockback velocity commands, allowing the victim client to apply the impulse or movement locally.
5. **Test Feel on Real Devices, Offline Studio Rendering Doesn't Count**:
   The Roblox Studio simulator features PC-grade rendering speeds and zero-latency physics; smooth screen shake, hitstop, and audio feedback in Studio do not guarantee a good experience on real devices. Mobile touch vibration, input lag, network jitter, and real-world FPS drops can completely ruin hit rhythm. All hit feedback must be validated based on real-world test data from physical mobile devices.

## Verification Methods

### 1. Devices and Environment
- **Low-end Mobile Devices**: Android devices (4GB RAM or lower, e.g., Mali-G52 tier GPU), iOS devices (iPhone 11 tier).
- **Network Conditions**: Use network simulation tools to set 120ms–200ms Ping, simulating poor network packet loss environments (2%–5% packet loss rate).

### 2. Test Scenarios
- **Scenario A (Single-Target Burst)**: A heavy weapon critical hit lands on a single dummy to verify hitstop, maximum shake amplitude, flash, and knockback trajectory.
- **Scenario B (High-Frequency Clustered)**: Shotgun/multi-hit attacks hit 8+ clustered enemies simultaneously to verify throttling degradation, particle budget caps, and Highlight discarding protections.

### 3. Execution Steps
1. The attacker fires a shotgun continuously at a group of dummies for 10 seconds.
2. Observe the console Profiler (MicroProfiler: Ctrl+F6 / enabled via mobile developer menu).
3. Check whether hit enemies consistently trigger hitstop and particle bursts, and record FPS fluctuation ranges.
4. Experience visual rhythm, camera shake, and audio-visual synchronization during hits on actual devices via touch controls.

### 4. Acceptance Criteria
- **Performance Baseline**: On low-end mobile devices during multi-target simultaneous hit scenarios, FPS must not drop below 45 FPS; `GPU` frame time in MicroProfiler shows no obvious step-up max-outs (no sharp Fillrate spikes).
- **Visual Logic**: Active `Highlight` counts on screen never exceed 20 regardless of combat intensity; no severe overexposure or pure white boxes caused by overlapping particles.
- **Network Resilience**: Under 150ms poor network conditions, knockback transitions smoothly without character rubberbanding; popups and health bar deductions remain consistent with no ghost damage popups.
- **Impact Feel**: Under physical touch controls, light hits feel crisp and snappy; heavy hit pauses (< 0.1s) smoothly transition into subtle camera punches and physical launch dynamics, with audio and visuals fully synchronized within human perception.

### 5. Troubleshooting Guide
- **Symptom: Mobile FPS drops to 15–20 immediately upon taking damage**
  - *Troubleshooting*: Check hit particle texture resolution and `Size`. If particles render across the full screen, they rapidly drain mobile Fillrate. Reduce single emission count to 3–5 particles and decrease particle radius.
- **Symptom: Enemies flicker, disappear, or turn pitch black during high-frequency attacks**
  - *Troubleshooting*: Check `Highlight` instance lifecycles. Ensure they are safely destroyed or unbound from Models inside `task.delay` callbacks; prohibit infinite instantiation exceeding the hard limit of 31.
- **Symptom: Screen shake causes irreversible camera orientation drift (view points permanently toward ground or sky)**
  - *Troubleshooting*: Camera shake noise decay logic fails to return to zero. The spring model must include damping recovery calculations to ensure the offset increment unconditionally reverts to `CFrame.identity` after shaking ends.
- **Symptom: Knockback shows noticeable "teleport-and-snap-back" rubberbanding from the victim's perspective**
  - *Troubleshooting*: Check physics ownership. If the victim is a player, prohibit direct server modifications to `CFrame` or `Position`. Instead, have the server send an `ApplyImpulse` event to the victim client, allowing the physics owner to resolve the impulse locally.
