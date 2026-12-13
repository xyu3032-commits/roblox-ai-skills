---
name: roblox-building
description: Build props, furniture, doors, stairs, rooms and board-game sets in Roblox Studio from parts using parametric generators, then audit them. Use for primitive-part builds, repeatable generators, detail density and scale-correct assemblies. Not for Blender meshes or terrain.
---

# Roblox building

Use this when the result is made of Studio parts and a script generates it. Use `roblox-modeling` for Blender meshes and UVs, `roblox-level-design` for layout and flow, `roblox-lighting-vfx` for light, and `roblox-materials` for PBR work.

1. Fix the scale first. Measure the project's avatar with `GetExtentsSize()` and derive studs per centimetre. Use the 1/28 default only when nothing else exists, and say it is a convention. [Scale and audit](../roblox-modeling/references/scale-and-audit.md)
2. State the plan in a few lines: object, parameters, detail tier (T1 distant, T2 standard, T3 hero), and any gameplay exaggeration factor.
3. Describe the object as data, not as `Instance.new` calls. A builder is a pure function from parameters to part specs, so its geometry can be unit tested before Studio is touched. Start from the working builders. [Door, stairs, table and spec audit](../../../examples/building/Door.luau)
4. Reject bad parameters by returning `nil` and an error code. Never produce a half object from NaN, zero or impossible sizes.
5. Apply the specs in Studio with the idempotent applier: tagged model, anchored parts, collisions only where they matter, rerun replaces the previous output. [Studio applier](../../../examples/building/studio/Apply.luau)
6. Audit before judging looks: duplicates, default names, degenerate and tiny parts, then three captures (wide, three-quarter, close). [Building contract](references/building-contract.md)
7. For a new object type, add its builder to `examples/building/` with tests in `tests/run.luau` before reporting it as working.

Open the [building contract](references/building-contract.md) for detail tiers per object, form rules, generator rules and the capture protocol. Open [tabletop sets](references/tabletop.md) for chess, okey and card tables, including hidden information and rule tests.

Report evidence by level from [quality gates](../../../quality/gates.md). A builder that passes `luau tests/run.luau` is Function verified for its geometry only. Look, fit and playability stay unverified until captures and a walk-through exist. The Studio applier ran once in Studio 0.749 (2026-12-06) in Edit mode. Opening animation, Play mode and collision behavior were not exercised.
