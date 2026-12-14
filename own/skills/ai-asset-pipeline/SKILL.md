---
name: ai-asset-pipeline
description: Ingest, optimize, audit, and deploy AI-generated 3D meshes, 2D textures/UI, and audio into Roblox experiences while adhering strictly to engine performance budgets, moderation constraints, and legal provenance standards.
---

## When to Use

Use this pipeline whenever incorporating generative AI outputs—including text-to-3D, image-to-3D, diffusion-based textures, 2D concept renders, UI icons, AI-synthesized sound effects (SFX), and generative music tracks—into a production Roblox experience. 

Apply this workflow during:
- **Environment and Prop Production**: Ingesting raw meshes from tools like Meshy, Tripo3D, CSM, or Rodin into low-poly, performant Roblox `MeshPart` models.
- **PBR Material Generation**: Authoring PBR material sets (`ColorMap`, `MetalnessMap`, `RoughnessMap`, `NormalMap`) with diffusion models for use in `SurfaceAppearance` objects.
- **2D Asset & UI Production**: Converting generative image outputs into game-ready sprite sheets, decals, textures, and UI elements without alpha fringing or moderation rejections.
- **Sound Effect & Score Design**: Cleaning, mastering, and packaging AI audio generated via tools like ElevenLabs, Suno, or Stable Audio into format-compliant `.mp3`/`.ogg` assets.
- **Commercial Audit & Provenance Verification**: Establishing an auditable legal chain of custody for all AI-generated project assets to ensure Developer Exchange (DevEx) compliance and protect against DMCA or platform copyright strikes.

Do **not** use this pipeline for raw, direct exports from AI generation tools into Roblox Studio. AI generators emit non-manifold, unoptimized, uncompressed, and improperly scaled assets that cause client crashes, severe memory bloat, physics overhead, and moderation bans.

---

## Core Principles

1. **The Engine Always Wins (Strict Budgets)**: Roblox runs on low-end mobile devices (2 GB RAM) up to high-end PCs. Raw AI assets prioritize visual density over efficiency. Every AI asset must be aggressively decimated, cleaned, retopologized, and channel-packed to fit engine limits before it touches Studio.
2. **Defensible Provenance (Zero Legal Ambiguity)**: Every AI-generated asset must carry a permanent, machine-readable provenance record detailing tool name, model checkpoint, commercial license tier, seed, prompt, and human auditor. DevEx payouts require clean intellectual property standing.
3. **Pre-Moderation Screening**: Roblox uses automated multi-modal moderation classifiers that flag high-frequency noise, hallucinatory text fragments, ambiguous silhouette shapes, and phase-distorted audio. All AI assets must be sanitized and inspected by a human before uploading to prevent account warnings or termination.
4. **Decoupled Physics and Visuals**: AI-generated meshes never possess game-ready collision topology. Visual meshes must be non-collidable (`CanCollide = false`, `CanTouch = false`, `CanQuery = false`), with collisions handled entirely by native Roblox primitive parts or low-complexity decomposition hulls.
5. **Texture Resolution Discipline**: Roblox downscales any texture exceeding 1024×1024 pixels down to 1024×1024 internally using bilinear filtering. Uploading 2K or 4K AI textures wastes developer upload bandwidth, incurs internal compression artifacts, and wastes client VRAM during streaming transitions.

---

## Engine Constraints and Hard Budgets

| Asset Type | Property / Metric | Roblox Hard Limit | Production Target (Per Asset) | Production Target (Streaming Budget) |
| :--- | :--- | :--- | :--- | :--- |
| **MeshPart** | Triangle Count | 20,000 tris per mesh | Prop: 300–1,500 tris<br>Hero: 2,500–5,000 tris | Total workspace: < 500,000 rendered tris visible on mobile |
| **MeshPart** | Collision Complexity | 20,000 convex hulls | Max 1–4 hulls (or Box/Hull) | Use invisible primitive parts for 95% of collisions |
| **MeshPart** | Scale / Dimensions | 0.001 to 2048 studs | 1 meter ≈ 3.571 studs | Must match standard avatar proportions (R15 height ≈ 5.1 studs) |
| **Textures** | Max Dimensions | 1024×1024 pixels | 256×256 to 1024×1024 | Max 80–120 MB total texture memory in active stream |
| **Textures** | Format (Upload) | PNG, TGA, BMP, JPEG | 8-bit PNG (No color profile chunk) | Use 1024×1024 for Hero/PBR, 512×512 for standard props |
| **PBR** | SurfaceAppearance | 4 maps (Color, Metal, Rough, Norm) | Packed Normal (OpenGL Y+), Rough/Metal grayscale | Only use on primary assets; use basic `Part` color for background |
| **Audio** | Duration | 7 minutes max | SFX: 0.2–3.5s<br>Music: 60–120s loops | Total audio memory buffer < 15 MB active |
| **Audio** | File Size | 20 MB max | SFX: < 250 KB<br>Music: < 3 MB | 44.1 kHz, 16-bit, stereo or mono `.ogg` / `.mp3` |
| **Audio** | Loudness / Dynamic Range | 0 dBFS ceiling | SFX: -14 to -16 LUFS<br>Music: -18 to -20 LUFS | Master SoundGroup dynamic range limiter configured at -1 dBFS |

---

## Workflow

```
[ AI Tool: 3D/2D/Audio ] 
          │
          ▼
   (Step 1: Provenance & License Audit)
          │
          ├─── 3D Mesh ────────────► (Step 2: Geometry & UV Cleanup in DCC)
          │                                      │
          ├─── 2D / Texture ───────► (Step 3: Texture Normalization & Packing)
          │                                      │
          └─── Audio / SFX ────────► (Step 4: Spectral Cleaning & Mastering)
                                                 │
                                                 ▼
                                     (Step 5: Roblox Studio Ingestion)
                                                 │
                                                 ▼
                                     (Step 6: Runtime & Memory Validation)
```

### Step 1: Legal Licensing Audit and Provenance Recording

Before generating or downloading assets, verify that the generating platform's Terms of Service grant commercial ownership rights for your tier.

1. **Platform Check**:
   - Free-tier outputs from tools like Midjourney, Suno, or Meshy frequently default to Non-Commercial (CC-BY-NC) or grant the platform joint ownership.
   - You must operate on a paid Commercial Tier that explicitly assigns assignment of output ownership or an irrevocable commercial license to the paying account.
2. **Provenance Schema Creation**:
   - For every AI asset or batch of assets, generate a JSON provenance descriptor.
   - Save this record in your project repository under `/provenance/<asset_id>.json`.
   - Record the following schema:

```json
{
  "asset_name": "prop_sci_fi_crate_01",
  "pipeline_version": "1.0.0",
  "timestamp_utc": "2025-02-15T14:32:00Z",
  "tool_metadata": {
    "platform": "Tripo3D",
    "model_checkpoint": "v2.5-mesh",
    "subscription_tier": "Studio Commercial",
    "seed": 894371204,
    "input_prompt": "sci-fi military supply crate, hard surface, beveled edges, sci-fi metallic paneling, weathered paint, game-ready",
    "negative_prompt": "organic, blurry, soft, rounded edges, high-poly micro-details",
    "source_url": "https://tripo3d.ai/generation/example-id"
  },
  "audit": {
    "audited_by": "DeveloperHandle",
    "human_review_date": "2025-02-15",
    "moderation_risk_assessment": "PASS",
    "contains_identifiable_ip": false,
    "contains_celebrity_likeness": false,
    "contains_hallucinated_text": false
  },
  "processing_applied": [
    "Retopologized from 184,000 to 1,240 triangles via Blender QuadriFlow/Decimate",
    "Baked normal and ambient occlusion maps",
    "Inverted normal map green channel for Roblox OpenGL compliance",
    "Rescaled to 4.2 x 3.0 x 3.0 studs (approx 1.18 x 0.84 x 0.84 meters)"
  ]
}
```

---

### Step 2: 3D Geometry and UV Optimization (Blender Workflow)

Raw generative 3D outputs possess non-manifold geometry, floating internal islands, inverted winding orders, self-intersections, and vertex counts ranging from 100,000 to 1,000,000 triangles. You must rebuild this topology.

1. **Import and Inspection**:
   - Import the AI-generated `.obj` or `.glb` into Blender.
   - Check raw dimensions. Convert units to metric (1 Unit = 1 Meter).
2. **Mesh Sanitization**:
   - Enter `Edit Mode` (`Tab`).
   - Remove internal loose parts: `Select` -> `All By Trait` -> `Loose Geometry` -> `Delete`.
   - Remove non-manifold edges: `Select` -> `All By Trait` -> `Non Manifold` -> Resolve boundary seams or delete non-manifold vertices.
   - Merge overlapping vertices: `Mesh` -> `Clean Up` -> `Merge By Distance` (threshold: `0.0001m`).
   - Recalculate normals: `Mesh` -> `Normals` -> `Recalculate Outside` (`Shift + N`).
3. **Decimation & Retopology**:
   - *Target Budget*: Low-tier prop = 300–800 tris; Standard prop = 1,200–2,500 tris; Centerpiece = 4,000–8,000 tris. Never exceed 20,000 tris per MeshPart.
   - For organic shapes: Apply the `Remesh` modifier (Voxel size tuned to preserve silhouette) or `QuadriFlow Remesh`, followed by a `Decimate` modifier set to `Collapse`.
   - For hard-surface models: Avoid naive decimation, which destroys sharp bevels. Instead:
     - Mark sharp edges manually or use `Edge Split`.
     - Use `Limited Dissolve` with an angle limit between `2.0°` and `5.0°` to eliminate coplanar polygon bloat.
     - Triangulate ngons: Add a `Triangulate` modifier (`Quad Method: Shortest Diagonal`).
4. **UV Unwrapping**:
   - Generative UV maps contain thousands of tiny disconnected triangle islands that cause severe mipmap bleeding.
   - Discard the generative UVs: In the `Data` panel, delete existing UV Maps.
   - Mark logical seams along hidden crevices or sharp surface transitions (`Ctrl + E` -> `Mark Seam`).
   - Unwrap: `UV` -> `Unwrap` (Angle Based, Margin: `0.015` to prevent sub-pixel bleeding across mipmaps).
5. **High-to-Low Normal Baking**:
   - Retain the raw, un-decimated AI mesh as `HighPoly`.
   - Select `HighPoly`, then `Shift + Select` the retopologized `LowPoly`.
   - In the `Render` tab (Cycles engine), set bake type to `Normal`.
   - Check `Selected to Active`, set `Extrusion` to `0.02m`.
   - Bake directly into an empty 1024×1024 image texture.
6. **Scale and Coordinate Alignment for Roblox**:
   - 1 Roblox Stud = 0.28 meters (1 meter = 3.571 studs). A standard Roblox character is 5.1 studs (1.43 meters) tall.
   - Align the mesh pivot/origin: Move the base of the mesh to `(0, 0, 0)` so it drops cleanly onto surfaces in Studio.
   - Apply all transforms: `Ctrl + A` -> `All Transforms`.
   - Export to `.fbx`:
     - Axis orientation: `Forward: -Z`, `Up: Y`.
     - Check `Apply Unit`, `Apply Transform`.
     - In Geometry settings, ensure `Smoothing: Face` or `Normals: Keep`.

---

### Step 3: Texture Processing and Channel Packing

Roblox's `SurfaceAppearance` object accepts four specific texture slots:
1. `ColorMap` (Albedo / Diffuse, with optional Alpha for transparency).
2. `MetalnessMap` (Grayscale: 0 = non-metal / dielectric, 255 = fully metallic).
3. `RoughnessMap` (Grayscale: 0 = perfectly smooth / glossy, 255 = completely rough).
4. `NormalMap` (RGB tangent space: Roblox utilizes **OpenGL** coordinate conventions: X+ = Right, Y+ = Up, Z+ = Out).

```
AI Model Output (DirectX / Rough / Glossy / Metal)
   │
   ├── ColorMap ──────────► Downscale to 1024x1024 ──► Linear sRGB ─────────► ColorMap
   ├── NormalMap ─────────► Invert Green Channel (Y-) ──► Normal (OpenGL) ──► NormalMap
   ├── RoughnessMap ──────► Convert to Grayscale ────► Invert if Gloss ────► RoughnessMap
   └── MetalnessMap ──────► Convert to Grayscale ────► Contrast Clip ──────► MetalnessMap
```

1. **Resolution Normalization**:
   - AI generators commonly export 2048×2048 or 4096×4096 images.
   - Open image processing software (Photoshop, GIMP, Substance, or an automated Python/Pillow script).
   - Rescale all maps to a maximum of **1024×1024** pixels.
   - For small props, rescale to **512×512** or **256×256** to preserve memory.
2. **Normal Map Formatting (Crucial Engine Quirks)**:
   - Many AI pipelines (such as Stable Diffusion Depth-to-Normal scripts or older tools) export normal maps in **DirectX** format where the green channel is inverted (Y-).
   - Inspect the Normal map: If recessed areas or cavities appear illuminated from the top, the green channel is inverted.
   - **Fix**: Open the normal map, isolate the **Green channel**, and run an `Invert` operation (`Ctrl + I`). This produces the **OpenGL** format required by Roblox Studio.
3. **Metalness and Roughness Validation**:
   - AI diffusion materials often bake ambient lighting and specular highlights directly into the `ColorMap`.
   - Ensure the `ColorMap` is pure base color (Albedo), devoid of directional lighting or painted highlights.
   - Clamp the `MetalnessMap`: Non-metals should be pure black (`0`), metals pure white (`255`). Semitransparent/gray values in metalness maps should only exist along thin transition edges (dust, rust, dirt).
4. **2D UI Alpha Dilation (Fixing the Black Border Artifact)**:
   - When generating UI elements or decals with transparency, generative models leave semi-transparent pixels on the boundary that blend into a black background.
   - In Roblox, bilinear mipmapping causes these pixels to render as a distinct dark or black fringe around the sprite.
   - **Fix**: Run an **Alpha Dilation** (Transparent Padding) pass:
     - Expand the RGB color channels outward into the fully transparent pixels by 2 to 4 pixels using a tool like *XnView*, *FreeImage*, or a custom dilation shader.
     - Alternatively, ensure the sprite background color matches the perimeter edge color before applying the alpha mask.

---

### Step 4: Audio Optimization and Spectral Sanitization

Generative audio engines (diffusion-based sound generators, neural vocoders) introduce distinct artifacts:
- Sub-bass DC offset and sub-audible rumble (< 30 Hz).
- High-frequency phase instability and metallic swooshing (> 14 kHz).
- Random generative tail noise and DC bias.

1. **DCC / DAW Cleanup (Audacity, Reaper, or equivalent)**:
   - Import the AI audio file.
   - **High-Pass Filter**: Apply a steep 24 dB/octave high-pass filter at **35 Hz** to eradicate imperceptible sub-bass frequencies that consume headroom and distort mobile phone speakers.
   - **Low-Pass / Shelf Filter**: Apply a gentle low-pass or high-shelf cut around **15 kHz – 16 kHz** to eliminate neural artifact ringing.
   - **Spectral De-noising**: If generation contains hiss in quiet passages, apply an offline noise profile subtraction to regions of intended silence.
2. **Trimming and Envelope Framing**:
   - Zero-crossings: Trim the start of the audio file strictly at a **zero-crossing** (`Amplitude = 0`) to avoid an audible click when Roblox initiates playback.
   - Apply a micro-fade (2 ms to 5 ms) to the start and end of every non-looping sound effect.
   - For ambient loops:
     - Slice the file, take a 0.5-second section from the start, place it at the end, and create a crossfade to guarantee seamless looping without clicks.
     - Test looping playback inside your digital audio workstation (DAW) for at least 3 consecutive cycles.
3. **Mastering to Target Loudness (LUFS)**:
   - Normalize files to ensure consistency across the game environment:
     - **UI and Feedback SFX**: -14.0 LUFS integrated, peak limit at -1.0 dBFS.
     - **Spatial Prop SFX (Footsteps, hums, doors)**: -18.0 to -20.0 LUFS integrated, peak limit at -1.0 dBFS.
     - **Music and Background Atmospheres**: -20.0 to -22.0 LUFS integrated, peak limit at -2.0 dBFS.
4. **Export Specifications**:
   - Sample Rate: **44.1 kHz** (Roblox's internal mixing standard; 48 kHz will be resampled by the engine, consuming minor CPU overhead).
   - Bit Depth: **16-bit**.
   - Format: `.ogg` (Vorbis) for loops and complex ambiences (better loop preservation and compression efficiency); `.mp3` for short UI sounds.

---

### Step 5: Roblox Studio Ingestion

Upload assets through standard Studio workflows or the **Open Cloud Asset API**. Programmatic uploads are preferred for maintaining provenance metadata.

#### Programmatic Upload via Open Cloud API

For automated pipelines, use the Roblox Open Cloud Asset Creation API:
`POST https://apis.roblox.com/assets/v1/assets`

```bash
# Example cURL to upload an audited AI texture
curl -X POST "https://apis.roblox.com/assets/v1/assets" \
     -H "x-api-key: YOUR_OPEN_CLOUD_API_KEY" \
     -F "request={
           \"assetType\": \"Decal\",
           \"displayName\": \"Tex_Crate01_Color\",
           \"description\": \"ProvenanceID: 894371204. Audited and packed for Roblox production.\",
           \"creationContext\": {
             \"creator\": {
               \"userId\": \"YOUR_USER_ID\"
             }
           }
         }" \
     -F "fileContent=@./Tex_Crate01_ColorMap.png;type=image/png"
```

#### Studio Configuration

Once meshes and textures are imported into Roblox Studio:

```lua
-- Production setup script for an ingested AI MeshPart
local function configureAIMeshPart(meshPart: MeshPart, textureMapIds: { [string]: string })
	assert(meshPart and meshPart:IsA("MeshPart"), "Target must be a MeshPart")

	-- 1. Physics & Collision Setup
	-- AI-generated geometry must not use complex decomposition for standard gameplay
	meshPart.CollisionFidelity = Enum.CollisionFidelity.Box
	meshPart.CanCollide = false
	meshPart.CanTouch = true
	meshPart.CanQuery = true

	-- 2. Streaming and Rendering Configuration
	meshPart.RenderFidelity = Enum.RenderFidelity.Performance
	meshPart.CastShadow = true

	-- 3. SurfaceAppearance / PBR Application
	local existingSA = meshPart:FindFirstChildWhichIsA("SurfaceAppearance")
	if existingSA then
		existingSA:Destroy()
	end

	local surfaceApp = Instance.new("SurfaceAppearance")
	surfaceApp.Name = "AIMaterial"
	surfaceApp.AlphaMode = Enum.AlphaMode.Overlay
	
	if textureMapIds.ColorMap then
		surfaceApp.ColorMap = textureMapIds.ColorMap
	end
	if textureMapIds.NormalMap then
		surfaceApp.NormalMap = textureMapIds.NormalMap
	end
	if textureMapIds.RoughnessMap then
		surfaceApp.RoughnessMap = textureMapIds.RoughnessMap
	end
	if textureMapIds.MetalnessMap then
		surfaceApp.MetalnessMap = textureMapIds.MetalnessMap
	end

	surfaceApp.Parent = meshPart

	-- 4. Tagging and Metadata Tracking
	meshPart:SetAttribute("IsAIGenerated", true)
	meshPart:SetAttribute("ProvenanceID", "894371204")
	meshPart:SetAttribute("AuditDate", "2025-02-15")

	return meshPart
end
```

#### Sound Instance Setup

For imported AI audio, configure instances using `SoundGroups` to maintain control over engine dynamic range:

```lua
local function configureAISound(soundAssetId: string, parentInstance: Instance, soundCategory: SoundGroup): Sound
	local sound = Instance.new("Sound")
	sound.SoundId = soundAssetId
	sound.SoundGroup = soundCategory
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 5
	sound.RollOffMaxDistance = 60
	sound.Volume = 0.75
	
	-- Tagging
	sound:SetAttribute("IsAIGenerated", true)
	sound:SetAttribute("MasteringLUFS", -18.0)
	
	sound.Parent = parentInstance
	return sound
end
```

---

### Step 6: Runtime Memory Validation

Validate memory and performance within Roblox Studio using built-in profiling utilities:

1. **MicroProfiler (`Ctrl + F6`)**:
   - Open the Microprofiler and execute a 10-frame capture (`Ctrl + P`).
   - Inspect `performRender` and `prepareRender` bars.
   - Verify that your imported `MeshPart` models do not trigger spikes under `updateScene` or `GeometryRebuild`.
2. **Developer Console (`F9` or type `/console` in chat)**:
   - Navigate to the **Memory** tab.
   - Inspect the following categories:
     - `MeshParts`: Should scale linearly with unique geometries. Verify that duplicated AI props reference the same `MeshId` (instanced rendering).
     - `Textures`: Ensure textures do not exceed the target allocation (typically 80–120 MB total on mobile).
     - `Sounds`: Ensure inactive audio unloads properly.
3. **Collision Geometry Inspection**:
   - In Studio Settings -> **Physics**, toggle on **Show Decomposition Geometry**.
   - Verify that your AI mesh does not render an intricate, colorful cluster of hundreds of small convex hulls. It should render either as a clean single box/