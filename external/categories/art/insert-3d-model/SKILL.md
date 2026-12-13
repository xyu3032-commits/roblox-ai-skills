---
name: insert-3d-model
description: Bring one of the user's Kitpop 3D models into their Roblox place, then set it on the ground, scale it and anchor it. Use when the user asks to add, insert or import a Kitpop 3D model, prop or object into Roblox Studio.
---

# Insert a Kitpop 3D model

Tools: Kitpop MCP (`kitpop_*`) and the Roblox Studio MCP server. No Kitpop credits are spent.

## 1. Connect

1. `kitpop_whoami`. If not linked, show the link steps from the message and stop.
2. `list_roblox_studios` → `studio_id` (ask if there are several). Every Studio call needs it.
3. `get_studio_state`: must be editing, not play testing.

## 2. Pick and download

`kitpop_list_packs` → `models3d` (on page 0). Show names and triangle counts; ask which one and how tall it should
be in studs (default 5; a Roblox character is about 5 studs). Say the plan: "Import it, stand it on the ground in front
of the camera, N studs tall, anchored. Ctrl+Z undoes the placement." Wait for OK.

`kitpop_download_asset` with `modelId` → the original `.glb` (texture embedded) at its original size; the scaling below
sets the height. If the result has a `note`, the model is over Roblox's 20,000-triangle mesh limit: prefer the Bridge
path below (Bridge brings a simplified copy); Import 3D may refuse it.

## 3. Bring it into Studio

`insert_asset` only takes Roblox asset ids, so the model needs one click from the user. Never turn on
HttpService.HttpEnabled or change other place settings to get around this.

1. `list_plugin_guis` (with `studio_id`). If it lists the Kitpop Bridge plugin (`Kitpop.rbxmx` / `KitpopWidget`, or a
   plugin named Kitpop Bridge), tell the user: "Plugins tab → **Kitpop Bridge** → **3D Models** → press **Insert** on
   *<model name>*." Bridge uploads the mesh and texture itself and adds a textured MeshPart.
2. Otherwise: "Home tab → **Import 3D** → choose *<file>* → **Import** (default settings are fine)." Give the exact
   file in the form Studio sees: a `/mnt/c/...` path (assistant in WSL) becomes `C:\...` with backslashes; a WSL home
   path becomes `\\wsl.localhost\<distro>\home\...`. The import arrives as a Model named like the file.
3. Wait until the user says it is in.

Then find it: `search_game_tree` (`datamodel_type: "Edit"`, `path: "Workspace"`) for a new Model or MeshPart named like the file (or ask the user to
select it and use what is selected). Confirm the instance path with the user if there is any doubt.

## 4. Place, scale, anchor (one undoable step)

With `execute_luau` (`datamodel_type: "Edit"`), filling `PATH` and `TARGET_HEIGHT`:

```lua
local PATH = { "Workspace", "Gummy Bear" } -- path from search_game_tree
local TARGET_HEIGHT = 5                    -- studs

local target = game
for _, name in PATH do target = target:FindFirstChild(name) end
assert(target and (target:IsA("Model") or target:IsA("BasePart")), "Model not found at " .. table.concat(PATH, "."))

-- execute_luau records this whole call as one undo step (Ctrl+Z); do not call TryBeginRecording (it fails inside it).
local ok, result = pcall(function()
	local model = target
	if not model:IsA("Model") then
		model = Instance.new("Model")
		model.Name = target.Name
		model.Parent = target.Parent
		target.Parent = model
		model.PrimaryPart = target
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then d.Anchored = true end
	end
	if target:IsA("BasePart") then target.Anchored = true end

	local _, size = model:GetBoundingBox()
	if size.Y > 0 then model:ScaleTo(model:GetScale() * TARGET_HEIGHT / size.Y) end

	-- In front of the camera, keeping the model's own rotation.
	local cam = workspace.CurrentCamera
	local look = cam.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	flat = flat.Magnitude > 1e-3 and flat.Unit or Vector3.new(0, 0, -1)
	local spot = cam.CFrame.Position + flat * (TARGET_HEIGHT * 2 + 8)
	local pivot = model:GetPivot()
	model:PivotTo(pivot.Rotation + Vector3.new(spot.X, pivot.Position.Y, spot.Z))

	-- Sit the bottom of the bounding box on the ground.
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { model }
	local hit = workspace:Raycast(Vector3.new(spot.X, spot.Y + 200, spot.Z), Vector3.new(0, -1000, 0), params)
	local groundY = hit and hit.Position.Y or 0
	local box, bsize = model:GetBoundingBox()
	local bottom = box.Position.Y - bsize.Y / 2
	model:PivotTo(model:GetPivot() + Vector3.new(0, groundY - bottom, 0))

	game:GetService("Selection"):Set({ model })
	return string.format("%s: %.1f studs tall on y=%.1f", model:GetFullName(), TARGET_HEIGHT, groundY)
end)
if not ok then error(result) end
return result
```

## 5. Check and finish

`screen_capture` (`studio_id`, `capture_id: "Kitpop_Model"`). Check: texture is on (not plain grey), the model stands on the ground (not
floating or sunk), it is the right size next to the scene. If the texture looks wrong, `inspect_instance` the
MeshPart (TextureID / SurfaceAppearance) and tell the user.
Tell the user: where it is (selected), its height, that it is anchored, and that Ctrl+Z undoes the placement
(the import itself is a separate undo step).
