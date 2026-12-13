---
name: roblox-skill-showcase-vfx
description: Use when a Roblox project needs an orchestrated skill activation showcase, including a four-phase timeline for charging, burst, hit, and ending, coordination with the camera and UI, skip and interruption handling, and reduced effects for multiple players on screen.
---

# Roblox Skill Showcase Orchestration

## Trigger Conditions

- Trigger when the user requests a skill activation showcase, skill close-up, combat ultimate showcase, or world effect orchestration.
- Trigger when the request involves all four phases: charging, burst, hit, and ending.
- Trigger when the request involves synchronizing camera movement, screen UI, particles, beams, model animations, or sound effects.
- Trigger when the request involves skipping the showcase, interrupting the skill, character death, scene transitions, or multiple players on screen.
- Trigger when the request needs to remain usable on phones, tablets, consoles, or low-performance devices.
- First confirm the project’s existing skill activation, damage resolution, character state, input, and UI management modules.
- Do not directly replace existing combat logic. First integrate the showcase as a separate presentation layer.
- Mark any uncertain Roblox API, property, event, or platform behavior with “Check official documentation: <topic>”.
- Do not guess particle counts, network latency, performance thresholds, texture sizes, frame rates, or instance limits based on experience.
- Plan each showcase phase on the order of approximately 2.6 seconds, and make every phase skippable.
- Follow the same principle as “menu UI appears only in the lobby”: the showcase layer must not obstruct the controls area.
- Names such as `ShowcaseController`, `ShowcaseTimeline`, and `ShowcasePhase` are examples of project identifiers, not built-in Roblox objects.

## Steps

### 1. Read the Existing Project Structure

- Input: Skill name, skill activation entry point, existing animation, sound, effect, UI, and camera control code.
- Action: Search for skill state machine, damage resolution, character death, respawn, teleport, and scene transition logic.
- Action: Confirm which logic runs on the server and which runs on the client.
- Action: Confirm whether the project already has a `RemoteEvent`, local input layer, camera controller, and UI hierarchy manager.
- Output: Create a checklist for integrating the skill showcase.
- Checkpoint: Identify the existing code entry points for skill start, damage application, skill end, and skill cancellation.
- Checkpoint: Identify whether the resources needed for the showcase already exist and who creates and destroys them.
- If the behavior of a Roblox interface cannot be confirmed, record “Check official documentation: corresponding API or property”.

### 2. Define Showcase States and Authoritative Events

- Input: The skill’s actual combat flow and permitted interruption conditions.
- Action: Create a project-level `ShowcaseState` covering at least `Idle`, `Charging`, `Bursting`, `Hit`, `Ending`, `Skipped`, and `Interrupted`.
- Action: Track the actual skill state separately from the showcase state.
- Action: Define damage application, target confirmation, skill cancellation, and character death as authoritative events.
- Output: Produce a showcase state diagram and event table.
- Checkpoint: Skipping the showcase does not deal damage again.
- Checkpoint: The client can end the presentation early but cannot decide damage results accepted by the server.
- Checkpoint: An interruption clearly specifies whether it cancels the entire skill, cancels subsequent effects, or only stops the current camera action.
- If the project has no clear server authority rules, mark “Check official documentation: client-server network boundaries”.

### 3. Create a Four-Phase Timeline

- Input: Target total skill duration, animation length, effect length, sound length, and damage timing.
- Action: Split the showcase into `Charging`, `Bursting`, `Hit`, and `Ending` phases.
- Action: Plan each phase on the order of approximately 2.6 seconds and configure each as an independently skippable time window.
- Action: Record each phase’s start condition, end condition, core actions, permitted inputs, and cleanup actions.
- Output: Create a `ShowcaseTimeline` configuration.
- Checkpoint: Every phase has a clear start time or event trigger condition.
- Checkpoint: Damage application does not depend on the client’s visual frame count.
- Checkpoint: After any phase is skipped, subsequent states can still transition to the correct phase or ending state.
- Checkpoint: The timeline does not depend on a particular effect object remaining present to continue running.
- Do not treat “on the order of approximately 2.6 seconds” as a platform limit; the specific duration is determined by design and test results.

### 4. Write Phase Contracts

- Input: The four-phase timeline and the skill’s actual state.
- Action: Specify `Enter`, `Update`, `Skip`, `Interrupt`, and `Exit` behavior for each phase.
- Action: Specify which objects each phase creates, which objects it modifies, and which objects it restores on exit.
- Action: Specify which events are triggered by the skill system and which presentation elements are triggered by the showcase system.
- Output: Create contracts for all four phases.
- Checkpoint: Every phase can be entered through `Enter` and cleaned up through `Exit`.
- Checkpoint: Calling `Exit` repeatedly does not cause repeated errors or play sound effects more than once.
- Checkpoint: No old camera, UI, particles, or input interception remains when a phase ends.
- Checkpoint: Character death and scene transitions can force cleanup.

### 5. Orchestrate the Charging Phase

- Input: Character actions, charging sound effects, target indicators, preparatory particles, and charging UI.
- Action: Put the character into a charging action and create the necessary world effects.
- Action: Use a unified time source to control the charge ratio, lighting intensity, sound layers, and UI progress.
- Action: Use only light camera follow, offsets, or field-of-view changes; do not block the player’s access to the controls area.
- Action: Allow the player to end the charging presentation with a skip input.
- Output: The player can see that the skill is preparing while the controls area remains usable.
- Checkpoint: The charging phase does not trigger damage early.
- Checkpoint: After skipping, created charging effects can stop immediately or transition into the release.
- Checkpoint: The charging UI does not cover movement, attack, cancel, or core combat controls.
- Checkpoint: Charging resources are cleaned up if the character leaves the valid range, dies, or the skill is canceled.

### 6. Orchestrate the Burst Phase

- Input: Release event, burst animation, burst sound effect, shockwave, beam, or area effect.
- Action: Start the burst phase from the authoritative skill event.
- Action: Synchronize the start of the character animation, world effects, sound effects, and camera action.
- Action: Split camera movement into start, hold, and restore actions to avoid conflicts from continuous camera changes.
- Action: Preserve the player’s access to cancel, move, or use other permitted inputs.
- Output: The player sees a burst with a clear start and end.
- Checkpoint: Burst effects do not remain indefinitely if the client’s frame rate drops.
- Checkpoint: Camera control can return to its pre-skill state after the camera action ends.
- Checkpoint: The burst triggers only once; duplicate presentation events do not duplicate the entire showcase.
- Checkpoint: If the burst phase is skipped, damage and skill state are still handled through the authoritative flow.

### 7. Orchestrate the Hit Phase

- Input: Hit confirmation, hit targets, hit positions, damage feedback, and hit effects.
- Action: Use the server-confirmed hit results as the source of targets and positions.
- Action: Create hit effects at hit positions, combining or reducing the presentation if needed based on the number of targets.
- Action: Display brief hit feedback without obstructing movement, aiming, attacking, canceling, or other controls.
- Action: Use a unified end time for camera impact, screen color changes, and UI prompts.
- Output: Hit feedback matches the actual targets.
- Checkpoint: Hit effects and hit reactions do not play when an attack misses.
- Checkpoint: Multiple targets being hit does not force a full showcase for each target.
- Checkpoint: Presentation can end safely if a target has died, left the scene, or become invisible.
- Checkpoint: The hit phase can be skipped; skipping affects only the remaining presentation.

### 8. Orchestrate the Ending Phase

- Input: Skill end event, character animation end event, and remaining effect objects.
- Action: Reduce or stop particle, beam, sound, and UI intensity.
- Action: Restore camera control, character control prompts, input state, and UI visibility.
- Action: Clean up objects created by this showcase without accidentally deleting objects belonging to the skill system or other players.
- Output: The showcase returns to an idle state, and the player can continue playing.
- Checkpoint: Skipping the ending still performs complete cleanup.
- Checkpoint: Releasing the skill again does not let the previous showcase affect the next one.
- Checkpoint: No camera or UI remains after quitting the game, respawning, teleporting, or changing scenes.
- Checkpoint: All cleanup operations can run even if a phase has not played to completion.

### 9. Design Camera Control

- Input: Camera state before the skill, character position, target position, and camera design.
- Action: Save the camera control ownership, position, orientation, and field-of-view state from before the skill.
- Action: Have a single `ShowcaseCameraController` manage camera changes during the showcase.
- Action: Drive camera paths from phase events; avoid having each effect script modify the camera separately.
- Action: Switch to a safe character or fixed view if the target disappears.
- Action: Call the camera restore process on skip, interruption, death, and scene transition.
- Output: Camera movement is smooth, and normal follow behavior is restored after the showcase.
- Checkpoint: During the showcase, the player can still identify their character and danger areas.
- Checkpoint: The camera does not pass through terrain, get stuck inside the target, or remain at the showcase position.
- Checkpoint: There are clear priority and release rules when multiple skills request camera control at once.
- When specific camera interfaces or camera script behavior need confirmation, mark “Check official documentation: Camera API and CameraType”.

### 10. Design the Showcase UI Layer

- Input: Phase title, skill icon, progress prompt, skip prompt, hit prompt, and status prompt.
- Action: Place showcase UI in a separate `ShowcaseUI` layer.
- Action: Follow the same principle as menu UI appearing only in the lobby: the showcase layer must not obstruct the controls area.
- Action: Check safe areas and control placement on mobile, tablet, console, and desktop.
- Action: Place the skip prompt where it will not cover the movement joystick, attack button, aim button, or cancel button.
- Action: Provide clear show, hide, fade-out, and forced cleanup states.
- Output: Showcase prompts are visible while the player can still perform necessary actions.
- Checkpoint: Showcase UI does not intercept unrelated input through a full-screen transparent layer.
- Checkpoint: When there is no showcase, `ShowcaseUI` does not occupy usable screen space.
- Checkpoint: UI scaling or resolution changes do not move buttons off-screen.
- Checkpoint: The skip prompt does not obscure hit information or core combat prompts.

### 11. Connect World Effects, UI, and Sound Effects

- Input: Four-phase timeline, world effect resources, UI resources, animations, and sound effect resources.
- Action: Assign each presentation resource to a single phase and specify who is responsible for its cleanup.
- Action: Use the same phase events to drive world effects and UI instead of relying on multiple manually estimated delays.
- Action: Record key synchronization points as project events such as `ChargeStart`, `BurstStart`, `HitConfirmed`, and `EndingStart`.
- Action: Define how sound effects start, stop, and wind down after a skip.
- Output: World effects, UI, sound, and animation run on the same timeline.
- Checkpoint: Replaying the same phase does not layer old sound effects or UI.
- Checkpoint: The timeline can continue and complete cleanup if resource loading fails.
- Checkpoint: No single missing resource blocks the skill state machine.
- Checkpoint: Resource loading and network replication follow the project’s existing structure.
- When resource preloading interfaces or behavior need confirmation, mark “Check official documentation: resource preloading and client loading”.

### 12. Implement Skip Handling

- Input: Player skip action, current `ShowcaseState`, and authoritative skill state.
- Action: Define a unified `RequestSkip` entry point for handling skips in every phase.
- Action: Record the source of the skip request and the current phase to prevent duplicate handling of multiple inputs.
- Action: Immediately end skippable visual actions and execute the current phase’s `Skip` and `Exit`.
- Action: Decide whether to enter the next phase, go directly to the ending, or wait for a server event based on the skill state.
- Action: Preserve already confirmed damage results; do not roll back combat state because of a skip.
- Output: The player can quickly resume normal control.
- Checkpoint: One key press produces only one skip result.
- Checkpoint: No particles, sound effects, UI, or camera control remain after skipping.
- Checkpoint: Skipping does not request the skill again, send damage again, or create effects again.
- Checkpoint: Every showcase phase is skippable, meeting the requirement that “each phase is on the order of approximately 2.6 seconds and must be skippable”.
- If skipping requires a specific input service or input priority, mark “Check official documentation: input binding and input priority”.

### 13. Implement Interruption Handling

- Input: Death, hit stun, skill cancellation, teleport, scene change, loss of target, or server rejection.
- Action: Call `InterruptShowcase(reason)` through a unified entry point.
- Action: Stop the current phase’s animation, camera, sound, UI, and world effects.
- Action: Decide whether to cancel the skill, preserve damage already applied, or enter the ending according to the skill rules.
- Action: Clean up connections, timers, and temporary objects created by the showcase.
- Output: The showcase immediately enters a safe ending state.
- Checkpoint: The interruption reason can be recorded and used to reproduce issues.
- Checkpoint: An interruption in any phase does not leave the UI semi-transparent or the camera fixed.
- Checkpoint: Asynchronous callbacks from an old showcase do not change the state of the next skill.
- Checkpoint: No references to the old character remain after the character respawns.
- When the behavior of asynchronous connections, animation end events, or callbacks after object destruction needs confirmation, mark “Check official documentation: event connection lifecycle”.

### 14. Design Reduced Effects for Multiple Players on Screen

- Input: Number of players on screen, number of skills released simultaneously, device performance tier, and network state.
- Action: Define three presentation tiers for each player’s showcase: full, reduced, and minimum.
- Action: Prioritize the local character, direct hit feedback, and critical danger indicators.
- Action: Reduce camera movement, UI, sound layers, and world effect complexity first for distant or non-critical players.
- Action: Combine nearby area effects into fewer visual events; determine specific combination rules through project testing.
- Action: Do not use unverified fixed counts as “safe limits”.
- Output: Showcases on screen still communicate that a skill occurred, whether it hit, and where the danger area is.
- Checkpoint: Other players’ full-screen effects do not obscure the player’s own skill response.
- Checkpoint: Distant players do not take control of the local camera.
- Checkpoint: The skill start, hit result, and ending state are preserved after reducing effects.
- Checkpoint: Switching effect tiers does not replay effects or leave old resources behind.
- When specific device performance, particle, lighting, or instance limits need confirmation, mark “Check official documentation: performance and rendering limits for the target platform”.

### 15. Clarify Client and Server Responsibilities

- Input: Existing network events and skill resolution flow.
- Action: The server is responsible for whether the skill succeeds, whether a target is hit, damage results, and interruption rules.
- Action: The client is responsible for local camera, UI, animation presentation, world effects, and visual cleanup after a skip.
- Action: The server sends necessary phase events and result data to relevant clients.
- Action: When the client receives duplicate events, deduplicate them using the skill instance identifier and phase state.
- Output: Network latency does not allow the client to fabricate skill results.
- Checkpoint: The server skill flow has a clear result if the client disconnects or resources have not loaded.
- Checkpoint: The same skill instance does not create two complete showcases because of network retries.
- Checkpoint: The client does not treat a local skip as a server cancellation.
- When specific network replication, event frequency, or reliability semantics need confirmation, mark “Check official documentation: RemoteEvent network communication”.

### 16. Manage Resource and Object Lifecycles

- Input: Models, attachments, particles, sound effects, animations, UI, and event connections created by the showcase.
- Action: Create a unique `ShowcaseInstanceId` for each showcase.
- Action: Register all temporary objects in the current showcase context.
- Action: Call the same cleanup function on the `Skip`, `Interrupt`, and `Ending` paths, as well as on character destruction and scene transition.
- Action: Before cleanup, confirm that the object still belongs to the current showcase context.
- Output: Temporary objects have a traceable lifecycle and can be cleaned up in batches.
- Checkpoint: The number of old objects does not keep growing after repeated skill releases.
- Checkpoint: Old event connections do not continue to trigger during new skills.
- Checkpoint: Destroying the target or character does not lead to access of invalid objects.
- Checkpoint: If cleanup fails, the object type and associated phase can be recorded.

### 17. Add Configuration and Debug Information

- Input: Phase duration, camera parameters, UI parameters, effect tier, and skip settings.
- Action: Put adjustable parameters in project configuration instead of scattering temporary constants across multiple scripts.
- Action: For each showcase, record `ShowcaseInstanceId`, current phase, start time, skip status, and interruption reason.
- Action: Provide phase markers, hit point markers, and cleanup logs for development environments only.
- Action: Allow debug display to be disabled independently; do not expose development text in the player UI.
- Output: Designers and programmers can find timeline discrepancies.
- Checkpoint: Logs can answer “which phase, which instance, and which event led to the issue”.
- Checkpoint: Disabling debug mode does not change showcase behavior.
- Checkpoint: Configuration changes do not bypass server skill rules.
- When development environment markers or debug output methods need confirmation, mark “Check official documentation: Studio debugging tools”.

## Roblox Platform Pitfalls

- Do not assume the client can reliably decide damage, hits, skill cancellation, or target state.
- Do not let the client skip a showcase and directly initiate combat results that have not been confirmed by the server.
- Do not let multiple local scripts modify the same camera object at the same time.
- Do not put camera restoration only in a phase’s normal end path and omit skip and interruption paths.
- Do not use a full-screen transparent UI as a simple showcase container, because it may intercept movement, attack, or cancel input.
- Do not place core control buttons underneath the showcase layer and then rely on transparency to determine whether they can be clicked.
- Do not assume all devices have the same screen aspect ratio, input methods, field of view, and safe areas.
- Do not use fixed PC keyboard input instead of the project’s input abstraction layer for mobile, console, and touch.
- Do not assume animation, sound, or effect resources have finished loading when an event arrives.
- Do not let resource loading failures block the server skill state or leave the skill permanently charging.
- Do not use client frame rate as a phase end condition.
- Do not piece together the timeline with multiple independent delayed callbacks without providing a unified cancellation mechanism.
- Do not directly capture characters, targets, or UI objects in callbacks if they might be destroyed.
- Do not assume all event connections will automatically stop as expected by the project when an object is destroyed.
- Do not copy complete effects to every player without considering the on-screen presentation tier.
- Do not let another player’s skill take control of the local player’s camera.
- Do not unconditionally play a full camera showcase, full-screen UI, and high-intensity sound effect for every hit target.
- Do not write untested particle counts, lighting parameters, sound counts, or instance counts as platform limits.
- Do not treat network arrival order as phase order; use skill instances and phase state for deduplication.
- Do not write specific `RemoteEvent` reliability, ordering, or frequency behavior into the design based on memory.
- When `RemoteEvent` network semantics need confirmation, mark “Check official documentation: RemoteEvent behavior”.
- When `AnimationTrack` end, stop, or replay behavior needs confirmation, mark “Check official documentation: AnimationTrack lifecycle”.
- When `ParticleEmitter` emission, cleanup, or replication behavior needs confirmation, mark “Check official documentation: ParticleEmitter behavior”.
- When camera properties, field of view, or control methods need confirmation, mark “Check official documentation: Camera properties and camera control”.
- When UI input interception or safe area behavior needs confirmation, mark “Check official documentation: GuiObject input and safe areas”.

## Verification Methods

### Verification Preparation

- Device scenarios: Desktop, touch devices, console input devices, or equivalent test environments supported by the project.
- Device scenarios: Low-performance devices or the minimum supported devices defined by the project.
- Device scenarios: Single-player isolated scene, multiple players on screen, network latency, and frequent character movement.
- Preparation: Enable development debug logs and record `ShowcaseInstanceId`, phase, skip, and interruption reason.
- Preparation: Prepare one target that can be hit, one that cannot be hit, one target that dies, and one target that leaves.
- Preparation: Prepare test entry points that can trigger character death, respawn, teleport, scene change, and skill cancellation.

### Verification 1: Four-Phase Timeline

- Step: Trigger the skill and observe whether it enters `Charging`, `Bursting`, `Hit`, and `Ending` in order.
- Step: Record the start, end, and core event times for all four phases.
- Step: Trigger the skill repeatedly and compare phase order and hit timing.
- Pass criteria: The order of the four phases is stable; each is designed to last on the order of approximately 2.6 seconds and can be skipped.
- Pass criteria: The hit event matches the visual hit point, and client frame rate does not change the damage result.
- Troubleshooting: Check whether phase entry points are called more than once and whether asynchronous callbacks still reference the previous showcase.

### Verification 2: Skip Paths

- Step: Skip separately during charging, burst, hit, and ending.
- Step: Skip twice in rapid succession.
- Step: Immediately move, attack, cancel, or use another permitted skill after skipping.
- Pass criteria: Every phase can exit, the controls area remains usable, and the camera and UI return to normal.
- Pass criteria: One skip ends the visual flow only once and does not deal damage again or trigger the skill again.
- Troubleshooting: Check whether `RequestSkip` is called by multiple input layers at once and whether the cleanup function is idempotent.

### Verification 3: Interruption Paths

- Step: In each of the four phases, trigger death, hit stun, skill cancellation, teleport, and scene change.
- Step: Immediately respawn or return to the combat scene after an interruption, then release the same skill again.
- Pass criteria: The old showcase stops; its camera, UI, sound, particles, and event connections do not affect the new showcase.
- Pass criteria: The skill state matches the server result, and confirmed combat results are not resolved again because of a visual interruption.
- Troubleshooting: Check whether `InterruptShowcase(reason)` covers every phase and whether callbacks reference a destroyed character.

### Verification 4: UI and Controls Area

- Step: Display the showcase UI on a touch device and try to move, attack, aim, and cancel.
- Step: Repeat the actions on desktop and console input devices.
- Step: Change the resolution, window aspect ratio, and UI scaling settings.
- Pass criteria: The showcase layer does not obstruct necessary controls, and the skip prompt is clear without capturing unrelated input.
- Pass criteria: `ShowcaseUI` does not remain when no showcase is active or change normal control layout outside the lobby.
- Troubleshooting: Check the UI hierarchy, visibility state, input capture properties, and safe area adaptation.

### Verification 5: Camera Restoration

- Step: Observe the camera after normal completion, skipping, interruption, death, and scene change.
- Step: Observe the camera when the target moves, disappears, or becomes invisible.
- Step: Trigger two skill showcases that are allowed to run at the same time.
- Pass criteria: The camera does not remain locked, clip through objects, or follow a destroyed target.
- Pass criteria: After the showcase, the camera control from before the skill is restored, and multiple camera requests follow the project’s priority rules.
- Troubleshooting: Check whether camera control has a single owner and whether restoration covers abnormal exit paths.

### Verification 6: Hit and Network Consistency

- Step: Trigger hit and miss skills on both stable and high-latency networks.
- Step: Make the target move, die, or leave the valid range before the burst.
- Step: Receive phase events for the same skill instance repeatedly.
- Pass criteria: The hit object shown by the client matches the server-confirmed result.
- Pass criteria: Duplicate events do not duplicate damage, camera actions, UI, or complete effects.
- Troubleshooting: Check the skill instance identifier, phase deduplication, server event source, and client state machine.

### Verification 7: Reduced Effects for Multiple Players on Screen

- Step: Have multiple players release skills at the same time and gradually increase the number of showcases on screen.
- Step: Observe the local skill, nearby skills, distant skills, and non-critical player skills.
- Step: Switch between full, reduced, and minimum presentation tiers.
- Pass criteria: The local skill and critical danger indicators are clear, and distant showcases can be reduced in intensity.
- Pass criteria: Reducing effects does not change hit results, skill state, skip capability, or ending cleanup.
- Pass criteria: Only local rules control the camera; showcases by other players do not take it over.
- Troubleshooting: Check presentation tier selection, resource registration, effect combination, and handling of distant player events.

### Verification 8: Resource Cleanup

- Step: Release skills repeatedly, skip repeatedly, interrupt repeatedly, then run the full showcase again.
- Step: Check temporary objects, UI, sound, animation, and event connections after each phase ends.
- Step: Check again after respawning, teleporting, and changing scenes.
- Pass criteria: Old showcase objects do not keep accumulating, and old callbacks do not change the new showcase.
- Pass criteria: Cleanup paths cover normal completion, skipping, interruption, and unexpected destruction.
- Troubleshooting: Use `ShowcaseInstanceId` to find objects that were not cleaned up and confirm that each object has a creation phase and cleanup responsibility.

### Verification 9: Minimum Supported Device

- Step: Run the full skill showcase on the project’s minimum supported device.
- Step: Repeat testing with multiple players on screen and frequent skill releases.
- Step: Enable the minimum presentation tier and test both full playback and skipping.
- Pass criteria: The skill can still enter and exit all four states, and the core controls area remains usable.
- Pass criteria: Reduced effects do not leave semi-transparent UI, a fixed camera, or sound that has not stopped.
- Troubleshooting: Record the actual resources, phases, and device behavior; do not directly apply unverified Roblox limits.
- If platform-specific limits or recommended values are needed, mark “Check official documentation: performance and resource limits for the target platform”.
