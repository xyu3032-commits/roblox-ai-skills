---
name: roblox-asset-pipeline
description: Organize and verify Roblox asset sourcing, rights, provenance, import, reimport, package reuse, ownership, moderation, dependencies, and runtime availability. Use for original or licensed meshes, materials, animations, sounds, and managed asset libraries.
---

# Asset pipeline

1. Write a concise asset ticket with design function, source choice, owner, file type, required scale or duration, target contexts, requested permissions and expected checks.
2. Verify the right to use, modify and distribute each asset as planned. Keep evidence of origin and license with the source record. Evaluate third-party models and packages offline or in an isolated review context before trusting their contents.
3. Produce or obtain a source, validate type-specific specs, and retain its editable and exported data. Use the Studio Importer for rigged data and appropriate bulk or Open Cloud workflows only when available and authorized.
4. Record active asset IDs, exact creator or group, permissions for the target experience, moderation state, dependency IDs, tags, and what the imported result preserves.
5. Review import, in-context fit, runtime availability, and fallback separately. Preserve rollback and avoid propagating unchecked package changes.

Read [asset lifecycle and diagnostics](references/asset-lifecycle.md). Use `roblox-modeling` for mesh production, `roblox-materials` for maps, `roblox-audio` for sound integration, and `roblox-security` for code-bearing assets and dependency review. Use `roblox-forgegui` or `roblox-blender-mcp` when those tools produce the asset, record each result in the [asset registry](../../../templates/ASSET_REGISTRY.md) with its stage (planned, produced, imported, verified), and keep the [capability matrix](../../../integrations/capability-matrix.md) as the fallback route.
