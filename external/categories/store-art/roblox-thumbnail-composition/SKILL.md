---
name: roblox-thumbnail-composition
description: Guides the design, layout, and technical implementation of high-CTR Roblox game icons and thumbnails by optimizing for small-scale readability, silhouette clarity, and native avatar styling. Use this skill when generating design specs, writing Studio camera scripts, rendering viewport shots, or setting up UI layouts for game storefront marketing assets.
---

## When to Use

- When planning, generating, or scripting storefront thumbnails and game icons to maximize Click-Through Rate (CTR) on the Roblox home feed and search results.
- When positioning the game camera or setting up a `ViewportFrame` to display blocky avatars and core gameplay loops at extreme miniature scales.
- When establishing color palettes, silhouette clarity, and contrast metrics against the Roblox client UI themes (dark/light mode home feeds).
- When writing automated Studio scripts to capture, process, and export game marketing assets using real Roblox core APIs.

## Core Principles

### Small-Scale Legibility (160px Rule)
Roblox thumbnails and icons render at roughly 160×160 pixels on standard desktop discovery rows and shrink down to less than 80px on mobile devices. A thumbnail that looks stunning at 1920×1080 will fail if its details do not resolve at 160px width.
- **Decision Rule:** Squint at the artwork or downscale it to 160px wide. If the primary gameplay hook, character action, or core objective is unrecognizable within 1 second, the composition must be simplified.
- **Detail Budget:** Limit focal points to a maximum of one primary subject (e.g., one expressive avatar or one massive boss) and one secondary contextual prop. Remove background clutter, detailed textures, and small text.

### The Rule of Thirds and Focal Point Placement
The human eye naturally gravitates toward the intersections of the rule of thirds grid, specifically the upper-left and center-right quadrants.
- **Placement:** Position the primary character's face, weapon, or core interactive item directly on a power point (intersection of the 3x3 grid lines). Never center the focal point dead-center unless it is a symmetrical icon where framing is intentional.
- **Depth Hierarchy:** Foreground elements should use sharp, high-contrast silhouettes. Mid-ground elements contain the action. Background elements must use desaturated colors and lower contrast to prevent visual noise.

### Native Aesthetic and Blocky Avatars
Roblox users possess an intuitive filter for authentic content versus low-effort asset flips. Artwork featuring standard Roblox block characters (R6/R15 blocky rigs) or recognizable stylistic interpretations of classic avatars consistently outperform hyper-realistic human models or mismatched UGC meshes.
- **Anatomy:** Exaggerate proportions slightly for readability at small sizes—oversize heads, distinct hands/tools, and bold bounding boxes make characters distinct against complex backgrounds.
- **Styling:** Match the avatar gear and clothing to the actual gameplay available inside the experience. Misleading thumbnails yield high bounce rates and lower long-term algorithm placement.

### Wordless Icons and Localization
Text on thumbnails is a primary vector for failure. Multilingual audiences cannot read localized text at 160px, and Roblox's auto-scaling crops text unpredictably across different aspect ratios (square icons vs. 16:9 thumbnails).
- **Zero-Text Rule:** Rely entirely on universal visual storytelling: expression, gesture, iconic props (swords, shields, cash stacks, pet eggs), and emotional contrast.
- **Exceptions:** If text must be used (e.g., "UPDATE!", "NEW WORLD"), it must be restricted to a maximum of 3 bold, ultra-thick, high-contrast words set in a heavy sans-serif typeface, occupying less than 15% of the total frame area.

### Color Contrast Against the Home Feed
The Roblox client home feed features dark gray/black backgrounds (`#111113` to `#1F2023`) interspersed with vibrant UI highlights (Roblox red, bright white, and gold accents). Thumbnails that use muddy, desaturated, or dark monochrome palettes blend into the background and are ignored.
- **Contrast Rule:** Utilize complementary color pairings (e.g., vibrant orange/yellow characters against deep electric blue or violet backgrounds). 
- **Luminance Check:** Ensure the subject has at least a 60% luminance delta compared to the immediate background environment. Use rim lighting or soft ambient outlines to separate characters from cluttered environments.

## Workflow

### Phase 1: Conceptualization and Aspect Ratio Planning
1. **Determine Asset Type:** Identify whether the asset is a square game icon (1:1 ratio, minimum export 512×512) or a landscape game thumbnail (16:9 ratio, minimum export 1920×1080).
2. **Define the Hook:** Select the single most exciting moment of gameplay (e.g., hatching a rare pet, unlocking a massive sword, escaping a monster, or driving a customized vehicle).
3. **Draft Composition Grid:** Sketch a 3x3 rule-of-thirds grid. Place the hero asset on the primary intersection point and lead lines (roads, weapon angles, gaze direction) toward the center.

### Phase 2: Scene Construction in Roblox Studio
1. **Setup Studio Stage:** Create a dedicated client-side or server-side scene container (`Workspace.MarketingStage`) isolated from the main game loop to pose models without interference.
2. **Configure Lighting:** Set up a dedicated `Lighting` or `Atmosphere` profile for the stage using a 3-point lighting setup:
   - **Key Light:** Bright directional light from a 45-degree angle, high brightness, slight warm tint.
   - **Fill Light:** Softer blue-tinted directional or point light to illuminate shadow details.
   - **Rim/Back Light:** High-intensity white or cyan light directly behind the subject to carve a clean silhouette against the background.
3. **Pose Avatars:** Apply R15 or R6 rigs with expressive face decals (`Decal` or `MeshPart` face controls) and dynamic poses that telegraph action (leaning forward, swinging, jumping, or holding an item aloft).

### Phase 3: Camera Framing and Field of View (FOV)
1. **Set Camera Properties:** Position a `Camera` object precisely. Use a narrow Field of View (`FieldOfView` between 30 and 45 degrees) to compress perspective and eliminate wide-angle distortion on characters.
2. **Lock Framing:** Lock the camera's `CFrame` and verify subject scaling. The hero avatar/object must fill roughly 60% to 75% of the frame bounds, leaving breathing room around the edges to prevent critical details from being clipped by platform UI overlays (like player count badges or developer icons).

### Phase 4: Automated Capture and Export Scripting
1. **Write Capture Script:** Use Roblox's `CaptureService` API (or `ViewportFrame` client rendering) to programmatically render the composed scene at target resolution.
2. **Apply Post-Processing (Optional):** Attach client-side UI overlays or post-processing effects (`DepthOfFieldEffect`, `ColorCorrectionEffect`) to enhance contrast and blur backgrounds.
3. **Export and Review:** Save the rendered image locally or trigger upload workflows via external tooling.

### Phase 5: Small-Scale Validation and Iteration
1. **The 160px Test:** Resize the exported asset down to 160×160 pixels (for icons) or 284×160 pixels (for landscape thumbnails).
2. **Peer Review Checklist:**
   - Is the character silhouette instantly distinct?
   - Does it pop against a dark gray background (`#111113`)?
   - Is the focal point clear within 500 milliseconds?
3. **Refine:** Adjust lighting intensity, scale up props, or alter avatar poses based on validation results, then re-capture.

## Luau Patterns

### Pattern 1: Programmatic Camera Framing and FOV Adjustment
This pattern sets up a precise cinematic camera angle in Studio to frame a staged character model for a thumbnail capture, locking the FOV to prevent distortion.

```lua
-- Services
local Workspace = game:GetService("Workspace")

-- Configuration
local STAGE_MODEL_NAME = "ThumbnailStage"
local TARGET_FOV = 35
local CAMERA_OFFSET = Vector3.new(0, 3, -12)
local LOOK_OFFSET = Vector3.new(0, 2, 0)

local function frameThumbnailSubject()
	local stage = Workspace:FindFirstChild(STAGE_MODEL_NAME)
	if not stage then
		warn("Thumbnail stage model not found: " .. STAGE_MODEL_NAME)
		return
	end

	local heroPart = stage:FindFirstChild("HeroCharacter")
	if not heroPart or not heroPart:IsA("Model") then
		warn("HeroCharacter model missing inside stage.")
		return
	end

	local primaryPart = heroPart.PrimaryPart or heroPart:FindFirstChild("HumanoidRootPart")
	if not primaryPart then
		warn("HeroCharacter has no PrimaryPart or HumanoidRootPart.")
		return
	end

	-- Setup Camera
	local camera = Workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = TARGET_FOV

	-- Calculate CFrame based on target position
	local targetPosition = primaryPart.Position + LOOK_OFFSET
	local cameraPosition = targetPosition + CAMERA_OFFSET

	camera.CFrame = CFrame.lookAt(cameraPosition, targetPosition)
	print("Thumbnail camera framed successfully on:", heroPart.Name)
end

task.spawn(frameThumbnailSubject)
```

### Pattern 2: Dynamic 3-Point Lighting Setup for Studio Staging
This pattern programmatically spawns and configures a professional 3-point lighting rig around a staging area to maximize contrast, edge separation, and silhouette readability.

```lua
-- Services
local Workspace = game:GetService("Workspace")

local function setupThumbnailLighting(stageModel: Model)
	local lightingFolder = stageModel:FindFirstChild("LightingRig")
	if not lightingFolder then
		lightingFolder = Instance.new("Folder")
		lightingFolder.Name = "LightingRig"
		lightingFolder.Parent = stageModel
	else
		lightingFolder:ClearAllChildren()
	end

	local stageCenter = stageModel:GetPivot().Position

	-- 1. Key Light (Main illumination, warm tint, angled)
	local keyLight = Instance.new("DirectionalLight")
	keyLight.Name = "KeyLight"
	keyLight.Color = Color3.fromRGB(255, 240, 220)
	keyLight.Brightness = 2.5
	keyLight.Shadows = true
	keyLight.Parent = lightingFolder
	
	local keyAttachment = Instance.new("Attachment")
	keyAttachment.CFrame = CFrame.new(stageCenter + Vector3.new(10, 15, 10))
	keyAttachment.Parent = lightingFolder
	-- Orient key light toward center
	-- (DirectionalLight rotation is controlled via Orientation or CFrame of parent Attachment/Part if applicable, 
	-- or we use standard Part-based attachments for orientation)
	
	-- Simplified approach using Point/Spot lights for localized stage control:
	local keyPoint = Instance.new("PointLight")
	keyPoint.Name = "KeyPoint"
	keyPoint.Color = Color3.fromRGB(255, 245, 230)
	keyPoint.Brightness = 5
	keyPoint.Range = 30
	keyPoint.Parent = lightingFolder

	local keyPart = Instance.new("Part")
	keyPart.Size = Vector3.new(1,1,1)
	keyPart.Position = stageCenter + Vector3.new(8, 10, -8)
	keyPart.Anchored = true
	keyPart.Transparency = 1
	keyPart.CanCollide = false
	keyPoint.Parent = keyPart
	keyPart.Parent = lightingFolder

	-- 2. Rim / Back Light (High contrast silhouette separation)
	local rimPoint = Instance.new("PointLight")
	rimPoint.Name = "RimPoint"
	rimPoint.Color = Color3.fromRGB(200, 230, 255)
	rimPoint.Brightness = 8
	rimPoint.Range = 25

	local rimPart = Instance.new("Part")
	rimPart.Size = Vector3.new(1,1,1)
	rimPart.Position = stageCenter + Vector3.new(0, 8, 12)
	rimPart.Anchored = true
	rimPart.Transparency = 1
	rimPart.CanCollide = false
	rimPoint.Parent = rimPart
	rimPart.Parent = lightingFolder

	print("Thumbnail 3-point lighting rig initialized.")
end

local stage = Workspace:FindFirstChild("ThumbnailStage")
if stage then
	setupThumbnailLighting(stage)
end
```

## Platform Pitfalls

- **Designing at Full 4K Resolution:** Creating assets at native 4K without checking the 160px render scale leads to tiny details, unreadable weapons, and lost text that looks pristine in Photoshop or Blender but is completely invisible on mobile feeds.
- **Relying on Text-Heavy Explanations:** Putting patch notes, update version numbers, or long titles onto thumbnails guarantees failure. Roblox users scroll instantly; wordless, action-driven compositions capture attention.
- **Low Contrast Against Dark Mode UI:** Using dark browns, deep grays, or muddy greens for characters against dark backgrounds causes the asset to vanish into the Roblox app's native container styling. Always use punchy color contrasts.
- **Violating Safe Zones with UI Badges:** Placing critical visual elements (e.g., character faces, key icons, loot drops) in the extreme bottom-right or top-left corners where Roblox overlays player counts, favorite icons, or sponsored tags.
- **Using Photorealistic Un-Robloxian Assets:** Inserting high-poly human models or asset packs that clash with the standard blocky Roblox avatar ecosystem, breaking player trust and reducing click-through conversion.

## Verification

To prove the thumbnail composition works correctly before publishing, execute the following verification routine in Roblox Studio and on target devices:

1. **Studio Viewport Inspection:**
   - Position the viewport window to exact dimensions (Square: 512×512 pixels; Landscape: 1280×720 pixels or 1920×1080 pixels).
   - Ensure the focal subject sits precisely on a rule-of-thirds intersection point.
   - Verify that the background is uncluttered and the rim lighting clearly separates the character silhouette from the backdrop.

2. **The Thumbnail Simulator Test (160px Downscale):**
   - Take a screenshot of the rendered composition in Studio.
   - Scale the image down until it measures 160 pixels wide on your monitor (or use an image viewer to inspect at 10% zoom).
   - Confirm that the primary action and character expression are recognizable within 1 second. If you have to think about what is happening, the composition fails.

3. **Dark-Mode Feed Integration Check:**
   - Place the 160px thumbnail mockup against a solid dark gray background (`#111113`).
   - Check if the edges blend into the background. If they do, increase rim light intensity or add a subtle chromatic/glow outline layer.

4. **Safe Zone Verification:**
   - Overlay a semi-transparent template of the Roblox client UI (simulating the bottom badge overlays and top navigation bars).
   - Verify that no crucial focal points are obscured by platform UI elements.

## Tuning Checklist

- [ ] **Scale & Resolution:** Asset is verified at 160px width; key details remain sharp and unblurred.
- [ ] **Rule of Thirds:** Primary focal point (face/weapon/item) sits on a power point intersection, not dead center.
- [ ] **Silhouette Clarity:** Character limbs and props do not overlap in a muddy tangent; negative space clearly defines the pose.
- [ ] **Native Aesthetic:** Features recognizable blocky avatars or authentic Roblox styling matching actual gameplay.
- [ ] **Zero Text / Strict Limit:** Zero text used, or text is strictly 1-3 ultra-bold, high-contrast words occupying <15% of the frame.
- [ ] **Contrast & Luminance:** Subject pops against dark gray home feed backgrounds (`#111113`) with a minimum 60% luminance delta.
- [ ] **Lighting Rig:** 3-point lighting is active with a bright rim light separating the subject from the background.
- [ ] **FOV & Framing:** Camera FOV is set between 30 and 45 degrees to eliminate wide-angle distortion.
- [ ] **Safe Zones:** Critical action elements avoid corners blocked by Roblox UI badges and player count overlays.
