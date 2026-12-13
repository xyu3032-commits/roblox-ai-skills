---
name: roblox-particle-budget
description: Used when needing to control on-screen particle and VFX costs and ensure mobile frame rates in Roblox projects, designed for creating and implementing particle budgets and tiered optimization strategies
---

# Particle Budget and Mobile Optimization SKILL

## Trigger Conditions

1. When any of the following symptoms appear in the project:
   - Frame rate on real mobile devices (phones/tablets) is noticeably lower than on desktop devices.
   - Severe stuttering or frame drops occur during combat, skill casts, or explosion scenes.
   - When many players are on screen (e.g., 8+ players), particle visual noise ("snowfall screen") and screen ghosting appear.
   - Rendering time in GPU/CPU Profiler rises rapidly with the number of visual effects.

2. When visual effect strategies need to be established or adjusted during the following stages:
   - Project kickoff, requiring a unified "Particle Budget Sheet" and "Device Tiering Plan".
   - Adding high-complexity effects (large-area explosions, AOE effects, persistent weather effects, etc.).
   - Preparing to launch on mobile (iOS/Android), requiring frame rate optimization for real devices.

3. When the following issues have already been identified:
   - Effect scripts frequently create/destroy `ParticleEmitter` / `Beam` / `Trail`.
   - Massive transparent overlap (smoke, light beams, energy rings, etc.) covering the entire screen.
   - Player feedback across different devices shows "some experience no lag, while for others it is unplayable due to lag."

---

## Action Steps

### 1. Establish a Particle and VFX Budget Sheet

1.1 Collect Current VFX Data  
- Input: All existing particle-based assets (`ParticleEmitter` / `Beam` / `Trail` / other visual effects).  
- Action:  
  1. Categorize by function (e.g., skills, hit effects, environment, UI effects).  
  2. List the object types used for each category: whether they contain `ParticleEmitter`, `Beam`, `Trail`, etc.  
  3. Manually record key parameters:  
     - For `ParticleEmitter`: `Rate`, `Lifetime`, `Speed`, `Rotation`, `Transparency`, `Texture` size.  
     - For `Beam`: `Segments`, `Width0/Width1`, whether the material is transparent.  
     - For `Trail`: `Lifetime`, `MinLength`, `MaxLength`, whether the material is transparent.  
- Output Checkpoint:  
  - At least one table (using table tools/documents) organized, where each row is an effect prototype and each column contains key parameters and usage scenarios.

1.2 Particle Budget Baseline (Logical Principles, No Hardcoded Values)  
- Input: Target platforms and target frame rates (e.g., Mobile 30 FPS / 60 FPS).  
- Action:  
  1. Use "maximum on-screen particle count" and "emission rate per unit time" as core metrics.  
  2. Draft a "baseline assumption" based on actual project complexity, for example:  
     - Each player skill activates an average of 2 `ParticleEmitter` instances simultaneously.  
     - Multiplying `Rate` and `Lifetime` for each skill yields an estimate of roughly co-existing particles:  
       - Estimated particle count ≈ `Rate` × average `Lifetime`.  
     - On-screen player count × per-player estimated particle count = rough estimate of total on-screen particles.  
  3. How to determine threshold values requires checking official documentation and combining real-device Profiling:  
     - Check official documentation: Roblox Particle System Performance Recommendations and Limits  
- Output Checkpoint:  
  - An "Estimation Table": Every main gameplay scene (lobby, combat, Boss fight) has a "theoretical on-screen particle count" estimated value.

1.3 On-Screen VFX Cap and Throttling Rules  
- Input: The estimation table from Step 1.2.  
- Action:  
  1. Define an "on-screen particle budget cap" for each key scene, including:  
     - Maximum active skill effect instances per player.  
     - Maximum co-existing instances per skill effect type on screen (e.g., maximum 10 fireballs).  
  2. Formulate throttling strategies:  
     - When reaching the cap:  
       - Downgrade new effects (use simplified, low-particle count versions).  
       - Or directly suppress new effects (stop creating new particle instances).  
     - Prioritize keeping: Effects closest to the player and most critical to gameplay information.  
  3. Add a "counter" in the server or client manager:  
     - Increment count upon creating an effect instance, decrement upon destruction.  
- Output Checkpoint:  
  - Design document clearly states in text:  
    - "Maximum N skill particle instances per player on screen."  
    - "Maximum M simultaneous instances of a certain skill effect type across the entire scene."  
  - Technical implementation plan includes a "VFX Counting and Throttling Module."

---

### 2. Device Tiering and VFX Downgrade Strategies

2.1 Define Device Tiers  
- Input: Main target devices for the product (iOS/Android models + PC).  
- Action:  
  1. Design unified tiers: for example `Low` / `Medium` / `High` (names can be customized).  
  2. Basis for tiering includes:  
     - Device RAM  
     - GPU/CPU performance  
     - Screen resolution  
     - Average frame rate detected during historical runs (can be gathered in-game)  
  3. Check official documentation: Roblox Recommended Practices for Fetching Device Performance Information  
- Output Checkpoint:  
  - Document explicitly states "Device Tiering Rules", containing at least: a clear mapping from Conditions → Tier.

2.2 Allocate Particle Parameters by Tier  
- Input: Device tier definitions + particle budget rules from 1.3.  
- Action:  
  1. Define different particle parameters and cap strategies for each tier:  
     - `Low`:  
       - Lower `Rate`.  
       - Shorten `Lifetime`.  
       - Prioritize disabling distant or low-importance effects.  
     - `Medium`:  
       - Moderate `Rate` and `Lifetime`.  
       - Moderately limit "persistent environmental effects" (such as rain/snow).  
     - `High`:  
       - Use complete VFX schemes, while still maintaining caps and throttling.  
  2. Tiering strategy for `Beam` / `Trail`:  
     - For low-end devices, minimize multi-segment `Beam` objects, substituting with simple particles or textures when necessary.  
     - Shorten `Lifetime` and `MaxLength` of `Trail` objects on low-end devices to reduce tail coverage length on screen.  
  3. Put tiering logic into a unified "VFX Management Module" to avoid scattering across individual skill scripts.  
- Output Checkpoint:  
  - A tiering table exists: "Tier → Particle Rate/Lifetime Scale Ratio → Beam/Trail Simplification Rules".  
  - Code design allows dynamically adjusting parameters at runtime based on device tier.

---

### 3. Particle Parameter Optimization: Rate / Lifetime / Texture

3.1 Control the Product of Rate and Lifetime  
- Input: Particle configurations collected in 1.1.  
- Action:  
  1. For each `ParticleEmitter`, calculate:  
     - Co-existing particle upper limit ≈ `Rate` × average `Lifetime`.  
  2. For "persistent effects" (such as ambient fire, dust under character feet):  
     - Use lower `Rate`, and appropriately increase single particle visibility (color contrast, size).  
  3. For "burst effects" (such as explosions):  
     - Extend `Lifetime` appropriately to create a trail effect, but pair with lower `Rate` and limited duration;  
     - Set the overall lifespan of the effect in script, disabling or destroying it once completed.  
- Output Checkpoint:  
  - The "estimated co-existing particle count" for most `ParticleEmitter` objects remains within controllable range (based on budget table).  
  - High `Rate` and long `Lifetime` are no longer stacked carelessly across multiple particle emitters in the same scene.

3.2 Reduce Texture Size and Count  
- Input: Texture assets used by visual effects.

## Roblox Platform Pitfalls

- Transparent blending (overdraw) is a fill rate killer on mobile: when large areas of semi-transparent particles overlap, frame rates collapse first, even with low particle counts; shrink particle size and transparent layers before cutting numbers.
- Rate × Lifetime is the true count of co-existing on-screen particles; looking only at Rate underestimates the budget; segment count and textures of Beam/Trail also consume fill rate.
- Effect pool reuse must reset all properties (color/size/transparency sequences); leftover properties will bleed into the next playback.
- Separate client-side representation from server-side logic: particles are purely visual; hits and damage rely on the server; downgrading effects on low-end devices must not impact gameplay logic.
- Offline rendering frame rates do not count; multiple players casting skills on screen simultaneously on real mobile devices represents the true budget cap scenario.

## Verification Methods

1. Enter a full server on low-end Android real devices, organize concentrated skill casts on screen, and record frame rates and device heating.
2. Switch device tiers step-by-step (High/Medium/Low) to confirm that downgrades only reduce visuals without compromising gameplay logic or readability.
3. Compare against the budget table to audit the peak of co-existing on-screen particles; return over-budget effects to shrink size/reduce Rate.
4. Pass criteria: Frame rate does not collapse during concentrated casts on low-end real devices, and key hit feedback remains readable; if not met, cut transparent layers and particle sizes first before re-testing.
