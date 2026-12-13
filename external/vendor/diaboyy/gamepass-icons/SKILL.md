---
name: gamepass-icons
description: Prepare game pass and developer product icons from the user's Kitpop pack, upload them to Roblox and give a list of asset ids. Use when the user asks for game pass icons, dev product icons, badge icons or "monetization icons" from Kitpop.
---

# Game pass and developer product icons

Tools: Kitpop MCP (`kitpop_*`) and the Roblox Studio MCP server. No Kitpop credits are spent.

Two different uses, say which applies:
- **The pass/product's own icon** is set on the Creator Hub as a **file** (Monetization → Passes or
  Developer Products → create/edit → image). For that the downloaded PNG is what matters.
- **In-game use** (shop buttons, HUD, prompts in your UI) needs an **asset id**: that is what `upload_image` gives.

## 1. Connect

1. `kitpop_whoami`. If not linked, show the link steps from the message and stop.
2. `list_roblox_studios` → `studio_id` of the user's place (ask if there are several). Every Studio call needs it.

## 2. Pick the icons

`kitpop_list_packs` → ask which pack if more than one → `kitpop_get_pack` with `group: "icons"`.
Choose icons whose `category` is `gamepass`, `dev-product` or `badge` (names help too: VIP, 2x, coins, gems...). If
unclear, list all icons with names and ask. Tell the user the list and wait for OK.

Notes for the user:
- Game pass icons are shown in a **circle**: keep the important part in the middle.
- Square images work best; Roblox shows them at 512×512 or smaller.

## 3. Download and upload

`kitpop_download_asset` (`packId`, `assetId`) for each icon → keep `path` (for the Creator Hub) and `uploadUrl`. Then
`upload_image` with `studio_id` and `imagePaths` = the `uploadUrl` values (all images in one call). It only
takes http(s) URLs, never a local path, and returns a map of each URL → `rbxassetid://<id>`.

## 4. Save the ids in the place (one undoable step)

Ask first. If the user agrees, create a ModuleScript so scripts can use the ids. With `execute_luau` (`datamodel_type: "Edit"`):

```lua
local RS = game:GetService("ReplicatedStorage")
local ICONS = {
	-- ["VIP"] = "rbxassetid://123",
}

-- execute_luau records this whole call as one undo step (Ctrl+Z); do not call TryBeginRecording (it fails inside it).
local ok, err = pcall(function()
	local lines = { "-- Kitpop icon asset ids. Use: require(game.ReplicatedStorage.KitpopIcons).VIP", "return {" }
	local names = {}
	for name in ICONS do table.insert(names, name) end
	table.sort(names)
	for _, name in names do
		table.insert(lines, string.format("\t[%q] = %q,", name, ICONS[name]))
	end
	table.insert(lines, "}")
	local mod = RS:FindFirstChild("KitpopIcons") or Instance.new("ModuleScript")
	mod.Name = "KitpopIcons"
	mod.Source = table.concat(lines, "\n")
	mod.Parent = RS
end)
if not ok then error(err) end
return "ReplicatedStorage.KitpopIcons saved"
```

If setting `Source` fails, write the same text with `multi_edit`.

## 5. Check with a screenshot

Show the uploaded icons once so problems are visible (blank = moderation pending or wrong id). With `execute_luau`,
add a temporary `ScreenGui` named `KitpopPreview` to StarterGui: a centered Frame with a
UIGridLayout (CellSize 120×120) and one ImageLabel per id (`ScaleType = Fit`, a UICorner with radius 0.5 to show the
circle crop). Then `screen_capture` (`capture_id: "Kitpop_Icons"`). Then remove `StarterGui.KitpopPreview` (another `execute_luau`) so the place is
left as before.

## 6. Report

A table: name · local file · `rbxassetid://…`. Then: "On the Creator Hub: Creations → your experience →
Monetization → Passes (or Developer Products) → pick the pass → upload the file listed above." Mention
`ReplicatedStorage.KitpopIcons` if created (Ctrl+Z removes it).
