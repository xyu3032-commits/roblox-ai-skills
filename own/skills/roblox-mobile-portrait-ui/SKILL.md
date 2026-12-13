---
name: roblox-mobile-portrait-ui
description: Use when developing or refactoring portrait mobile interfaces, bottom floating island navigation, notch safe areas, virtual keyboard push-up, screen orientation rotation toggles, or touch scroll lists for Roblox experiences. Used to establish practical portrait single-window layouts and real-device viewport acceptance standards.
---

# Roblox Mobile Portrait UI Adaptation Standard

## Trigger Conditions

This standard must be loaded and executed in any of the following scenarios:

* Adding or refactoring Roblox mobile portrait interfaces (`ViewportSize.Y > ViewportSize.X`) requiring single-window modal management or a bottom floating island navigation bar.
* Needing to handle occlusion from mobile phone notches, rounded corners, top status bars, or bottom gesture bars, as well as screen rotation toggles between portrait and landscape modes.
* Needing to handle virtual keyboard pushing up the interface during input box focus, undersized touch button hitboxes, multilingual/long text truncation, or `ScrollingFrame` scroll overflow.
* Preparing to submit mobile UI changes that require real-device viewport screenshot inspection and regression troubleshooting.

## Action Steps

### 1. Implement Single-Window State Management (Prevent Window Stacking)
* **Input**: Existing `ScreenGui` popups/panels list and trigger events for opening, closing, and switching routes.
* **Action**: Consolidate into a single `ModalController` (or equivalent client-side state machine) maintaining the `ActiveWindow` state; close or suspend the current active window before opening a new full-screen or half-screen panel, mutually excluding the interaction layer between bottom floating island navigation and full-screen popups to avoid multi-window stacking and background misclicks.
* **Output**: A unified single-window dispatch module and interface visibility binding logic.
* **Checkpoint**: When rapidly triggering two popups in sequence or switching bottom navigation tabs, only one target main window exists on screen at a time, with no leftover visual layers or focus loss deadlocks.

### 2. Align Safe Area, Notch, and Viewport Changes
* **Input**: Current `Camera.ViewportSize`, `GuiService:GetGuiInset()`, and screen size change signals (refer to official documentation: `GuiService and safe area insets`).
* **Action**: Listen for viewport size changes on the `ScreenGui` root container and safe area padding layer, dynamically calculating top and bottom safe margins to avoid placing core buttons, titles, or floating island navigation flushed against screen edges, notches, or bottom gesture areas.
* **Output**: Padding calculation logic dynamically updated with viewport and safe area changes.
* **Checkpoint**: On mobile viewports with notches, rounded corners, or gesture bars, the top bar and bottom floating island navigation are fully visible and not occluded by system chrome.

### 3. Build Bottom Floating Island Navigation and Portrait Main Layout Skeleton
* **Input**: Portrait main interface region definitions (top status/title area, middle content area, bottom floating island navigation area).
* **Action**: Adopt a top-to-bottom split structure; keep the bottom floating island navigation in a floating rounded/independent container form with left, right, and bottom safe margins; dynamically adjust the middle content area height to avoid the bottom floating island navigation height and safe areas, preventing content from being occluded by the floating island.
* **Output**: Portrait main interface hierarchy and layout constraint configurations (combining `UIListLayout`, `UIPadding`, `UIAspectRatioConstraint`, etc. as needed).
* **Checkpoint**: When scrolling middle lists or cards to the bottom, the last item is not blocked by the bottom floating island navigation, and the floating island item count and width do not wrap or misalign on narrow screens.

### 4. Handle Screen Orientation Rotation Toggles
* **Input**: Landscape/portrait toggle events or changes in the relationship between `ViewportSize.X` and `ViewportSize.Y`.
* **Action**: Switch or recalculate portrait/landscape layout parameters (such as floating island position, grid column counts, maximum panel aspect ratio) based on the current aspect ratio, clearing residual absolute pixel offsets or out-of-bounds positioning from before rotation.
* **Output**: Rotation-adaptive layout switching logic.
* **Checkpoint**: After rotating from portrait to landscape and back to portrait, layout alignment, anchors, and scroll positions recover normally, with no stretched deformation or off-screen elements.

### 5. Adapt to Virtual Keyboard Push-Up
* **Input**: `TextBox` focus/unfocus state and keyboard height information (refer to official documentation: `Virtual Keyboard and TextBox Avoidance`).
* **Action**: When the input box gains focus, translate or scroll the container holding the target `TextBox` upward into the visible area so that the input box and confirm/submit controls are not covered by the soft keyboard; smoothly restore the original position and scroll state upon unfocusing.
* **Output**: Input box focus avoidance and unfocus reset logic.
* **Checkpoint**: Clicking a `TextBox` in the lower half of the screen to pop up the keyboard leaves the input box and submit button clearly visible and usable for typing, with no residual offset after dismissing the keyboard.

### 6. Calibrate Touch Hitboxes, Text Truncation, and Scroll Containers
* **Input**: All clickable controls, dynamic text nodes, and `ScrollingFrame` list containers.
* **Action**:
  * Touch Hitboxes: Ensure high-frequency click buttons and list rows have sufficient touch target areas. Small visual icons can expand their click range using transparent hitbox containers; keep reasonable spacing between adjacent hitboxes to prevent misclicks.
  * Text Truncation: Enable truncation strategies and limit maximum width for single-line labels; reserve sufficient height or line spacing for multi-line descriptions; prohibit long text from breaking card bounds or pushing buttons out of place.
  * Scroll Containers: Correctly configure `ScrollingFrame` scroll direction and automatic canvas sizing, troubleshooting height calculation anomalies caused by nested layouts.
* **Output**: Compliant touch hitbox structures, text truncation/wrapping settings, and scrollable list configurations.
* **Checkpoint**: Finger taps on edge hitboxes respond reliably; long names/numbers do not overflow containers; when list items exceed one screen, scrolling up and down is smooth and reaches the last item.

### 7. Perform Real-Device Mobile Viewport Screenshot Acceptance
* **Input**: Screenshot sequences of running screens under real devices or simulated real mobile viewports (default state, popup state, keyboard state, rotation state, long text/long list state).
* **Action**: Use real-device mobile viewport screenshots as the sole basis for visual inspection, checking frame-by-frame for occlusion, clipping, overlaps, hitboxes, and scale proportions; strictly prohibit using offline renders or static design mockups in place of real-device viewport inspection.
* **Output**: Real-device viewport inspection logs and issue lists (including screenshot scenario, anomalous behavior, and repair attribution step).
* **Checkpoint**: All required viewport screenshots pass occlusion, window anti-stacking, scale, and interaction checks, with no unclosed high-priority visual defects.

## Roblox Platform Pitfalls

* **Offline rendering misses occlusions**: Offline renders or static screenshots detached from the actual runtime environment cannot fully reflect runtime dynamic safe areas, system overlays, keyboard states, and real-time layout recalculations, making it easy to miss occlusion issues; real-device mobile viewport screenshots must be used as the benchmark.
* **UI oversized is a common real-test pitfall**: Interfaces tuned on desktop screens or under high fixed `Scale`/`UIScale` often experience `UI oversized` issues when placed on mobile portrait screens (overall or local components scale up beyond the viewport, crowd out content areas, turn into giant buttons, or trigger clipping), which frequently fails real-world tests; scale and container dimensions must be re-constrained according to the mobile portrait viewport.
* **Directly opening multiple windows causes window stacking and focus conflict**: Individual UI scripts listening to events and directly setting `Visible = true` easily leads to popups overlapping popups on mobile, or floating island navigation and modal layers responding to touches simultaneously; single-window management must be used to prevent window stacking.
* **Nested scaling and AutomaticCanvasSize linkage anomalies**: Mixing scale modifiers and automatic layouts inside a `ScrollingFrame` or its parents/children can cause calculation errors in `AutomaticCanvasSize`, leading to end items being clipped or unscrollable; this requires actual testing by scrolling to the bottom under a real-device viewport.
* **Residual absolute offsets after orientation rotation**: Reading `ViewportSize` or safe area margins only once at initialization without recalculating after rotation will leave controls floating, occluded against edges, or extending past screen bounds.
* **Keyboard popup covering input box and submit button**: When a bottom or lower-middle `TextBox` lacks keyboard push-up avoidance, the soft keyboard directly covers the input box, preventing players from seeing typed content or tapping the send/confirm button.

## Verification Methods

| Dimension | Details |
| :--- | :--- |
| **Devices** | Real mobile devices (covering mainstream portrait aspect ratios, notch/hole-punch/rounded screens, and bottom gesture bar models; if expanding device coverage, refer to official documentation: `Roblox Mobile Testing Devices and Emulator Support`). |
| **Scenarios** | 1. Portrait landing screen and bottom floating island navigation; 2. Single-window switching (rapidly opening/closing popups and tabs); 3. Notch and bottom gesture area boundaries; 4. `TextBox` focus popping up virtual keyboard; 5. Portrait -> Landscape -> Portrait orientation rotation toggles; 6. Long text/multilingual and long list scrolling to the bottom. |
| **Steps** | 1. Launch the experience into the portrait main interface, capturing screenshots of the landing screen and bottom floating island;<br>2. Click navigation items and popup triggers sequentially, rapidly clicking to test single-window mutual exclusion, capturing screenshots of popup and navigation states;<br>3. Click an input box in the lower-middle area to bring up the keyboard and type long text, capturing screenshots of keyboard pushed-up state and dismissed state;<br>4. Perform screen orientation rotation toggle and rotate back to portrait, capturing screenshots of post-rotation states;<br>5. Scroll to the bottom on list and long text pages and tap each hitbox, capturing screenshots of bottom boundaries and long text;<br>6. Check each screenshot against real-device mobile viewport pass criteria. |
| **Pass Criteria** | 1. All screenshots originate from real-device mobile viewports with no offline rendering substitutes;<br>2. Only one main window is active and displayed at any moment, with no window stacking or background misclicks;<br>3. No `UI oversized` issues causing off-screen elements, giant controls, or severely cramped content areas;<br>4. Notch, status bar, gesture bar, and bottom floating island do not occlude core interactions or the last item in lists;<br>5. Input box and submit control remain visible and usable when keyboard pops up, with no residual layout offset after dismissal;<br>6. Layout recovers completely after orientation rotation toggles, text truncation complies, lists scroll entirely to the bottom, and touch hitboxes register accurately. |
| **Troubleshooting** | - **Window stacking or dual-layer response detected**: Check if single-window management was bypassed by directly modifying `Visible`, or if the overlay mask failed to block input to lower layers.<br>- **UI oversized or off-screen elements detected**: Check scale modifier multipliers, parent container size constraints, and portrait aspect ratio adaptation; resize oversized containers or switch to flexible constraints.<br>- **Notch/floating island occlusion detected**: Verify safe area insets calculations and bottom floating island clearance height, increasing corresponding container margins.<br>- **Keyboard covering input box detected**: Check if `TextBox` focus listener triggered and whether upward translation/scroll offset accounts for keyboard height and safe areas.<br>- **Post-rotation misalignment or list stuck at bottom detected**: Check if rotation events re-trigger layout and safe area refreshes, and inspect `ScrollingFrame` scroll ranges and parent scale nesting. |
