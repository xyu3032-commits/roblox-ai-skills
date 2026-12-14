---
name: roblox-blender-mcp
description: Produce Roblox-ready assets in Blender, through a connected Blender MCP server when one exists or through reviewed Python scripts otherwise, covering procedural and hard-surface modeling, organic forms, modular kits, props, vehicles, weapons, creatures, UVs, baking, PBR, rigging, animation, collision, pivots, scale validation, LODs, FBX or glTF export and source preservation. Use when an asset needs real Blender craft.
---

# Blender asset production

Use `roblox-modeling` for mesh requirements and topology rules, `roblox-asset-pipeline` for rights, registry and import, `roblox-materials` for PBR use in Studio, `roblox-advanced-animation` for clips and rigs, and `roblox-tooling` for connection setup. [Blender and Roblox interchange](../../../integrations/blender.md) holds the baseline workflow.

1. **Discover the capability.** Check which Blender tools this session can call, read their live schemas, and classify them: inspect-only, scene editing, script execution, render and export. Do not guess tool names. If a server runs arbitrary Python, treat each script as code to review before running, and scope outputs to an approved folder.
2. **Write the asset spec.** Class (scenery, prop, skinned character, vehicle, weapon, modular piece), style from the art bible, silhouette, real or game scale, view distance, triangle and texture budgets, pivot and origin, collision plan and the target importer. Check the current Creator Hub limits. One connected Studio tool reported a 20,000 triangle cap for generated meshes, which is only a hint. [Production reference](references/blender-production.md)
3. **Block out for proportion.** Large forms first, correct scale against an avatar reference, a strong silhouette, and one proportion unit. Reject piles of primitives unless the style calls for them.
4. **Model with intent.** Hard surface gets clean edges, bevels where light should catch and no hidden geometry. Organic work gets edge flow for deformation. Modular kits share a grid and snap dimensions.
5. **Unwrap, bake and shade.** Consistent texel density, margins for mips, baked detail from a high to a low mesh where it pays off and PBR maps that follow Roblox's map set.
6. **Rig and animate when required.** Use a skeleton that matches the target rig, weight and test extreme poses, and keep clips on named actions.
7. **Export and prove it.** Apply transforms, set axes and scale, export FBX or glTF, import one representative asset into Studio, and check scale, orientation, pivot, materials, collision and animation. Only then batch. [Export, validation and source rules](references/blender-to-roblox.md)
8. **Preserve and register.** Keep the `.blend`, scripts and export presets, and add registry rows with provenance and rights.

Never claim a model is Roblox-ready from a Blender screenshot. Report what was created in Blender, what was exported and what was imported and verified, as three separate facts. Without Blender access, deliver the asset spec, a modeling brief and acceptance criteria.

Completion needs: capability record, asset spec, multi-angle renders with wireframe, scale check against an avatar, export record with versions, an import test result or an explicit "not imported" note and preserved source files.
