---
name: roblox-image-generation
description: Plan, prompt, generate or edit 2D images for Roblox games, such as concept art, textures, PBR maps, decals, icons, thumbnails, skyboxes, sprite sheets, VFX flipbooks and masks. Detect real generation tools first, follow the art bible and Roblox image specifications, and never present an image as generated when it was not.
---

# Image generation

Use this skill when the deliverable is an image file or an image-driven texture. Use `roblox-art-direction` to judge an existing image or define a style. Use `roblox-materials` to apply maps to surfaces. Use `roblox-ui` for layout that consumes the image.

1. **Fix the destination before the prompt.** Name the asset class, the Roblox consumer (`ImageLabel`, `Decal`, `Texture`, `SurfaceAppearance`, `MaterialVariant`, `Sky`, `ParticleEmitter`, experience icon or thumbnail), final pixel size, alpha needs, tiling and viewing distance. Read [image specifications](references/game-image-specs.md) for the target's constraints.
2. **Check capability before promising output.** Inventory the tools this session can actually call and their cost, using [generative tools](../../../integrations/generative-tools.md). Record one of four routes: Studio MCP generation, an authorized external or local generator, user-supplied images, or a hand-off brief with no generation. Ask before any paid, credit-consuming, account-uploading or API-key-dependent call the user has not approved.
3. **Derive the brief from the art bible.** Pull palette, shape language, lighting philosophy, material vocabulary and forbidden traits from `ART_BIBLE.md` or the art direction brief. If none exists, write a five-line interim brief and mark it provisional. Check `ASSET_REGISTRY.md` for an existing image that already satisfies the need.
4. **Write the prompt with [prompt craft](references/prompt-craft.md).** State function, subject, view, composition, style anchors, lighting, palette, material and explicit exclusions. Use a reference image when the tool supports one and the user has rights to it. Extract principles from references and avoid replicating a recognizable work, character, logo or trademark.
5. **Generate in a planned batch.** Start with the smallest resolution and count that can decide the direction. Change one variable per iteration. Stop after two failed iterations on the same defect and change the approach: reference image, cropping, manual edit or a different asset class.
6. **Post-process and validate in context.** Correct alpha edges, seams, levels, color profile and size. Run `python scripts/check_image.py FILE --kind <icon|thumbnail|texture|ui|skybox-face|flipbook|normal>` from the library checkout, adding `--tileable` or `--grid N` where relevant. It checks format, size, alpha halo risk, wrap seams and normal-map plausibility locally. Then check the image at its in-game size, on the target surface and under scene lighting when a Studio session is available. A file that exists is Authored evidence only.
7. **Register and report.** Record prompt, tool and version, seed if exposed, source images and rights, output path or asset ID, dimensions and status in `ASSET_REGISTRY.md`. Report generated, edited, supplied and still-missing images separately.

## Non-negotiable rules

- Never describe, link or count an image that no tool produced. If no generator is available, deliver prompts, a shot list and acceptance criteria instead.
- Never upload to Roblox, spend credits or call a paid API without explicit approval in this session. Uploads create permanent, moderated assets.
- Generated text inside images is unreliable. Render logos and UI text with real fonts in a layout or editing step.
- Bake no scene lighting or shadows into albedo or ColorMap content that the engine will light again.

## Acceptance criteria

The image reads at its in-game size, follows the art bible, has correct alpha and tiling for its consumer, meets the Roblox specification, carries recorded provenance, and contains no garbled text, anatomy errors or unintended trademarks.
