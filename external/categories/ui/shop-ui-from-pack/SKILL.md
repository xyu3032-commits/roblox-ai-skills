---
name: shop-ui-from-pack
description: Build a mobile-friendly shop ScreenGui in Roblox Studio using the images from the user's Kitpop pack (panel, buttons, item icons). Use when the user asks for a shop, store, item shop or purchase menu UI made from their Kitpop art.
---

# Shop UI from a Kitpop pack

Tools: Kitpop MCP (`kitpop_*`) and the Roblox Studio MCP server. No Kitpop credits are spent.
Use the pack's own images. Do not invent a different art style.

## 1. Connect

1. `kitpop_whoami`. If not linked, show the link steps from the message and stop.
2. `list_roblox_studios` and take the `studio_id` of the place the user means (ask if there are several).
   Every Studio tool call needs this `studio_id`.
3. `get_studio_state`. If a play test is running, ask the user to stop it (or use `start_stop_play` after asking).
4. `search_game_tree` (`datamodel_type: "Edit"`, `path: "StarterGui"`) for `KitpopShop`. If it exists, ask whether to replace it.

## 2. Pick the images

`kitpop_list_packs` → ask which pack if more than one → `kitpop_get_pack`.
- `ui` group: a **panel/frame** background and a **button** image (names usually say panel, frame, window, button).
  If there is none, the shop uses plain rounded frames, so say that.
- `icons` group: the **item icons** (up to 6; `category` `gamepass` / `dev-product` / `currency` fit best) and a **shop icon** for the open button (name with shop/store/cart, or ask).

Show the choice as a short list with item names and ask the user for prices (text only, like `R$ 49`) and
whether each item is a game pass or a developer product. Wait for OK.

## 3. Upload

`kitpop_download_asset` (`packId`, `assetId`) for each chosen image → keep its `uploadUrl`. Then
`upload_image` with `studio_id` and `imagePaths` = the `uploadUrl` values (all images in one call). It only
takes http(s) URLs, never a local path, and returns a map of each URL → `rbxassetid://<id>`.
Upload each image once, even if it is used several times.

## 4. Build (one undoable step)

Run this with `execute_luau` (`datamodel_type: "Edit"`), after filling `IMG` and `ITEMS`. Use `""` for an image you do not have.

```lua
local StarterGui = game:GetService("StarterGui")

local IMG = { panel = "", button = "", shopIcon = "" }
local ITEMS = {
	-- { name = "Speed Coil", image = "rbxassetid://123", price = "R$ 49", gamePassId = 0, productId = 0 },
}

-- execute_luau records this whole call as one undo step (Ctrl+Z); do not call TryBeginRecording (it fails inside it).
local ok, err = pcall(function()
	local function new(class, props, parent)
		local o = Instance.new(class)
		for k, v in props do o[k] = v end
		o.Parent = parent
		return o
	end
	local function round(parent, px) new("UICorner", { CornerRadius = UDim.new(0, px) }, parent) end
	local function textCap(parent, max) new("UITextSizeConstraint", { MaxTextSize = max, MinTextSize = 10 }, parent) end
	local font = Font.fromEnum(Enum.Font.FredokaOne)
	local DARK = Color3.fromRGB(28, 30, 44)

	local gui = new("ScreenGui", { Name = "KitpopShop", ResetOnSpawn = false, IgnoreGuiInset = true,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)

	-- Open button: left edge, middle; big enough for thumbs (56–110 px).
	local open = new("ImageButton", { Name = "OpenShop", AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.fromScale(0.015, 0.5), Size = UDim2.fromScale(0.12, 0.12), Image = IMG.shopIcon,
		ScaleType = Enum.ScaleType.Fit, BackgroundColor3 = DARK, BackgroundTransparency = IMG.shopIcon ~= "" and 1 or 0 }, gui)
	new("UIAspectRatioConstraint", {}, open)
	new("UISizeConstraint", { MinSize = Vector2.new(56, 56), MaxSize = Vector2.new(110, 110) }, open)
	if IMG.shopIcon == "" then
		round(open, 14)
		local t = new("TextLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = "SHOP",
			TextScaled = true, FontFace = font, TextColor3 = Color3.new(1, 1, 1) }, open)
		textCap(t, 28)
	end

	-- Panel: centered, keeps its shape on phones and big screens.
	local panel = new("ImageLabel", { Name = "Panel", Visible = false, AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.92, 0.85), Image = IMG.panel,
		ScaleType = Enum.ScaleType.Stretch, BackgroundColor3 = DARK, BackgroundTransparency = IMG.panel ~= "" and 1 or 0.05 }, gui)
	round(panel, 18)
	new("UIAspectRatioConstraint", { AspectRatio = 1.45 }, panel)
	new("UISizeConstraint", { MaxSize = Vector2.new(920, 640) }, panel)

	local title = new("TextLabel", { Name = "Title", Position = UDim2.fromScale(0.05, 0.03), Size = UDim2.fromScale(0.7, 0.12),
		BackgroundTransparency = 1, Text = "Shop", TextScaled = true, FontFace = font, TextColor3 = Color3.new(1, 1, 1),
		TextXAlignment = Enum.TextXAlignment.Left }, panel)
	textCap(title, 48)
	new("UIStroke", { Thickness = 2 }, title)

	local close = new("TextButton", { Name = "Close", AnchorPoint = Vector2.new(1, 0), Position = UDim2.fromScale(0.97, 0.03),
		Size = UDim2.fromScale(0.1, 0.12), Text = "X", TextScaled = true, FontFace = font, TextColor3 = Color3.new(1, 1, 1),
		BackgroundColor3 = Color3.fromRGB(220, 60, 60) }, panel)
	new("UIAspectRatioConstraint", {}, close)
	new("UISizeConstraint", { MinSize = Vector2.new(44, 44) }, close)
	round(close, 10)
	textCap(close, 32)

	local grid = new("ScrollingFrame", { Name = "Items", Position = UDim2.fromScale(0.04, 0.18), Size = UDim2.fromScale(0.92, 0.78),
		BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 6, ScrollingDirection = Enum.ScrollingDirection.Y,
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y }, panel)
	-- Offset cells; the LocalScript recomputes them from the real width (2 columns on phones, 3 on wider screens).
	new("UIGridLayout", { CellSize = UDim2.fromOffset(150, 195), CellPadding = UDim2.fromOffset(10, 10),
		SortOrder = Enum.SortOrder.LayoutOrder, HorizontalAlignment = Enum.HorizontalAlignment.Center }, grid)
	new("UIPadding", { PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 6) }, grid)

	for i, item in ITEMS do
		local card = new("Frame", { Name = "Item" .. i, LayoutOrder = i, BackgroundColor3 = Color3.fromRGB(255, 255, 255),
			BackgroundTransparency = 0.85 }, grid)
		round(card, 12)
		card:SetAttribute("GamePassId", item.gamePassId or 0)
		card:SetAttribute("ProductId", item.productId or 0)
		local icon = new("ImageLabel", { Name = "Icon", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.05),
			Size = UDim2.fromScale(0.8, 0.55), BackgroundTransparency = 1, Image = item.image, ScaleType = Enum.ScaleType.Fit }, card)
		new("UIAspectRatioConstraint", {}, icon)
		local name = new("TextLabel", { Name = "ItemName", Position = UDim2.fromScale(0.05, 0.6), Size = UDim2.fromScale(0.9, 0.14),
			BackgroundTransparency = 1, Text = item.name, TextScaled = true, FontFace = font, TextColor3 = Color3.new(1, 1, 1) }, card)
		textCap(name, 24)
		new("UIStroke", { Thickness = 1.5 }, name)
		local buy = new("ImageButton", { Name = "Buy", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.96),
			Size = UDim2.fromScale(0.85, 0.18), Image = IMG.button, ScaleType = Enum.ScaleType.Stretch,
			BackgroundColor3 = Color3.fromRGB(60, 190, 90), BackgroundTransparency = IMG.button ~= "" and 1 or 0 }, card)
		round(buy, 10)
		new("UISizeConstraint", { MinSize = Vector2.new(0, 36) }, buy)
		local price = new("TextLabel", { Name = "Price", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1,
			Text = item.price or "Buy", TextScaled = true, FontFace = font, TextColor3 = Color3.new(1, 1, 1) }, buy)
		textCap(price, 24)
		new("UIStroke", { Thickness = 1.5 }, price)
	end

	local ls = new("LocalScript", { Name = "ShopController" }, gui)
	ls.Source = [==[
local MarketplaceService = game:GetService("MarketplaceService")
local player = game:GetService("Players").LocalPlayer
local gui = script.Parent
local panel = gui:WaitForChild("Panel")
local grid = panel:WaitForChild("Items")
local layout = grid:WaitForChild("UIGridLayout")

gui:WaitForChild("OpenShop").Activated:Connect(function() panel.Visible = not panel.Visible end)
panel:WaitForChild("Close").Activated:Connect(function() panel.Visible = false end)

local function relayout()
	local w = grid.AbsoluteSize.X - grid.ScrollBarThickness
	local cols = w < 420 and 2 or 3
	local pad = layout.CellPadding.X.Offset
	local cw = math.max(80, math.floor((w - pad * (cols + 1)) / cols))
	layout.CellSize = UDim2.fromOffset(cw, math.floor(cw * 1.3))
end
grid:GetPropertyChangedSignal("AbsoluteSize"):Connect(relayout)
relayout()

for _, card in grid:GetChildren() do
	local buy = card:FindFirstChild("Buy")
	if buy then
		buy.Activated:Connect(function()
			local pass, product = card:GetAttribute("GamePassId") or 0, card:GetAttribute("ProductId") or 0
			if pass > 0 then
				MarketplaceService:PromptGamePassPurchase(player, pass)
			elseif product > 0 then
				MarketplaceService:PromptProductPurchase(player, product)
			else
				warn("[KitpopShop] Set the GamePassId or ProductId attribute on " .. card.Name)
			end
		end)
	end
end
]==]

	local old = StarterGui:FindFirstChild("KitpopShop")
	if old then old:Destroy() end
	gui.Parent = StarterGui
	panel.Visible = true -- open in the editor for the screenshot; step 5 closes it again
end)
if not ok then error(err) end
return "KitpopShop created"
```

If setting `LocalScript.Source` fails, create the script empty and write the same text with the Studio MCP
script tools (`multi_edit`).

## 5. Check and finish

1. `screen_capture` (`studio_id`, `capture_id: "Kitpop_Shop"`). StarterGui is drawn in the edit viewport, so the open panel shows.
   Look for: images that are blank or grey (moderation still pending, or a wrong id), text that overflows, cards cut off.
   Fix what you can (another undoable `execute_luau`).
2. Close the panel for play: `execute_luau` setting
   `StarterGui.KitpopShop.Panel.Visible = false`.
3. Tell the user:
   - It is in **StarterGui → KitpopShop**; Ctrl+Z removes it.
   - Fill **GamePassId** / **ProductId** attributes on each `Items/ItemN` card (Properties → Attributes) with the ids from the Creator Hub.
   - Developer products also need a server `ProcessReceipt` handler to give the item; game passes need a
     `UserOwnsGamePassAsync` check. Offer to write them.
   - Test on phone sizes with the Device Emulator (Test tab).
