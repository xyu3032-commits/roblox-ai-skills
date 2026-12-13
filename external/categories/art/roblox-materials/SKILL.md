---
name: roblox-materials
description: Author and troubleshoot Roblox PBR materials, SurfaceAppearance maps, MaterialVariant tiling, UV texture density, weathering, and texture budgets. Use when appearance depends on physically coherent surface response or material reuse.
---

# Materials and textures

Choose built-in materials for widely reused surfaces that already match the brief, `MaterialVariant` for custom tiled surfaces and material behavior, and `SurfaceAppearance` for UV-authored appearance on a `MeshPart`. Use separate geometry for features that change the silhouette or collision. Confirm material changes with gameplay when they affect physical behavior or audio classification.

1. Record material type, physical scale, UV ownership, nearest view, expected lighting and weathering story.
2. Author base color, OpenGL tangent-space normal, roughness and metalness. Put texture information in the proper channel and verify each map under neutral light before grading.
3. Select unique UVs, a shared trim sheet, or tiled material according to reuse, close-up detail and texture streaming cost. Compare texture scale to adjacent surfaces using a known dimension.
4. Check seams, alpha behavior, specular silhouette and texture resolution in representative Roblox views at minimum and target graphics settings. Diagnose one channel at a time.
5. Record source files, texture versions, approved camera range, usage rights and before/after captures when evidence exists.

Read [PBR authoring and diagnostics](references/pbr-operations.md). Use `roblox-modeling` for geometry and UV changes, `roblox-lighting-vfx` for scene lighting, and `roblox-asset-pipeline` for ingestion and permissions.
