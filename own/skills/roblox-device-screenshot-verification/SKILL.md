---
name: roblox-device-screenshot-verification
description: Use when a Roblox project needs to accept scenes, interfaces, or visual rework results through real-device screenshots, to establish reliable screenshot evidence, review images item by item, investigate related defects, and separate code verification from real-device conclusions.
---

# Roblox Real-Device Screenshot Review Workflow

## Trigger Conditions

- After adding or modifying scenes, buildings, interior layouts, interfaces, text, localization, or camera experiences, the actual effect seen by players needs to be confirmed.
- A user reports a black panel, truncated content, reversed language direction, occlusion, disappearing walls, or a new user not having a house.
- Automated tests have passed, but the fix does not yet have real-device screenshot evidence from the corresponding version.
- Offline rendering, Studio preview, device emulation, and real-device results are inconsistent.
- Multiple interfaces or buildings share components, creating a need to prevent only one instance shown in a screenshot from being fixed.
- Before release, the target devices, orientations, languages, and new and existing user paths need to be covered.
- An established fact from this workflow: offline rendering once made walls disappear, so offline images cannot replace real-device evidence.
- An established fact from this workflow: screenshots have exposed black panels, truncation, reversed language direction, and new users without houses.
- An established fact from this workflow: passing all tests does not mean the issue is fixed; visual issues must be reviewed again on a real device.
- The facts above are from existing cases and do not mean that the current build necessarily has the same issue or root cause.

## Procedure

1. **Confirm execution conditions and permissions**
   - Input: project location, target experience, version to verify, device resources, test accounts, and authorization to make changes.
   - Action: Confirm whether the client can be run, original screenshots can be obtained, code and logs can be inspected, and fixes can be submitted.
   - Action: Distinguish the steps this assistant can perform directly from those that require a device operator.
   - Action: Without real-device access, prepare only the test package and capture instructions; do not simulate completion of real-device verification.
   - Output: `execution_scope`, recording executable items, blocked items, and owners.
   - Checkpoint: Do not falsely claim to have launched the client, captured screenshots, read logs, or completed device acceptance.

2. **Define the acceptance targets**
   - Input: defect descriptions, design files, text tables, scene lists, and the project's existing acceptance criteria.
   - Action: Rewrite “looks wrong” as an observable issue, such as button text being clipped or an expected house being missing.
   - Action: Assign an `issue_id` to each item and record the expected image, occurrence conditions, and affected objects.
   - Action: Confirm that acceptance criteria come from the requirements or owner; do not turn personal preferences into product requirements.
   - Output: `acceptance_matrix`, with each item containing `expected`, `scenario_id`, and `evidence_required`.
   - Checkpoint: Mark visual judgments without a design baseline as pending confirmation; do not directly declare them passed.

3. **Establish the evidence directory and naming convention**
   - Input: The current `run_id` and target build identifier.
   - Action: Create `artifacts/device-verification/<run_id>/`.
   - Action: Create the `original/`, `annotated/`, `metrics/`, `logs/`, and `reports/` subdirectories.
   - Action: Use `<scenario_id>__<device_id>__<capture_id>.png` for filenames.
   - Action: Preserve original files; save boxes, enlargements, redacted versions, and collages separately without overwriting the originals.
   - Output: `manifest.json` and a traceable collection of screenshot files.
   - Checkpoint: Every image must correspond to a device, scene, version, account state, and capture time.

4. **Design the device and user-state matrix**
   - Input: The devices, screen orientations, input methods, languages, and account paths actually supported by the project.
   - Action: Cover at least the available mobile and desktop real devices; add tablets, consoles, and other devices within the product's support scope.
   - Action: Select different actual viewport shapes rather than only changing device names.
   - Action: Cover first-time new users, users with existing saves, and states in which issues have occurred.
   - Action: When a target device is unavailable, record `blocked`; use emulator results only as supplementary evidence.
   - Output: `scenario_matrix`, with each row specifying the device, orientation, language, state, path, and expectation.
   - Checkpoint: Success on one device cannot replace success across the entire matrix.

5. **Confirm the actual client version in use**
   - Input: Target build identifier, deployment records, and available version display mechanisms.
   - Action: Verify the client through the project's existing version information; when no mechanism exists, add an authorized debug identifier.
   - Action: Confirm that the target experience and target Place were entered, and record the process of re-entering or connecting to the target test environment.
   - Action: Record the code repository commit, release result, and currently running client separately; do not assume that all three are identical.
   - Output: `build_identity`, `place_context`, and `version_confirmation_method`.
   - Checkpoint: When the running version cannot be confirmed, screenshots are only clues and cannot be used to close the corresponding fix.

6. **Define a trustworthy screenshot specification**
   - Input: Scene type, default play style, project camera baseline, and device information.
   - Action: Use screenshots from the real client, preserving the complete image; do not substitute offline redraws or design composites.
   - Action: For spatial acceptance, use an eye-height camera position from a standing player; do not use a free overhead camera to conceal issues.
   - Action: Use a normal standing view for first-person scenes; supplement third-person scenes with the default play view and label any eye-height auxiliary view.
   - Action: Use normal zoom, based on the project's default or confirmed player baseline; do not temporarily zoom out to fit everything into the image.
   - Action: Record the view mode, position, facing direction, and reproducible scene markers; do not arbitrarily set a universal eye-height value.
   - Action: Capture interfaces at the display scale used during actual play; do not shrink the interface or hide abnormal controls.
   - Output: `capture_spec`, including the eye-height camera position, normal zoom, and real viewport conventions.
   - Checkpoint: Special camera views may serve as supplementary evidence only and cannot replace normal play images.

7. **Record the real viewport and screenshot coordinates**
   - Input: Original device screenshots, window state, and viewport information provided by the client.
   - Action: Record `image_width_px`, `image_height_px`, orientation, and whether the desktop client is windowed or fullscreen.
   - Action: When a screenshot includes a window border or system area, record the client content rectangle as `viewport_rect_px`.
   - Action: Record screenshot pixel dimensions and engine viewport dimensions separately; do not assume they are identical.
   - Action: If the camera viewport must be read in the client, use `Workspace.CurrentCamera.ViewportSize`, after first checking that the current camera exists.
   - Action: Record the basis for mapping screenshot coordinates to viewport coordinates; when the mapping cannot be proven, measure only in screenshot space.
   - Output: `viewport_metadata`, specifying that the image origin is at the top left, with `x` increasing to the right and `y` increasing downward.
   - Checkpoint: Do not treat a preview size scaled by chat software as the actual device viewport.

8. **Capture paths instead of only attractive final images**
   - Input: `scenario_matrix`, `capture_spec`, and test accounts.
   - Action: Execute the steps from entering the experience onward, covering loading, spawning, house assignment, interface opening, and key interactions.
   - Action: For objects that appear asynchronously, record three stages: entry, completed state, and abnormal persistence.
   - Action: Base waiting conditions on project business state; when no clear condition exists, record the actual waiting process instead of waiting indefinitely until the image looks correct.
   - Action: Capture a full image from the normal view for every key scene, with additional detail images for problem areas.
   - Action: Preserve the screenshot from the first appearance of an issue; do not delete earlier failure evidence after later recovery.
   - Output: Original screenshots, `capture_sequence`, and corresponding client or server logs.
   - Checkpoint: Screenshots must prove that the user actually passed through the state rather than showing a manually arranged final state.

9. **Find problems independently before considering implementation explanations**
   - Input: Original screenshots and acceptance expectations; do not use “the code has already been fixed” as the basis for judgment.
   - Action: First check readability, spatial completeness, visual hierarchy, and the presence of core objects at normal viewing scale.
   - Action: Then inspect the original pixels for black panels, truncation, overlap, abnormal empty space, and edge defects.
   - Action: Check language selection, semantic direction, button meaning, text arrangement, and icon direction.
   - Action: Confirm that a new user actually owns or obtains a usable house rather than merely seeing a building in the distance.
   - Action: Record the issues found in each image and the items checked without finding abnormalities.
   - Output: `self_review`, with each entry linked to a `capture_id`, visible facts, and hypotheses requiring verification.
   - Checkpoint: Describe the fact as “the panel appears black in the image”; do not directly claim that a particular rendering property is the root cause.

10. **Check the entire family of related instances**
    - Input: Discovered issues, component directories, scene instances, and their creation paths.
    - Action: Find shared components, templates, styles, localization keys, and creation logic.
    - Action: Enumerate all variants, states, and host pages of the same component; do not search only for visible names.
    - Action: For building issues, also check different orientations, floors, house types, and dynamically generated instances using the same template.
    - Action: For text issues, also check the same language, other text lengths, and corresponding interaction states.
    - Action: Create `family_inventory`, marking each item as affected, unaffected, or unverified.
    - Output: A scope list for related instances and newly added real-device capture scenarios.
    - Checkpoint: Shared fixes require regression coverage of representative instances; uncovered branches must remain visible.

11. **Perform pixel-level measurements**
    - Input: Original screenshots, clearly defined target regions, design baselines, and permitted tolerances.
    - Action: Read coordinates in an image tool; when automated processing is needed, Pillow may be used if installed, and its version must be recorded.
    - Action: Use `[x0, y0, x1, y1)` consistently for rectangles; width is `x1 - x0`, and height is `y1 - y0`.
    - Action: Record the positions of text edges, container edges, interactive control edges, and occluded regions.
    - Action: Calculate margins, overlap areas, and visible width and height; for cross-device comparisons, also record proportions relative to the viewport.
    - Action: When text has already been truncated, do not infer the complete text width from visible pixels alone; supplement it with layout information or a complete reference image.
    - Action: The area and position of a black region may be measured, but a defect cannot be identified from color alone.
    - Output: `metrics.csv`, with fields `capture_id,region_id,metric,value,unit,reference,result`.
    - Checkpoint: Thresholds must come from project acceptance criteria; when no threshold is defined, report the measured value and the item requiring confirmation.

12. **Compare before and after fixes while excluding incomparable evidence**
    - Input: Before and after screenshots and their metadata.
    - Action: Verify the version, device, orientation, position, facing direction, zoom, language, and business state.
    - Action: Use side-by-side images and local enlargements; label the enlargement factor, and do not use enlarged images as a replacement for the originals.
    - Action: Static regions may be pixel-differenced; dynamic characters, animations, shadows, and loading changes must be marked separately.
    - Action: Do not create artificial alignment by stretching screenshots or moving the problem area.
    - Output: `comparison_report`, containing comparable items, incomparable items, and explanations of differences.
    - Checkpoint: “The difference has decreased” does not automatically mean the result is correct; each expectation must still be satisfied.

13. **Separate verified code from pending real-device review**
    - Input: Code differences, automated results, screenshots, measurements, and logs.
    - Action: Establish two independent fields: `code_status` and `device_visual_status`.
    - Action: Use `passed`, `failed`, and `not_run` for code status; describe only checks that were actually run.
    - Action: Use `passed`, `failed`, `pending`, and `blocked` for real-device status, recorded separately by scenario.
    - Action: For example, if the template reference test passes but the new user's house has not yet appeared on a real device, record `passed / pending`.
    - Action: List interaction, persistence, and permission correctness that screenshots cannot prove as separate functional verification items.
    - Output: A two-track verification table, with an evidence path attached to every conclusion.
    - Checkpoint: Do not rewrite “all tests passed” as “the visual issue has been fixed.”

14. **Propose and execute the minimum rework**
    - Input: Confirmed defects, related-instance scope, candidate root causes, and authorization to modify.
    - Action: First verify the root cause using logs, instance state, and a minimal reproduction, then modify the shared source or specific instance.
    - Action: Avoid patching only the coordinates shown in a screenshot; when a device-specific exception is necessary, record its basis and scope of impact.
    - Action: For each fix, save the code difference, run the relevant tests, and obtain new real-device images from the target version.
    - Output: `repair_checklist`, with each item containing one executable rework instruction.
    - Format: `[issue_id] Fix <observable_problem> in <scope>, cover <family>, and reverify using <evidence> from <scenario_id> against <criterion>.`
    - Checkpoint: A rework instruction must include the object, problem, related-instance scope, and verification method; “optimize it” alone is insufficient.

15. **Deliver the conclusion and decide whether to close**
    - Input: All scenario records, the two-track verification table, unresolved items, and the rework checklist.
    - Action: Summarize the scenarios that passed, failed, are pending real-device review, or are blocked this round, and state the missing coverage.
    - Action: Close only defects with complete evidence that meet the standard; keep all other items in explicit states.
    - Action: Deliver the original image index, annotated images, measurement table, log index, version information, and one-line rework checklist.
    - Output: `reports/final.md`, with conclusions ordered as actual results, evidence, unverified scope, and next steps.
    - Checkpoint: The final conclusion must not cover a wider scope than the evidence.

## Roblox Platform Pitfalls

- **Offline rendering is not runtime evidence**: Offline rendering once made walls disappear; verify on a real device first and do not directly delete or rebuild walls based on it.
- **Studio and real devices differ**: The emulator can assist with layout checks but cannot prove actual device presentation, touch input, or performance.
- **Release and runtime versions can be out of sync**: A successful release alone cannot prove that the current client is running the target version.
- **Spatial objects may not be ready yet**: Distinguish between an object not being created, not replicated to the client, streaming not being complete, and the object actually being invisible.
- When streaming behavior or configuration is involved, consult the official documentation: Workspace streaming and instance availability.
- **Black panels have multiple possible causes**: Check the background design, resource loading, layer occlusion, visibility, and rendered content separately.
- When `ViewportFrame` is involved, consult the official documentation: ViewportFrame cameras, lighting, and rendering support.
- **An invisible wall cannot be assigned a cause directly**: Check instance existence, transforms, transparency behavior, occlusion, mesh orientation, and client state separately.
- When mesh rendering details are involved, consult the official documentation: MeshPart double-sided rendering and material behavior.
- **A screenshot does not prove clickability**: A visible button does not prove touch hit detection, focus movement, or input events.
- **Device resolution is not the same as usable interface area**: Record system areas, window borders, and interface padding separately.
- When screen safe areas and GUI padding are involved, consult the official documentation: ScreenGui safe areas and screen insets.
- **Layouts interact with one another**: Check the combination of parent and child container sizes, layout objects, automatic sizing, clipping, and text constraints.
- When specific layout properties are involved, consult the official documentation: GuiObject clipping, AutomaticSize, and UI layout objects.
- **Reversed language direction requires semantic evidence**: A valid right-to-left language must not be judged incorrect solely because its arrangement differs.
- When localization and text direction are involved, consult the official documentation: Roblox localization and right-to-left text support.
- **A new user without a house may indicate a chain issue**: Check initialization, assignment, generation, loading, and entry paths rather than checking only the building template.
- New-user testing must use an authorized test environment or dedicated account; do not clear real player data to create test conditions.
- When save isolation is involved, consult the official documentation: DataStore test environments, access configuration, and data isolation.
- **There are no universal acceptance values**: Eye height, margins, waiting time, and pixel tolerance are determined by the project; do not present them as platform limits.
- For APIs, properties, services, and limit values that cannot be confirmed, consistently write “Consult the official documentation: <topic>” and do not add them to executable code before confirmation.

## Verification Methods

### General Records and Passing Rules

- Fill in `scenario_id`, device model, operating system, client version, build, orientation, language, and account state for every test case.
- Also record execution steps, screenshot path, measured value, expected value, result, and failure investigation notes.
- Visual acceptance requires an original image from the target version, a trustworthy screenshot specification, an item-by-item self-review, and applicable measurement results.
- Code acceptance belongs only in `code_status`; when real-device evidence is insufficient, keep `device_visual_status` as `pending` or `blocked`.
- A static image cannot prove a continuous process; for flashes, recovery, and timing, supplement it with a recording or a sequence of screenshots containing time information.

### Scenario A: First Entry and House Assignment on Mobile

- Device: Target mobile real device, using a product-supported orientation and actual touch input.
- Scenario: Authorized new-user state, completing the first-entry and house-acquisition path.
- Steps: Launch the target version, record loading and spawn states, follow the onboarding, go to house assignment, and attempt normal use.
- Steps: Capture an eye-height entrance image, a full normal-play image, and evidence of house ownership or usable status.
- Passing standard: The house appears as expected by the business rules and is usable; the interface has no blocking occlusion; the screenshots match the account state.
- Failure investigation: Check new-user initialization, assignment results, generation logs, client object state, and the loading process.
- Failure investigation: If the issue recovers only after waiting, preserve the initial failure image and determine whether the waiting experience meets project requirements.

### Scenario B: Mobile Interface Truncation and Safe Areas

- Device: A phone with a relatively narrow viewport from the matrix; use another real device with a different viewport shape for revalidation.
- Scenario: Open the interface with the longest content, the most operations, and any interface with historical truncation.
- Steps: Open the panel at its normal display scale and capture the default state, expanded state, and necessary scrolling states.
- Steps: Measure the edges of text, containers, key buttons, and usable areas, and perform actual touch input.
- Passing standard: Necessary content is complete or has a clearly usable scrolling path; controls are not occluded; margins meet project standards.
- Failure investigation: Check container size, clipping, layout, text changes, safe areas, and other pages using the same component.

### Scenario C: Desktop Eye-Height Scene and Wall Integrity

- Device: Desktop real device, using a window or fullscreen mode with recorded dimensions.
- Scenario: Houses with historical wall issues, along with other orientations and house types using the same template.
- Steps: Walk from a normal spawn or entrance to the specified position, and capture both interior and exterior sides from an eye-height position at normal zoom.
- Steps: Add the default play view and check the relative relationships among walls, doors, windows, and interactive objects.
- Passing standard: Expected walls are fully visible, normal paths have no abnormal visual penetration, and all covered instances match the design.
- Failure investigation: Compare real-device instances with offline images, check generation, loading, transforms, and rendering state, and do not treat an offline missing wall as conclusive.

### Scenario D: Black Panels and Resource State

- Device: The real device where the issue occurs, plus another supported device type for comparison.
- Scenario: Open the page where the black panel appeared and its shared component variants.
- Steps: Capture continuously from the first opening, and perform close and reopen actions and normal page transitions.
- Steps: Record resource state, related logs, and the pixel range of the panel area at the same time.
- Passing standard: Designed content renders correctly; the loading state meets requirements; there are no persistent unexplained black blocks or occlusions.
- Failure investigation: Distinguish a designed black background, loading failure, layer coverage, and internal rendering abnormality, verifying each one instead of guessing.

### Scenario E: Language, Direction, and Semantics

- Device: Target mobile and desktop real devices, following the project's supported language matrix.
- Scenario: Switch languages, covering long text, direction-sensitive operations, and content with historical reversal issues.
- Steps: Compare buttons, titles, prompts, and arrows against the confirmed text table, then perform the corresponding operations.
- Steps: Capture the complete interface after switching; when re-entry is required for the change to take effect, follow the product design and record it.
- Passing standard: Language selection, wording semantics, layout direction, and actual operations are consistent, with no abnormal truncation or reversal.
- Failure investigation: Check localization keys, fallback text, string concatenation, mirroring logic, and state updates after switching languages.

### Scenario F: Related-Instance Regression and Existing-User Protection

- Device: Reuse the problem device and cover supported devices in the matrix that have not yet been accepted.
- Scenario: Users with existing saves, other house types, other pages using the same component, and non-problem languages.
- Steps: Execute each item in `family_inventory`, comparing before and after behavior and screenshots from normal views.
- Steps: Rerun applicable code tests and update code status and real-device status separately.
- Passing standard: The original defect is gone, related instances meet the standard, and existing-user content and flows have not been damaged.
- Failure investigation: Check the scope of the shared modification, state migration, conditional branches, and omitted dynamic instances.

### Final Delivery Checklist

- Original screenshots are complete, the version is traceable, and the eye-height camera position, normal zoom, and real viewport are all recorded.
- The process has first found issues independently and then checked the entire family of related instances; pixel-level measurements contain no fabricated precision or thresholds.
- Verified code and pending real-device review have been clearly separated; test success has not been used as a substitute for visual acceptance.
- Every unresolved issue has a one-line rework item, a revalidation scenario, and an evidence requirement.
- Without real-device evidence, the final conclusion states “pending real-device review” and must not state “fixed.”
