# Make Roblox startup survive fragile runtime construction

## Put the first frame in the package

- Bake the critical scene, camera anchors and UI skeleton into the delivered place instead of building all of them from one startup script.

- Keep runtime code to wiring, state changes and optional enhancement when the baked skeleton can already show the intended first frame.

- Read the delivered package back and count the baked scene and UI instances before delivery, then compare that count with the source build.

- Check baked part transforms through their CFrame values and reject a package where many parts collapse to the origin or where Position was written without a matching CFrame.

- Sweep for duplicate baked and runtime copies of the same panel, button or entity, and keep exactly one owner for each visible control.

## Isolate every startup segment

- Split startup into independent segments for camera, UI, world entities, audio and optional effects, so one segment throwing cannot stop the segments after it.

- Guard optional classes, globals and properties before use, and give each guarded feature a plain fallback that still lets the player see and act.

- Validate every class name the startup code constructs against the live engine or a package read-back before delivery.

- Put the camera in its own small segment that runs before decorative work, and verify it reaches the intended subject even when UI construction fails.

- Add a short watchdog that reports which segment failed and forces the basic camera and exit or continue control into a usable state.

## Bound every wait and load

- Replace unbounded waits for children, remotes, assets and loaded state with a named timeout and a visible fallback.

- Place a synchronous procedural or primitive version of every key entity first, then swap in a loaded model only after the load succeeds.

- Keep the fallback visible and usable until the replacement is parented, positioned and checked, so a slow or failed load never leaves a hole in the scene.

- Treat a remote or service that has not answered within its timeout as unavailable for that startup pass, and retry it without blocking the first frame.

- Log the segment name, the wait that timed out and the fallback taken, so the next failure report names the broken segment instead of only a black screen.

## Prove cold start before delivery

- Test from a cold start with no warm cache and watch the first frame, camera subject, main controls and key entities appear in order.

- Inject one failure at a time by disabling an optional global, delaying an asset load and delaying a remote, then confirm the fallback still leaves a usable screen.

- Check the whole family after one startup defect, including sibling panels, other places in the same game and every entity loaded through the same path.

- Report separately what the package read-back proved, what a local run proved and what still needs a real-device cold start.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Search with `muse.skill_search` for the Roblox pitfalls and playtest skills when a startup failure involves publishing, asset loading or Studio testing rather than construction order.

- Ask the user for a cold-start screenshot or short recording when the failure only appears on their device, and name the exact first frame you need to see.
