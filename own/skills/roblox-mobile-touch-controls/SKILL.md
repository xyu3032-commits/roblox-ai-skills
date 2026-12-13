---
name: roblox-mobile-touch-controls
description: Configures, designs, and optimizes mobile touch controls, custom joysticks, action buttons, and cross-platform input bindings using ContextActionService and ergonomic layout principles in Luau.
---

## When to Use

Apply this skill whenever building or refactoring user interfaces, movement systems, or combat interactions for Roblox games targeting mobile devices (iOS, Android, FireOS) or cross-platform play (Mobile, PC, Gamepad).

- **High Mobile Population Games**: Over 70% of total Roblox session time occurs on mobile devices. Any experience intended for public release must treat mobile as a first-class control target rather than an afterthought.
- **Custom Combat & Skill Systems**: Games requiring directional inputs, skill aiming, multi-button abilities (e.g., RPGs, Fighting games, Battle Royales) where default Roblox touch controls (`TouchGui`, default jump button) are insufficient or intrusive.
- **Custom Camera & Interaction Mechanics**: Experiences that override default camera behavior (e.g., shoulder-cam, first-person, top-down, vehicle driving) where standard UI elements accidentally block touch-drag camera rotation.
- **Cross-Platform Feature Parity**: Projects needing unified input logic where a single action (e.g., "Interact" or "Cast Primary Ability") maps cleanly across Touch, Keyboard/Mouse, and Gamepad inputs using `ContextActionService`.

---

## Core Principles

### 1. Thumb Ergonomics and Reach Zones
Human thumbs move in radial arcs anchored at the lower corners of handheld mobile devices. Design screen layouts around anatomical reachability:

- **Natural Zone (High Comfort)**: The primary interaction arc. Place frequent inputs here (Virtual Joystick, Primary Attack, Jump).
  - *Landscape Right*: Bottom-right corner from X: 80%–98%, Y: 60%–90%.
  - *Landscape Left*: Bottom-left corner from X: 2%–20%, Y: 60%–90%.
- **Extended Zone (Moderate Stretch)**: Place secondary action buttons here (Secondary Ability, Sprint, Reload).
  - *Landscape Right*: X: 65%–80%, Y: 45%–75%.
- **Dead Zone (Unreachable without Grip Shift)**: Top-center and top-left regions. Never place time-sensitive combat buttons here. Restrict these areas to passive HUD indicators, health bars, chat toggles, and pause menus.

```
+-------------------------------------------------------------------+
|  [Dead Zone: HUD / HP / Leaderboard]         [Dead Zone: Settings]|
|                                                                   |
|                                                                   |
|       [Extended Zone]                     [Extended Zone]         |
|      (Secondary Actions)                 (Secondary Actions)      |
|                                                                   |
| [Natural Zone]                                   [Natural Zone]   |
| (Virtual Joystick)                               (Primary Actions)|
+-------------------------------------------------------------------+
```

### 2. Touch Input Pass-Through & Camera Drag Sinks
A primary point of failure on mobile is UI buttons "eating" camera drag events.
- **The Active Property Trap**: If a `Frame`, `TextLabel`, `ImageLabel`, or `GuiObject` has `Active = true`, the Roblox engine treats it as a touch sink. Touch swipes over these frames will NOT propagate to the camera script, preventing players from turning their view while touching the UI.
- **Rule of Non-Interference**: Set `Active = false` on ALL decorative, background, container, and overlay frames. Only interactive input elements (`ImageButton`, `TextButton`, or explicit `ContextActionService` touch buttons) should sink inputs.
- **Transparent Touch Buffers**: Use explicit hit-testing (e.g., `ImageButton.SliceScale` or custom distance threshold checks) rather than oversized bounding boxes so that empty spaces between action buttons pass touch input directly through to the camera.

### 3. Cross-Platform Input Abstraction (ContextActionService)
Do not build isolated input paths for Mobile, PC, and Console. Use `ContextActionService:BindAction` as the central dispatcher:
- Automatically generate mobile touch buttons via the `createTouchButton` flag.
- Bind `Enum.KeyCode` (Keyboard/Gamepad) and `Enum.UserInputType` simultaneously.
- Programmatically customize the generated touch button (`SetPosition`, `SetImage`, `SetTitle`) without instantiating fragile, unlinked custom UI hierarchies.

### 4. Safe Area and Inset Isolation
Mobile displays incorporate physical obstructions: rounded screen corners, display notches, camera cutouts (Dynamic Island), and operating system gesture bars (iOS Home Indicator, Android Navigation Bar).
- Use `ScreenGui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets` to enforce engine-level clamping away from physical cutouts.
- Retrieve runtime dynamic insets via `GuiService:GetGuiInset()` to dynamically shift top-aligned HUD elements below the top bar and system status indicators.
- Budget a minimum padding margin of 16 to 24 density-independent pixels (dp) from all physical screen edges.

### 5. Touch Target Sizing and Spacing Constraints
- **Minimum Target Size**: 44x44 dp (roughly 48x48 to 64x64 scale-adjusted pixels depending on device DPI). Touch targets smaller than 44dp lead to misclicks and player frustration.
- **Primary Action Target Size**: 64x64 dp to 88x88 dp (e.g., Jump, Attack).
- **Inter-Button Spacing**: Maintain a minimum separation of 12 to 16 pixels between adjacent touch buttons to eliminate multi-touch ambiguity.

---

## Workflow

```
[1. Input Architecture Setup]
               │
               ▼
[2. Safe Area Container Isolation]
               │
               ▼
[3. ContextActionService Binding]
               │
               ▼
[4. Ergonomic Layout & Styling Engine]
               │
               ▼
[5. Camera Drag Isolation & Pass-Through Audit]
               │
               ▼
[6. Orientation & Resolution Adaptation]
               │
               ▼
[7. Automated & Device Physical Verification]
```

### Step 1: Detect Device Capabilities
Check runtime capabilities rather than relying on crude device platform strings.
- Query `UserInputService.TouchEnabled` to confirm touch hardware presence.
- Query `UserInputService.GyroscopeEnabled` or `AccelerometerEnabled` if motion controls are supported.
- Validate if the device is a pure mobile form factor or a touchscreen laptop by listening for mouse movement deltas or keyboard input events alongside touch.

### Step 2: Establish Safe Area Root Hierarchy
1. Create a primary `ScreenGui` in `Players.LocalPlayer.PlayerGui`.
2. Set `ScreenGui.ResetOnSpawn = false`.
3. Set `ScreenGui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets`.
4. Insert a root frame named `TouchContainer` with:
   - `Size = UDim2.new(1, 0, 1, 0)`
   - `BackgroundTransparency = 1`
   - `Active = false`

### Step 3: Bind Actions via ContextActionService
Bind action handlers using `ContextActionService:BindAction()`.
1. Define unique action strings (e.g., `"PrimaryAttack"`, `"Dash"`, `"Interact"`).
2. Set `createTouchButton` parameter to `true`.
3. Map corresponding keycodes: `Enum.UserInputType.MouseButton1`, `Enum.KeyCode.E`, `Enum.KeyCode.ButtonX`.
4. Style and position the generated touch buttons via `ContextActionService:SetPosition()`, `SetImage()`, and `SetTitle()`.

### Step 4: Construct Custom Dynamic Touch Controls (If Replacing Default Joystick)
When default Roblox movement (`TouchGui`) is disabled (`Player:SetAttribute` or `StarterGui:SetCoreGuiEnabled`):
1. Construct a dynamic virtual joystick frame that remains hidden until `TouchStarted` occurs in the left movement zone.
2. Track the initial touch position (`TouchStarted`). Anchor the outer ring frame at this origin.
3. Track input movement (`TouchMoved`) to compute vector offset relative to origin.
4. Clamp the inner thumb knob within a maximum radius (e.g., 50–70 pixels).
5. Normalize the directional vector `(dx, dy)` and pass it into `Humanoid:Move(Vector3)` or your custom movement controller.
6. Clean up on `TouchEnded` or `TouchCancelled`.

### Step 5: Audit GUI Input Sinking (Camera Protection)
Iterate through all non-interactive frames in your experience:
- Set `Active = false` on background panels, icon frames, text banners, health meters, and layout holders.
- Test camera drag behavior over every square inch of screen layout to ensure zero dead zones where camera rotation gets blocked.

### Step 6: Handle Landscape vs Portrait Dynamic Layout Shifts
1. Connect a callback to `Workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize")`.
2. Read the aspect ratio: `ViewportSize.X / ViewportSize.Y`.
3. If aspect ratio `< 1.0` (Portrait), switch to the portrait layout profile (stack controls along the bottom 30% of screen height).
4. If aspect ratio `>= 1.0` (Landscape), switch to the landscape layout profile (split controls between bottom-left and bottom-right radial arcs).

---

## Luau Patterns

### Pattern 1: Production Cross-Platform Action Binding Engine
This pattern wraps `ContextActionService` to cleanly register actions with custom touch buttons, fallback keybindings, and automatic touch button styling.

```luau
--!strict
local ContextActionService = game:GetService("ContextActionService")
local UserInputService = game:GetService("UserInputService")
local Players = game:GetService("Players")

local MobileInputManager = {}
MobileInputManager.__index = MobileInputManager

type ActionConfig = {
	ActionName: string,
	Callback: (actionName: string, inputState: Enum.UserInputState, inputObject: InputObject) -> Enum.ContextActionResult?,
	TouchPosition: UDim2,
	TouchImage: string,
	TouchTitle: string,
	KeyBinds: { Enum.KeyCode | Enum.UserInputType },
}

function MobileInputManager.registerAction(config: ActionConfig)
	-- Bind action to keyboard, gamepad, and generate touch button if touch-enabled
	ContextActionService:BindAction(
		config.ActionName,
		config.Callback,
		true, -- createTouchButton
		table.unpack(config.KeyBinds)
	)

	-- Apply touch button modifications if running on a touch device
	if UserInputService.TouchEnabled then
		ContextActionService:SetPosition(config.ActionName, config.TouchPosition)
		ContextActionService:SetImage(config.ActionName, config.TouchImage)
		ContextActionService:SetTitle(config.ActionName, config.TouchTitle)

		local button = ContextActionService:GetButton(config.ActionName)
		if button then
			button.Size = UDim2.new(0, 64, 0, 64)
			button.BackgroundTransparency = 0.3
			button.BackgroundColor3 = Color3.fromRGB(20, 20, 20)
			
			-- Ensure UI corner styling for smooth touch feel
			local uiCorner = button:FindFirstChildOfClass("UICorner")
			if not uiCorner then
				uiCorner = Instance.new("UICorner")
				uiCorner.CornerRadius = UDim.new(0.5, 0) -- Perfect Circle
				uiCorner.Parent = button
			end

			-- Critical: Prevent touch button frame from blocking unhandled pass-through
			button.Active = true
		end
	end
end

function MobileInputManager.unregisterAction(actionName: string)
	ContextActionService:UnbindAction(actionName)
end

return MobileInputManager
```

### Pattern 2: Dynamic Safe-Area Overlay Manager
Computes dynamic screen safe-insets, combining `GuiService:GetGuiInset()` with device safe area padding to guarantee UI elements stay within anatomical bounds.

```luau
--!strict
local GuiService = game:GetService("GuiService")
local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")

local LocalPlayer = Players.LocalPlayer
local PlayerGui = LocalPlayer:WaitForChild("PlayerGui") :: PlayerGui

local SafeAreaManager = {}

function SafeAreaManager.createSafeScreenGui(name: string): ScreenGui
	local screenGui = Instance.new("ScreenGui")
	screenGui.Name = name
	screenGui.ResetOnSpawn = false
	-- Core engine device safe area handling (notches, curved corners)
	screenGui.ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets
	screenGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	screenGui.Parent = PlayerGui

	return screenGui
end

function SafeAreaManager.applyTopBarPadding(targetFrame: Frame)
	local function updateInset()
		local insetTopLeft, _ = GuiService:GetGuiInset()
		local topInset = insetTopLeft.Y

		-- Apply padding to accommodate Roblox TopBar and device status bars
		targetFrame.Position = UDim2.new(
			targetFrame.Position.X.Scale,
			targetFrame.Position.X.Offset,
			0,
			topInset + 8 -- 8px margin safety buffer
		)
	end

	-- Initial update and connection on top-bar size changes
	updateInset()
	GuiService:GetPropertyChangedSignal("TopbarInset"):Connect(updateInset)
end

return SafeAreaManager
```

### Pattern 3: Custom Dynamic Virtual Joystick with Non-Blocking Camera Pass-Through
A complete dynamic joystick pattern that triggers only when touching the left half of the screen, tracking vector directions without blocking camera drags on the right half.

```luau
--!strict
local UserInputService = game:GetService("UserInputService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local LocalPlayer = Players.LocalPlayer
local Character = LocalPlayer.Character or LocalPlayer.CharacterAdded:Wait()

local JOYSTICK_MAX_RADIUS = 60 -- Maximum distance knob can move (pixels)
local DEADZONE = 0.15 -- Deadzone threshold (0.0 to 1.0)

local activeTouchObject: InputObject? = nil
local joystickOrigin = Vector2.zero
local currentVector = Vector2.zero

-- UI Setup
local screenGui = Instance.new("ScreenGui")
screenGui.Name = "DynamicJoystickGui"
screenGui.ResetOnSpawn = false
screenGui.ScreenInsets = Enum.ScreenInsets.None
screenGui.Parent = LocalPlayer:WaitForChild("PlayerGui")

local baseFrame = Instance.new("Frame")
baseFrame.Name = "JoystickBase"
baseFrame.Size = UDim2.new(0, JOYSTICK_MAX_RADIUS * 2, 0, JOYSTICK_MAX_RADIUS * 2)
baseFrame.AnchorPoint = Vector2.new(0.5, 0.5)
baseFrame.BackgroundColor3 = Color3.fromRGB(0, 0, 0)
baseFrame.BackgroundTransparency = 0.5
baseFrame.Visible = false
baseFrame.Active = false -- CRITICAL: Must not block camera touches
baseFrame.Parent = screenGui

local baseCorner = Instance.new("UICorner")
baseCorner.CornerRadius = UDim.new(0.5, 0)
baseCorner.Parent = baseFrame

local knobFrame = Instance.new("Frame")
knobFrame.Name = "JoystickKnob"
knobFrame.Size = UDim2.new(0, 40, 0, 40)
knobFrame.AnchorPoint = Vector2.new(0.5, 0.5)
knobFrame.Position = UDim2.new(0.5, 0, 0.5, 0)
knobFrame.BackgroundColor3 = Color3.fromRGB(255, 255, 255)
knobFrame.BackgroundTransparency = 0.2
knobFrame.Active = false
knobFrame.Parent = baseFrame

local knobCorner = Instance.new("UICorner")
knobCorner.CornerRadius = UDim.new(0.5, 0)
knobCorner.Parent = knobFrame

-- Input Handling
UserInputService.InputBegan:Connect(function(input: InputObject, gameProcessed: boolean)
	if gameProcessed then return end
	if input.UserInputType ~= Enum.UserInputType.Touch then return end
	if activeTouchObject ~= nil then return end

	-- Restrict activation to left half of screen
	local touchPos = Vector2.new(input.Position.X, input.Position.Y)
	local viewportSize = workspace.CurrentCamera.ViewportSize
	if touchPos.X > viewportSize.X * 0.5 then return end

	activeTouchObject = input
	joystickOrigin = touchPos

	baseFrame.Position = UDim2.new(0, touchPos.X, 0, touchPos.Y)
	knobFrame.Position = UDim2.new(0.5, 0, 0.5, 0)
	baseFrame.Visible = true
end)

UserInputService.InputChanged:Connect(function(input: InputObject, gameProcessed: boolean)
	if input ~= activeTouchObject then return end

	local currentPos = Vector2.new(input.Position.X, input.Position.Y)
	local delta = currentPos - joystickOrigin
	local distance = delta.Magnitude

	if distance > JOYSTICK_MAX_RADIUS then
		delta = delta.Unit * JOYSTICK_MAX_RADIUS
	end

	knobFrame.Position = UDim2.new(0.5, delta.X, 0.5, delta.Y)

	-- Calculate normalized movement vector with deadzone
	local normalizedMagnitude = math.clamp(distance / JOYSTICK_MAX_RADIUS, 0, 1)
	if normalizedMagnitude < DEADZONE then
		currentVector = Vector2.zero
	else
		local adjustedMag = (normalizedMagnitude - DEADZONE) / (1 - DEADZONE)
		currentVector = delta.Unit * adjustedMag
	end
end)

local function resetJoystick()
	activeTouchObject = nil
	currentVector = Vector2.zero
	baseFrame.Visible = false
end

UserInputService.InputEnded:Connect(function(input: InputObject)
	if input == activeTouchObject then
		resetJoystick()
	end
end)

-- Drive character movement in render loop
RunService.RenderStepped:Connect(function()
	local char = LocalPlayer.Character
	if not char then return end
	local humanoid = char:FindFirstChildOfClass("Humanoid")
	if not humanoid then return end

	if currentVector.Magnitude > 0 then
		local camera = workspace.CurrentCamera
		local cameraCFrame = camera.CFrame

		-- Convert 2D screen joystick vector into 3D world movement relative to camera
		local forward = cameraCFrame.LookVector
		local right = cameraCFrame.RightVector
		
		-- Flatten vectors on horizontal Y plane
		forward = Vector3.new(forward.X, 0, forward.Z).Unit
		right = Vector3.new(right.X, 0, right.Z).Unit

		local moveDirection = (right * currentVector.X) + (forward * -currentVector.Y)
		humanoid:Move(moveDirection, false)
	end
end)
```

### Pattern 4: Responsive Orientation & Aspect Ratio Switcher
Dynamically restructures touch UI layouts when switching between landscape and portrait display modes.

```luau
--!strict
local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")

local Camera = Workspace.CurrentCamera
local LocalPlayer = Players.LocalPlayer
local PlayerGui = LocalPlayer:WaitForChild("PlayerGui")

local OrientationManager = {}

type LayoutBounds = {
	ActionClusterPosition: UDim2,
	ActionClusterSize: UDim2,
	JoystickAnchor: UDim2,
}

local LANDSCAPE_LAYOUT: LayoutBounds = {
	ActionClusterPosition = UDim2.new(1, -220, 1, -220),
	ActionClusterSize = UDim2.new(0, 200, 0, 200),
	JoystickAnchor = UDim2.new(0, 20, 1, -220),
}

local PORTRAIT_LAYOUT: LayoutBounds = {
	ActionClusterPosition = UDim2.new(0.5, -100, 1, -120),
	ActionClusterSize = UDim2.new(0, 200, 0, 100),
	JoystickAnchor = UDim2.new(0.5, -100, 1, -240),
}

function OrientationManager.bindLayoutContainer(containerFrame: Frame)
	local function updateLayout()
		local viewport = Camera.ViewportSize
		if viewport.X == 0 or viewport.Y == 0 then return end

		local aspectRatio = viewport.X / viewport.Y
		local currentLayout = (aspectRatio >= 1.0) and LANDSCAPE_LAYOUT or PORTRAIT_LAYOUT

		local actionCluster = containerFrame:FindFirstChild("ActionCluster") :: Frame?
		if actionCluster then
			actionCluster.Position = currentLayout.ActionClusterPosition
			actionCluster.Size = currentLayout.ActionClusterSize
		end

		local joystickHolder = containerFrame:FindFirstChild("JoystickHolder") :: Frame?
		if joystickHolder then
			joystickHolder.Position = currentLayout.JoystickAnchor
		end
	end

	Camera:GetPropertyChangedSignal("ViewportSize"):Connect(updateLayout)
	task.spawn(updateLayout)
end

return OrientationManager
```

---

## Platform Pitfalls

### 1. The `Active = true` Default Frame Trap
- **Issue**: Default Studio properties for several GUI instances set `Active = true`. When a mobile player attempts to drag their finger across a GUI container to rotate the camera, the drag is swallowed by the frame, freezing the camera.
- **Fix**: Recursively set `Active = false` on all non-clickable GUI instances during initialization. Ensure that only explicit buttons or touch sinks retain `Active = true`.

### 2. `UserInputService.TouchEnabled` False Positives
- **Issue**: Modern Windows laptops (e.g., Microsoft Surface, touch-enabled laptops) return `TouchEnabled = true` while using mouse and keyboard as their primary control style. Assuming `TouchEnabled = true` means "Mobile Device" leads to forced mobile UIs on desktop screens.
- **Fix**: Combine capability flags. Detect if `TouchEnabled == true` AND `KeyboardEnabled == false` or `AccelerometerEnabled == true` to classify pure mobile clients. Alternatively, rely on input-type auto-switching (show touch controls when `LastInputType == Enum.UserInputType.Touch`).

### 3. Screen Notch Truncation & Safe Inset Violations
- **Issue**: Hardcoding touch button positions using raw absolute offsets (e.g., `UDim2.new(0, 10, 0, 10)`) positions controls directly underneath iPhone hardware camera notches or Android camera cutouts.
- **Fix**: Always parent touch elements inside a `ScreenGui` configured with `ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets`, or offset positions dynamically using `GuiService:GetGuiInset()`.

### 4. ContextActionService Touch Button Cleanup Leaks
- **Issue**: Calling `ContextActionService:UnbindAction()` correctly removes the input mapping, but if custom scripts modified button properties directly without clean state management, residual touch button states or lingering references can cause ghost touches upon respawn.
- **Fix**: Use explicit lifetime wrappers for touch bindings. Clean up custom action buttons during character despawn or state transitions (`Player.CharacterRemoving`).

### 5. Multi-Touch ID Collisions
- **Issue**: Processing multi-touch inputs by assuming index `1` is always the movement thumb leads to broken movement when players tap action buttons with a second or third finger.
- **Fix**: Never identify a touch by array index position. Store unique `InputObject` references (or `InputObject.Position` tracking IDs) when `InputBegan` triggers, and check equality (`input == storedTouchObject`) during `InputChanged` and `InputEnded`.

---

## Verification

### 1. Studio Device Emulation Testing
Execute tests using Roblox Studio's **Device Emulation** mode (`Test` -> `Device`):
- **Test Profiles**:
  - iPhone 13 Pro (Notch testing + Safe Insets)
  - iPad Air (4:3 Tablet ratio layout testing)
  - Samsung Galaxy S22 / Google Pixel 6 (Android gesture bar testing)
- **Camera Rotation Check**: Drag across empty screen space, decorative frames, and spaces between action buttons. Verify the camera rotates 360 degrees smoothly without stutters or input drops.
- **Multi-Touch Simulation**: Hold the virtual joystick with one finger while tapping action buttons (Jump, Attack) with a second input to ensure non-blocking parallel execution.

### 2. Physical Device Testing Matrix
Studio emulation does not accurately reflect touch hardware sampling rates, latency, or physical thumb ergonomics. Validate on physical hardware:

| Test Parameter | Acceptance Criteria | Failure Signature |
| :--- | :--- | :--- |
| **Touch Response Time** | Action executes within < 16ms of touch down. | Input lag or delayed button state change visual. |
| **Camera Pan Pass-Through** | 100% of swipes outside action buttons rotate camera. | Camera stutters or freezes when swiping over non-button UI. |
| **Thumb Ergonomic Reach** | Primary action reachable without shifting hand grip. | Player must stretch thumb unnaturally or move hand position. |
| **Notch / Edge Clearance** | > 16dp spacing between physical hardware and UI elements. | UI covered by camera island, notch, or system home bar. |
| **Orientation Switch** | Smooth reflow between Landscape and Portrait within 1 frame. | UI components clipped off-screen or overlapping on rotate. |

### 3. Verification Assertions Script
Run this automated UI audit script in Studio Play mode to detect rogue touch-sinking frames:

```luau
-- Audit Script: Execute in Command Bar during Play Mode to find touch sinks
local function auditTouchSinks(parent: Instance)
	for _, child in parent:GetChildren() do
		if child:IsA("GuiObject") then
			local isInteractive = child:IsA("ImageButton") or child:IsA("TextButton")
			if child.Active and not isInteractive then
				warn(string.format("[Touch Audit Warning]: Non-interactive Frame '%s' has Active = true! This will block camera touch drags.", child:GetFullName()))
			end
			auditTouchSinks(child)
		end
	end
end

local player = game:GetService("Players").LocalPlayer
if player and player:FindFirstChild("PlayerGui") then
	auditTouchSinks(player.PlayerGui)
	print("[Touch Audit]: ScreenGui scan complete.")
end
```

---

## Tuning Checklist

- [ ] **Device Safe Insets**: `ScreenGui.ScreenInsets` is explicitly set to `Enum.ScreenInsets.DeviceSafeInsets` on all mobile control screen instances.
- [ ] **Frame Active Property Audit**: All background frames, containers, health bars, and overlay labels have `Active = false`.
- [ ] **Minimum Touch Target Size**: Every touch button maintains a minimum target size of `44x44` pixels (recommended: `64x64` to `80x80` pixels for primary combat buttons).
- [ ] **Inter-Button Clearance**: Action buttons have at least `12-16` pixels of clear separation to prevent accidental multi-button triggers.
- [ ] **Dynamic Virtual Joystick Deadzone**: Set joystick deadzone to `0.15` (15%) to avoid float drift from light thumb touches.
- [ ] **Joystick Max Range Radius**: Clamped between `50` and `70` pixels for rapid directional switching without thumb fatigue.
- [ ] **Multi-Touch Tracking**: Touch input handlers track explicit `InputObject` references rather than relying on index positions or single-input assumptions.
- [ ] **ContextActionService Integration**: Primary gameplay actions use `ContextActionService:BindAction` with cross-platform key mapping and custom touch button configuration.
- [ ] **Orientation Reflow**: Camera aspect ratio changes dynamically reposition touch controls between Landscape and Portrait modes.
- [ ] **TopBar Offset Isolation**: Top-aligned HUD elements dynamically sample `GuiService:GetGuiInset()` to guarantee clearance below standard Roblox top bars.
