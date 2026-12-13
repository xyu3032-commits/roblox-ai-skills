---
name: roblox-modeling
description: Plan and produce Roblox-ready 3D meshes. Use for props, architecture, modular kits, characters, creatures, vehicles, topology, UVs, collision proxies, rigging and skinning preparation, mesh optimization, and Blender-to-Studio export checks.
---

# 3D modeling

1. Identify the camera envelope, required silhouette, contact and animation poses, physical footprint, asset reuse, and device constraints. Document the reference scale, stud dimensions, orientation, functional pivots, textures and collision.
2. Use primitives for greyboxes, stable simple shapes and collision proxies. Use modeled meshes for convincing contours, materials requiring unique UVs, tight moving joints, and forms with close inspection. Keep separable moving pieces independent where required.
3. Build the silhouette and proportions, then establish geometry, normals, UVs and density. Preserve deforming loops, bake detail that does not change the profile, and check exported triangles, mesh splits and exaggeration under the game camera.
4. Choose the import format and asset-type requirements. Generate a verified size and orientation reference before batch export. Check imported pivots, attachments, skeleton, surface maps and deliberately chosen collision.
5. Hand off the editable source, versioned export, inspection views and import settings. Distinguish source validation, import validation and in-context visual or physics evidence.

Read [mesh production and handoff](references/mesh-production.md). Read [scale and audit](references/scale-and-audit.md) when building from primitives or kits, or when scale looks wrong. Use `roblox-asset-pipeline` for rights, inventory and import ownership, `roblox-materials` for maps, `roblox-characters-animation` for runtime playback, and `roblox-physics` for interaction behavior.
