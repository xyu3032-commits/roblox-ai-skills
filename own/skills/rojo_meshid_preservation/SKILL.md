# Preserve MeshIds through a Rojo build

## Verify the build output

- Build the place with the project Rojo project file and keep the raw output file separate from any file you will deliver.

- Read the raw output back and count every MeshPart whose MeshId is empty.

- Count the same MeshParts in the source models that the build was meant to include.

- Compare the two counts before you merge sub places or copy the file anywhere else.

- Treat any shortfall as a stripped build and do not deliver that file.

## Restore stripped meshes from source

- Keep the original model files that hold the correct MeshIds outside the Rojo tree or in a form Rojo does not rebuild.

- When the read back shows empty MeshIds, replace the stripped MeshParts in the raw output with the originals from those source files.

- Use a Lune script or an equivalent file level tool to swap the models in the built place file rather than editing instances at runtime.

- Read the restored file back and count non-empty MeshIds again.

- Require the restored count to equal the source count before you continue.

## Choose the delivery route

- Prefer shipping the restored place file when the game loads its meshes from inside the package.

- Prefer runtime mesh creation only when the platform route you choose is verified for the target place and the asset ownership allows it.

- Do not assume a MeshId can be fixed by a script after the place loads, because MeshPart MeshId is not runtime writable.

- Keep a code-built fallback for any mesh that still fails to load so collision and view blocking stay correct.

## Present the result

- Report the source MeshId count, the raw build count, the restored count and the file you will deliver.

- Name the verification you ran and what remains untested on a real device.

- Stop and report the shortfall instead of delivering the package when the counts do not match.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Keep audited MeshPart templates in the place or in a Rojo model file when a rebuild must keep them, and clone them at build time.

- Test one MeshPart through the full build and read back path before you build a large set, so a stripping problem shows on a small sample.
