---
name: ai-ui-from-reference
description: Recreate a reference image as responsive Roblox UI by measuring its layout, translating its visual language, and verifying the result with screenshots. Use this skill when implementing or refining an interface from a screenshot, mockup, or visual example in a real Roblox project.
---

## When to Use

Use this skill when a reference image communicates the desired interface more clearly than a written specification: shop panels, inventory screens, HUDs, settings, quest lists, onboarding, or menus. The goal is a functioning Roblox interface that preserves the reference’s hierarchy, proportions, and style across supported devices.

A reference image describes one visual state at one resolution. It does not specify scrolling, controller navigation, localization, safe areas, loading, or server behavior. Treat those as implementation decisions that need explicit reasoning and verification.

Work within the project’s existing architecture. Inspect its UI components, design tokens, client controllers, asset pipeline, and naming conventions before creating replacements. Reuse established components when they fit the reference.

If information is missing, continue with clearly recorded assumptions whenever the decision is reversible. Ask for clarification when ambiguity affects required behavior, asset rights, or supported platforms. Never claim to have inspected a screenshot, run Studio, or verified a device without access to that evidence.

## Core Principles

- **Measure before generating.** Identify the usable content rectangle, major bounding boxes, spacing rhythm, typography, colors, and visual hierarchy. Separate measured facts from estimates about obscured or ambiguous details.
- **Preserve relationships across sizes.** A panel’s alignment, internal spacing, and reading order usually matter more than reproducing every coordinate from one screenshot. Define what remains fixed, what stretches, what wraps, and what scrolls.
- **Use Scale and Offset deliberately.** `UDim2` combines a fraction of the parent’s size with an additive amount in GUI coordinate units. Scale is useful for proportional placement and flexible dimensions; Offset is useful for padding, icon sizes, row heights, and minimum touch areas. Neither is universally correct.
- **Make safe areas part of the layout contract.** The reference may include a status bar, top bar, or device cutout. Determine whether those pixels belong to the game UI before measuring. Respect Roblox controls and device obstructions.
- **Recreate visual language with authorized materials.** Borrow broad ideas such as spacing, contrast, rounded geometry, and typography hierarchy. Use original or licensed icons, illustrations, textures, and branding. Do not extract another creator’s artwork or imply that AI generation establishes usage rights.
- **Keep presentation separate from authority.** Client UI displays state and sends user intent. The server validates purchases, rewards, inventory changes, and other consequential actions.
- **Verify rendered output.** A plausible instance tree or code review does not establish visual accuracy. Compare screenshots, test interaction, and repeat until the agreed criteria pass.

## Workflow

1. **Inspect the project and establish the target.**

   Read relevant repository instructions and inspect `StarterGui`, the runtime `PlayerGui`, shared UI modules, and any interface framework already in use. Determine whether source files generate instances through Rojo, a declarative framework, or Studio-authored objects. Preserve that source of truth.

   Record the interface’s purpose, supported input methods, opening and closing behavior, and required states. Identify whether it is a persistent HUD, a modal, or a navigable screen. Record whether the camera or character controls should remain active while it is open.

   Establish which reference features must match closely and which may adapt. A shop might require the same purchase hierarchy and card styling while allowing a different number of columns on phones.

   Locate approved assets and fonts. If artwork is unavailable, implement the surrounding interface with original geometric treatments or project-owned imagery, and document the remaining asset dependency. Do not silently substitute an unrelated marketplace asset.

2. **Turn the image into a measurement sheet.**

   Record the image dimensions and the bounds of the actual game content. Exclude browser chrome, editor panels, letterboxing, and device frames. Record any uncertain crop or scaling introduced by the screenshot itself.

   Measure major regions first: backdrop, main panel, header, navigation, content area, primary action, and close control. Then measure repeated elements such as rows, cards, icons, and gaps. Capture approximate text sizes, line heights, corner radii, border widths, and representative colors.

   For a content rectangle with origin `(cx, cy)` and dimensions `(cw, ch)`, normalize a measured point `(x, y)` as `((x - cx) / cw, (y - cy) / ch)`. Normalize widths and heights against `cw` and `ch`. When an element is nested, recalculate its coordinates relative to its immediate parent.

   For example, a centered panel occupying `(288, 135, 864, 630)` inside a usable `1440 × 900` rectangle has normalized size `(0.6, 0.7)`. Its center is `(0.5, 0.5)`, so a centered anchor is a natural implementation.

   Produce a compact table of measurements, inferred rules, and confidence. Do not treat compression artifacts, antialiasing, or uncertain font identification as exact measurements.

3. **Define the responsive layout contract.**

   Specify layout behavior before assigning every property. For each major region, record its anchor, width rule, height rule, minimum usable size, maximum size, overflow behavior, and portrait treatment.

   Choose breakpoints from content needs. For example, switch a two-column shop to one column when the usable width drops below `720` GUI units, or when the usable height drops below `500`. These are starting values to verify, not Roblox requirements. Compact landscape often needs different treatment from tall portrait.

   Define what happens when content cannot fit. Prefer scrolling lists, wrapped text, shorter navigation labels, or a stacked arrangement. Do not keep shrinking the entire interface until text and buttons become unusable.

   Start with primary touch controls around `48 × 48` GUI units and meaningful separation. This is a practical design target; actual physical size depends on the device and scaling. Small decorative icons can sit inside larger buttons.

   Specify supported text expansion, such as labels roughly 30–50% longer than English, and test representative localized strings. Decide which labels may wrap and which must remain on one line.

4. **Create the safe-area and layering structure.**

   Put interactive content in a `ScreenGui` with `ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets` unless the project has an intentional alternative. This keeps content within the region that accounts for Roblox core UI and device safety constraints.

   For an edge-to-edge decorative background, use a separate `ScreenGui` with `ScreenInsets = Enum.ScreenInsets.None`, an appropriate lower `DisplayOrder`, and no interactive controls near obstructed edges. If a background must extend beyond device-safe bounds, inspect `ClipToDeviceSafeArea` as well; removing layout insets alone does not define every clipping behavior.

   Do not combine `IgnoreGuiInset` and `ScreenInsets` casually. They interact, and legacy inset handling can invalidate assumptions about the origin. Standardize one approach and inspect the resulting `AbsolutePosition` and `AbsoluteSize`.

   `GuiService:GetGuiInset()` returns top-left and bottom-right inset vectors. Use it when a custom coordinate calculation requires those values; do not subtract them again from content already positioned inside an inset-respecting root.

   Set `ResetOnSpawn` deliberately. Assign `DisplayOrder`, `ZIndex`, and `ZIndexBehavior` consistently with existing screens. Verify that the modal backdrop, panel, dropdowns, tooltips, and close button stack correctly.

5. **Implement the structural layout before decoration.**

   Use plain fills and visible text to establish geometry. A typical hierarchy is `ScreenGui` → safe content root → panel → header, scrolling body, and action region. Keep persistent actions outside the scrolling body when they must remain visible.

   Use `AnchorPoint = Vector2.new(0.5, 0.5)` with `Position = UDim2.fromScale(0.5, 0.5)` for centered panels. Use offsets for internal gutters and repeated row heights. Prefer `UIListLayout`, `UIGridLayout`, and `UIPadding` over manually positioning repeated children.

   The following LocalScript demonstrates a responsive panel shell inside a `ScreenGui`. It is a geometry foundation; populate it with the project’s actual components:

   ```lua
   local screen = script.Parent
   assert(screen:IsA("ScreenGui"))
   screen.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets

   local root = Instance.new("Frame")
   root.Name = "SafeContent"
   root.Size = UDim2.fromScale(1, 1)
   root.BackgroundTransparency = 1
   root.Parent = screen

   local panel = Instance.new("Frame")
   panel.Name = "Panel"
   panel.AnchorPoint = Vector2.new(0.5, 0.5)
   panel.Position = UDim2.fromScale(0.5, 0.5)
   panel.BackgroundColor3 = Color3.fromRGB(28, 32, 42)
   panel.BorderSizePixel = 0
   panel.Parent = root

   local limit = Instance.new("UISizeConstraint")
   limit.MaxSize = Vector2.new(864, 630)
   limit.Parent = panel

   local function updateLayout()
       local available = root.AbsoluteSize
       local compact = available.X < 720 or available.Y < 500
       panel.Size = if compact
           then UDim2.new(1, -32, 1, -32)
           else UDim2.fromScale(0.6, 0.7)
   end

   root:GetPropertyChangedSignal("AbsoluteSize"):Connect(updateLayout)
   updateLayout()
   ```

   Derive layout from the safe root’s actual size. `CurrentCamera.ViewportSize` is useful for viewport information but does not itself describe the inset-reduced rectangle used by this root. Recompute when the available size changes.

   Use `UIAspectRatioConstraint` for elements whose shape must remain stable, such as square item art. Avoid imposing a desktop panel’s aspect ratio on a portrait layout that needs a different structure.

6. **Resolve content sizing, typography, and scrolling.**

   Define a small typography hierarchy: screen title, section title, body, secondary text, and action labels. Use a supported `FontFace` and verify the chosen font’s availability. Match apparent weight and proportions before chasing an exact font name.

   Prefer explicit `TextSize` with appropriate wrapping for predictable body text. `TextScaled` fits text to a box and can make adjacent labels inconsistent. If fitting is intentional, pair it with `UITextSizeConstraint` and verify both its minimum and maximum size.

   Use `TextService:GetTextBoundsAsync()` with `GetTextBoundsParams` when premeasuring text with a `Font`. It yields, so avoid repeatedly calling it during frame updates. For supported legacy font workflows, `TextService:GetTextSize()` is also available. Inspect rendered `TextBounds` when validating the final result.

   Use `AutomaticSize` where content should determine dimensions, but avoid circular dependencies: a parent cannot reliably derive its height from a child whose height is itself a fraction of that parent.

   For vertically growing lists, use `ScrollingFrame.AutomaticCanvasSize = Enum.AutomaticSize.Y` with a deliberate `CanvasSize` baseline. Ensure layout padding and the final item are actually reachable. Use `UIListLayout.AbsoluteContentSize` when the project manages canvas dimensions explicitly; do not maintain conflicting automatic and manual sizing systems.

   Test empty, one-item, many-item, long-label, loading, and error states. A screenshot containing three short entries does not establish that the list works.

7. **Recreate the style with authorized assets.**

   Convert the reference into reusable tokens for surface colors, accent colors, text colors, spacing, radii, border thickness, and animation timings. Centralize them using the project’s existing theme mechanism.

   Use `UICorner`, `UIStroke`, and `UIGradient` for appropriate shapes, borders, and shading. Corner radii expressed through `UDim` can change with object size; test whether an offset radius better matches the intended appearance. Inspect strokes at runtime because their extent can make a border look larger than the measured frame.

   Roblox does not provide a general CSS box-shadow property. Use an approved shadow image with nine-slice scaling through `ImageLabel.ScaleType = Enum.ScaleType.Slice` and `SliceCenter`, or use restrained layered shapes. Do not invent a shadow API or stack dozens of translucent frames.

   For icons and illustrations, use assets owned by the project or covered by a suitable license. Record provenance. Uploaded assets must also be permitted for the experience; a valid asset ID alone does not guarantee runtime availability.

   Preserve aspect ratios and select `Fit`, `Crop`, or nine-slice behavior intentionally. Never stretch a complete screenshot into the interface. Keep visible labels as actual text so they remain readable, localizable, and interactive.

8. **Implement input and project behavior.**

   Use `GuiButton.Activated` for primary actions so mouse, touch, and gamepad activation share the same handler. Add hover styling as an enhancement; essential information and actions must remain available without hover.

   Set `Selectable` appropriately and verify gamepad navigation. Use explicit selection neighbors when automatic navigation is ambiguous, and assign `GuiService.SelectedObject` when opening a controller-focused menu. Restore sensible selection when closing it.

   Integrate `ContextActionService` only where the project needs contextual actions or control suppression. Release bindings and restore input state when the screen closes. Do not assume that showing a frame automatically blocks movement or every underlying UI interaction.

   Connect consequential actions to existing server APIs. A `RemoteEvent` request should communicate intent, such as an item identifier; the server must validate availability, ownership, currency, permissions, and request frequency. Never accept a client-supplied price or reward as authoritative.

   Avoid per-frame remotes and repeated requests while a button is pending. Return a result that lets the UI display success, rejection, or retry. For Robux purchases, use the appropriate `MarketplaceService` flow; grant developer products through server-side `ProcessReceipt` handling.

9. **Keep persistence, streaming, and AI services outside the layout loop.**

   Reference recreation usually needs no new persistence. If saving preferences, call `DataStoreService` from server code, handle failures, and debounce writes. The documented per-key value ceiling is 4 MB; UI preferences should be far smaller. Request budgets vary, so inspect `GetRequestBudgetForRequestType()` instead of assuming every interaction can write immediately. Choose `UpdateAsync()` when concurrent updates must be reconciled.

   `Workspace.StreamingEnabled` affects streamed world content, not whether the player’s screen UI should exist. Avoid making a menu depend indefinitely on a distant workspace object through `WaitForChild()`. Handle missing or streamed-out targets in world-linked UI, and obtain authoritative inventory or quest data through the project’s data layer.

   AI-assisted implementation can happen entirely outside the running experience. If runtime AI is a real product requirement, use a controlled server-side integration. `HttpService` external requests require HTTP requests to be enabled, have a documented general limit of 500 requests per minute per game server, and need explicit timeouts, failure handling, and application-level throttling. Keep service credentials out of client scripts and replicated containers; use Roblox’s supported secrets facilities or an appropriately secured backend.

   Never make rendering, resizing, or opening a menu depend on a fresh AI response. Cache approved results and show a usable fallback.

10. **Run a measured screenshot verification loop.**

    Start a Studio play session and inspect the runtime `PlayerGui`. Confirm that the interface is generated by the intended source and that no duplicate screen or stale script is affecting the result.

    Capture the implemented interface at the reference’s usable dimensions. Match UI state, content, camera background where relevant, and capture boundaries. Record both the full viewport and the usable root dimensions. For a close comparison, align the content rectangles without stretching either image.

    Compare large geometry first, then typography, spacing, color, and decoration. Use a roughly 50% opacity overlay or an image difference view when available. Antialiasing, font rasterization, and compression produce residual differences, so a raw pixel score alone is not an acceptance test.

    Report deviations concretely: “panel is 18 units too narrow,” “title baseline is 6 units too low,” or “footer overlaps the last row at 800 × 360.” Correct shared tokens or layout rules before adding individual exceptions.

    Repeat capture and comparison after each coherent group of changes. Keep approved screenshots and a short discrepancy log. If screenshot tooling is unavailable, finish static checks and explicitly mark visual verification as pending; provide exact Studio steps for obtaining the missing evidence.

11. **Verify the device matrix, performance, and handoff.**

    Test usable viewport targets around `360 × 800`, `390 × 844`, `800 × 360`, `768 × 1024`, `1024 × 768`, `1280 × 720`, and `1920 × 1080`, adjusted to the project’s supported devices. These are test dimensions, not guarantees about physical device pixels. Use Studio’s Device Emulator for aspect ratios and cutouts, then validate on real target hardware.

    Rotate while the screen is open. Test top-bar visibility, software keyboard interaction, scrolling to the final item, controller focus, repeated opening, respawning, and delayed data. Confirm that important controls remain reachable when the keyboard reduces visible space.

    Profile a representative mobile device. A 60 FPS frame has about `16.7 ms`; 30 FPS has about `33.3 ms` for the entire frame. UI consumes part of that budget alongside rendering and gameplay. Avoid permanent `RenderStepped` layout loops, mass tweening, unnecessary transparency layers, and eager creation of thousands of rows. Virtualize large collections when measurements justify it.

    Treat image memory as a budget: an uncompressed `1024 × 1024` RGBA image is approximately `4 MiB` before mipmaps; actual runtime formats and compression vary. Reuse textures, size artwork for its display role, and use `ContentProvider:PreloadAsync()` selectively rather than blocking startup on every asset.

    Deliver source changes, asset provenance, the measurement sheet, responsive rules, tested screenshots, interaction results, and known deviations. State which checks were performed in Studio, on hardware, or only by inspection.

## Prompt Templates

Copy these prompts into the AI assistant working with the project. Attach the reference image and make the relevant source files available.

```text
Analyze the attached reference image for implementation in this Roblox project. Inspect the existing UI architecture and repository instructions first.

Measure the usable content rectangle, major panels, anchors, spacing, typography, colors, and repeated components. Produce a measurement table that distinguishes observed values from estimates. Explain how each major dimension maps to Scale, Offset, constraints, automatic sizing, or scrolling.

Define portrait and landscape behavior, safe-area handling, touch targets, gamepad navigation, long-text behavior, and loading/error states. Identify artwork that needs an original or licensed replacement. Reuse existing project components and tokens where suitable.

Proceed with reversible implementation using clearly recorded assumptions. Build the structural layout before decorative details. Keep server authority and existing data flows intact. Report any missing information that blocks a required behavior, plus what can still be completed independently.
```

```text
Implement the attached reference as a responsive Roblox interface using this project's source workflow. Match its hierarchy, proportions, spacing, typography, and overall visual language with approved assets.

Use an inset-aware interactive root, intentional Scale and Offset sizing, layout objects for repeated content, and scrolling where content exceeds the available space. Adapt the composition for narrow portrait and short landscape viewports. Keep primary actions readable and reachable.

Use real Roblox APIs and explain any new client/server integration. Never trust client purchase values, store credentials in replicated code, or add a runtime AI dependency just to construct the interface.

Capture the result at the reference dimensions and representative mobile sizes using available tools. Compare aligned screenshots, fix the largest discrepancies, and repeat. Deliver the changes with measurements, verification evidence, asset provenance, and remaining deviations. Clearly distinguish checks actually executed from checks still pending.
```

```text
Review the current Roblox UI against the attached reference and runtime screenshots. Diagnose geometry before decoration.

For each significant discrepancy, give the affected component, measured difference, likely property or layout cause, and proposed correction. Check safe-area origins, parent-relative Scale values, AnchorPoint, constraints, text bounds, canvas sizing, ZIndex, and image scaling.

Apply corrections to shared layout rules where possible. Verify portrait, short landscape, long localized text, empty and populated lists, touch activation, and gamepad selection. Repeat screenshot comparison after the fixes. Do not claim a visual match based only on source inspection or a successful play session.
```

## Pitfalls

- **Copying screenshot coordinates into every `Position`.** Absolute placement preserves one image and breaks as soon as a label wraps or a safe inset changes. Encode relationships using containers and layouts.
- **Treating Scale as a percentage of the screen everywhere.** It is relative to the immediate parent. Nested scale values can unexpectedly compound.
- **Using `UIScale` to solve every device size.** It also scales text and hit areas. Use it for intentional overall scaling, then inspect the resulting control sizes and constraints.
- **Overconstraining a panel.** Fixed minimum sizes, an aspect ratio, automatic sizing, and fractional child dimensions can compete. Remove unnecessary constraints and establish which object owns each dimension.
- **Double-applying top-bar offsets.** An inset-aware `ScreenGui` plus manual inset subtraction shifts content twice. Verify the actual root origin.
- **Letting decoration intercept input.** Large transparent buttons or interactive overlays can cover controls. Inspect hit regions and use noninteractive objects for decoration.
- **Assuming `ClipsDescendants` makes every popover correct.** A dropdown inside a clipped scrolling container may disappear. Place floating layers in an appropriate overlay container and manage coordinates deliberately.
- **Rebuilding the screen on every data update.** This can reset scroll position, focus, and pending state while leaking connections. Update stable components and clean up event connections when screens are destroyed.
- **Trusting Studio assets without runtime checks.** Permissions, moderation, ownership, and loading failures can leave icons blank in a published experience. Verify in the actual experience context.
- **Testing only mouse input and short English labels.** Touch lacks hover, controllers require navigable selection, and translated text changes geometry.
- **Calling a visual match complete while behavior fails.** A convincing purchase button still needs validated requests, pending feedback, rejection handling, and a reachable close path.

## Acceptance Checklist

- [ ] Reference dimensions, content crop, measurements, and uncertain assumptions are recorded.
- [ ] Existing project architecture and source ownership are respected.
- [ ] Scale, Offset, anchors, constraints, and overflow rules have deliberate purposes.
- [ ] Interactive content respects Roblox and device safe areas without duplicate offsets.
- [ ] Portrait, short landscape, tablet, and desktop layouts remain usable.
- [ ] Primary controls have adequate touch areas and no essential hover dependency.
- [ ] Mouse, touch, and gamepad activation and navigation work.
- [ ] Text remains legible with wrapping, localization, and supported font settings.
- [ ] Empty, populated, loading, pending, success, and failure states behave correctly.
- [ ] Scrolling reaches the final item without hiding required actions.
- [ ] Assets are authorized, attributed where required, and accessible in the experience.
- [ ] Consequential actions are validated by the server.
- [ ] Persistence, remote traffic, and external requests stay outside layout updates.
- [ ] Reopening, rotating, respawning, and delayed data do not duplicate or break UI.
- [ ] Mobile performance and image costs were measured or explicitly marked unverified.
- [ ] Aligned screenshots demonstrate the result at the reference size and representative devices.
- [ ] Remaining deviations and unavailable verification are documented accurately.
