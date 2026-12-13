---
name: logo-sign
description: Put the game logo from the user's Kitpop pack on a sign in their Roblox place (a Part with a SurfaceGui), standing on the ground in front of the camera. Use when the user asks for a logo sign, title sign, billboard or entrance sign with their Kitpop logo.
---

# Logo sign

Tools: Kitpop MCP (`kitpop_*`) and the Roblox Studio MCP server. No Kitpop credits are spent.

## 1. Connect

1. `kitpop_whoami`. If not linked, show the link steps from the message and stop.
2. `list_roblox_studios` → `studio_id` (ask if there are several). Every Studio call needs it.
3. `get_studio_state`: must be editing, not play testing.

## 2. Pick the logo

`kitpop_list_packs` → ask which pack if more than one → `kitpop_get_pack`. The logo is usually in `ui` or
`icons` with logo / title / wordmark in its name. If none or several, ask.
Ask two things (offer defaults): **width in studs** (default 16) and **style**: `floating` (only the logo shows;
default) or `board` (logo on a colored board).
Say the plan: "A sign about 16 studs wide, standing on the ground in front of the camera, facing it. Ctrl+Z removes it."
Wait for OK.

## 3. Download and upload

`kitpop_download_asset` (`packId`, `assetId`) → keep `width`, `height` and `uploadUrl` →
`upload_image` with `studio_id` and `imagePaths` = the `uploadUrl` values (all images in one call). It only
takes http(s) URLs, never a local path, and returns a map of each URL → `rbxassetid://<id>`.

## 4. Build (one undoable step)

With `execute_luau` (`datamodel_type: "Edit"`), filling the first four values:

```lua
local IMAGE = "rbxassetid://000"
local IMG_W, IMG_H = 1024, 512 -- from kitpop_download_asset
local WIDTH = 16                 -- studs
local STYLE = "floating"         -- or "board"

-- execute_luau records this whole call as one undo step (Ctrl+Z); do not call TryBeginRecording (it fails inside it).
local ok, result = pcall(function()
	local height = WIDTH * IMG_H / IMG_W
	local cam = workspace.CurrentCamera
	local look = cam.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = flat.Magnitude > 1e-3 and flat.Unit or Vector3.new(0, 0, -1)
	local spot = cam.CFrame.Position + flat * (WIDTH * 1.5 + 8)

	local model = Instance.new("Model")
	model.Name = "KitpopSign"
	local board = Instance.new("Part")
	board.Name = "Board"
	board.Size = Vector3.new(WIDTH, height, 0.4)
	board.Anchored = true
	board.Material = Enum.Material.SmoothPlastic
	board.Color = Color3.fromRGB(30, 32, 48)
	if STYLE == "floating" then
		board.Transparency = 1
		board.CanCollide = false
		board.CastShadow = false
	end
	board.Parent = model

	-- Pixel density: canvas = size × PixelsPerStud. Keep the long side near 1024 px (Roblox stores images at most 1024 px):
	-- more pixels do not add detail, they only make TextScaled text look small (it stops at 100 px).
	local pps = math.clamp(math.floor(1024 / math.max(WIDTH, height)), 10, 100)
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local sg = Instance.new("SurfaceGui")
		sg.Name = "Logo" .. face.Name
		sg.Face = face
		sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		sg.PixelsPerStud = pps
		sg.LightInfluence = 0 -- stays bright at night
		sg.Parent = board
		local img = Instance.new("ImageLabel")
		img.Size = UDim2.fromScale(1, 1)
		img.BackgroundTransparency = 1
		img.Image = IMAGE
		img.ScaleType = Enum.ScaleType.Fit
		img.Parent = sg
	end

	-- Stand on the ground, front face (−Z, LookVector) toward the camera.
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { model }
	local hit = workspace:Raycast(spot + Vector3.new(0, 200, 0), Vector3.new(0, -1000, 0), params)
	local groundY = hit and hit.Position.Y or 0
	local camFlat = Vector3.new(cam.CFrame.Position.X, 0, cam.CFrame.Position.Z)
	local base = Vector3.new(spot.X, 0, spot.Z)
	board.CFrame = CFrame.lookAt(base, camFlat) + Vector3.new(0, groundY + height / 2 + 0.5, 0)
	model.PrimaryPart = board
	model.Parent = workspace
	game:GetService("Selection"):Set({ model })
	return model:GetFullName()
end)
if not ok then error(result) end
return result
```

## 5. Check and finish

`screen_capture` (`studio_id`, `capture_id: "Kitpop_Sign"`). Check: the logo is visible and not mirrored, stands on the ground, faces the
camera. A blank sign usually means moderation is still pending (wait a few minutes) or a wrong id.
Tell the user: it is `Workspace.KitpopSign` (selected), move/rotate it freely, Ctrl+Z removes it.
To check the back face, move the camera with `execute_luau` (save `workspace.CurrentCamera.CFrame`, set it behind
the sign, `task.wait(1)`), `screen_capture`, then put the camera back. `screen_capture`'s own `camera_position` can
show a SurfaceGui face blank the first time that face comes into view.
Notes to share if they edit it:
- **PixelsPerStud**: bigger sign → lower value; the canvas should stay near 1024 px on its long side.
- **TextScaled** stops at 100 px text size, so text added on a big SurfaceGui can look small; lower PixelsPerStud
  or use a fixed TextSize instead.
