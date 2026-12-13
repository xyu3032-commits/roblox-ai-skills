---
name: roblox-tooling
description: Choose and document Roblox Studio MCP, Rojo, Luau CLI or Blender workflows. Use for connection, source ownership, interchange, version control, or validation and release tooling decisions.
---

# Roblox production tooling

Identify where the editable truth lives for scripts, scene and terrain, assets, and published versions. Preserve the existing workflow when it can deliver the task. A build tool, a Studio connection and a published experience answer different verification questions.

1. Inventory exact versions, connectivity, relevant account scope, and the observable tool output the task requires. Recognize configured tools that fail their handshake and connections that lack the target permission.
2. For Studio-owned objects, use read-only inspection and confirm the selected place, mode and source before editing. For Git-owned code, preserve Rojo ownership and inspect the mapping for paths the sync can control. Assign one writer per path or object. [Studio MCP](../../../integrations/roblox-studio-mcp.md)
3. For source verification, separate style, lint, type analysis and platform-runtime evidence. Run only appropriate, authorized activities and keep logs tied to a revision. [External tools and Git](../../../integrations/external-tools.md)
4. For Blender-owned work, preserve the authoring file and export through a pinned preset. Validate the actual asset class and import result before batching. [Blender workflow](../../../integrations/blender.md)
5. For image, material, mesh, audio or 3D generation, classify each tool as free local, account-bound, paid or unavailable and record it in `CAPABILITIES.md` before use. [Generative tools](../../../integrations/generative-tools.md)
6. For playtest and release decisions, route to `roblox-production-review`. Record tool-dependent gaps and reproducible follow-up instead of simulating evidence.
