---
name: roblox-icon-design
description: Design and produce consistent Roblox game icon families, including abilities, currencies, inventory and equipment, upgrades, quests, status effects, rarity treatments, achievements, atlases and sprite sheets. Use for silhouette, family rules, small-size readability, alpha and edge cleanup, and procedural, Blender or generation-assisted production. Not for experience icons and thumbnails.
---

# Icon design

Use this for in-game icons. Use `roblox-image-generation` for experience icons, thumbnails and prompt craft, `roblox-art-direction` for the bible, `roblox-advanced-ui` for placement, and `roblox-asset-pipeline` for the registry and upload.

1. **Inventory the set before drawing.** List every icon the game needs by category, the display sizes, the backgrounds they sit on, and the rarity or state variants. A family designed for forty items at 48 px is different from one for six hero abilities.
2. **Write the family rules.** Fix viewing angle, perspective, outline weight, light direction, material treatment, palette per category, visual weight, detail density and padding inside the canvas. Record them in the art bible so every later icon follows them. [Icon systems](references/icon-systems.md)
3. **Design the silhouette first.** Each icon must be recognizable as a filled shape at the smallest size and distinguishable from its neighbors. Detail comes after the shape works.
4. **Pick the production route.** Procedural drawing or vector for flat, exact sets. Blender renders for dimensional sets. A generation tool for exploration or a painterly style, with cleanup and consistency checks. Hand-supplied art from the user. Never copy another game's art. [Icon production](references/icon-production.md)
5. **Process every icon the same way.** Transparent background, consistent canvas and padding, clean edges without fringe, size multiples and a naming scheme. Run the alpha and size checks, then pack atlases with a rectangle manifest.
6. **Review as a family.** Lay all icons side by side on every background at actual size and at the smallest size. Fix outliers by rule, not by one-off polish.
7. **Register and integrate.** Record source, tool, prompt or script, rights and revision for each. Test in the real UI at the display size on a phone.

Rarity must change more than color: add a border, a corner marker or a light treatment so it reads in grayscale and for color-blind players. Do not reproduce protected game or brand artwork.

Completion needs: written family rules, a side-by-side family capture at real and minimum size, alpha and edge checks, an atlas manifest if atlased, registry entries and a note of which production route was used.
