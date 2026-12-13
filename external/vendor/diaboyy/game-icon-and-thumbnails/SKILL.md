---
name: game-icon-and-thumbnails
description: Get the game icon and game page thumbnails from the user's Kitpop pack and set them up for their Roblox experience. Use when the user asks for a game icon, experience icon, thumbnails, game page images or "store page" art from Kitpop.
---

# Game icon and thumbnails from a Kitpop pack

Tools: Kitpop MCP (`kitpop_*`) and the Roblox Studio MCP server. No Kitpop credits are spent.

The game icon and thumbnails are not objects in the place: Roblox takes them as **files** in
Game Settings (or on the Creator Hub). So this skill downloads the right files, checks them, and
tells the user exactly where to put them. It changes nothing in the place.

## 1. Find the art

1. `kitpop_whoami`. If it says Kitpop is not linked, show the user the link steps from the message and stop.
2. `kitpop_list_packs`. If there is more than one pack, ask which one (show names).
3. `kitpop_get_pack` with `group: "icons"`, then with `group: "thumbnails"`.
   - **Icon**: a square image whose name says icon / game icon / experience icon. If several fit, list them and ask.
   - **Thumbnails**: images in `thumbnails` (16:9). Roblox shows up to 10. `keyart` is 3:2, so Roblox
     crops its top and bottom; use it only if there are no 16:9 thumbnails, and say so.

## 2. Say the plan, then download

Tell the user in one short list: which icon, which thumbnails, that files go to their computer, and
that nothing in the place changes. Wait for OK. Then `kitpop_download_asset` for each one
(`packId` + `assetId`) and keep the returned `path`, `width` and `height`.

Check each file and mention any problem:
- Icon: square (width = height). Roblox shows it at 512×512 and rounds the corners, so text near the edges may be cut.
- Thumbnails: about 16:9 (width / height ≈ 1.78). 1024×576 is accepted.

## 3. Tell the user where to put them

Give the file paths in a list, in the form Studio sees (a `/mnt/c/...` path from an assistant in WSL becomes
`C:\...` with backslashes), then:

- **In Studio**: Home → **Game Settings** → **Basic Info** → **Game Icon** (pick the icon file) and
  **Thumbnails** (add the thumbnail files, drag to reorder; the first one shows first) → **Save**.
  The place must be published to Roblox first (File → Publish to Roblox).
- **Or on the Creator Hub**: Creations → the experience → its settings page → icon and thumbnails.

New images go through Roblox moderation; they can show as pending for a few minutes.

## 4. Check

Ask the user to confirm the icon and thumbnails appear in Game Settings after saving. If they want to see
them first, you can show the downloaded files (open the paths) before they upload.
Do not upload these files with `upload_image`: that makes extra Decal/Image assets that Game Settings does not use.
