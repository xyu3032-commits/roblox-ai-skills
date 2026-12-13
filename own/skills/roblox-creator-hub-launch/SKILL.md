---
name: roblox-creator-hub-launch
description: Used when preparing to publish a Roblox experience to Creator Hub or for public launch, covering pre-launch metadata configuration, compliance review, asset authorization, and version release workflows.
---

# Roblox Creator Hub Experience Launch & Release Checklist

This Skill guides AI assistants or developers through public launch preparation, metadata compliance verification, audio asset authorization, and release/maintenance operations on Roblox Creator Hub (create.roblox.com).

## Triggers

- Development of the experience is complete and ready for its first Public Launch from Roblox Studio.
- Store page metadata needs updating (icon, thumbnails, description, age recommendations, social links).
- Audio or third-party assets have been added, requiring troubleshooting for permissions and loading issues.
- An experience release (Publish), server restart (Restart Servers), or version rollback (Rollback) needs to be executed.

## Action Steps

### Step 1: Basic Metadata & Localization

- **Inputs**:
  - Experience title `Title` (max 50 characters).
  - Experience description `Description` (max 1000 characters).
  - Supported language list (e.g., English, Simplified Chinese, Traditional Chinese).
- **Actions**:
  1. Open Creator Hub, go to `Dashboard` -> select target Experience -> `Configure` -> `Basic Settings`.
  2. Fill in `Title` and `Description`.
  3. Go to `Localization` -> `Settings`, add supported target languages, and enable `Auto-Translation`.
- **Output Checkpoints**:
  - `Title` and `Description` are not filtered by system moderation (not turned into `###`) after submission.
  - The description must not directly contain external URLs (such as Discord, QQ group IDs, etc.), which could lead to moderation rejection or takedown risks.

### Step 2: Visual Assets & Thumbnail Optimization

- **Inputs**:
  - App icon `Experience Icon`: Square image, recommended size `512x512 px` (PNG/JPG format).
  - Promotional cover images `Thumbnails`: 16:9 images, recommended size `1920x1080 px`, up to 10 images or 1 promotional video.
- **Actions**:
  1. On the Creator Hub page, go to `Places` -> select the main Place -> `Icon` and `Thumbnails`.
  2. Upload the prepared icon and thumbnail images.
- **Output Checkpoints**:
  - The icon scales properly without severe distortion.
  - Thumbnails should feature iconic Roblox avatars (Blocky / Rthro Characters) interacting with core gameplay scenes. Data shows that click-through rates (CTR) for these thumbnails are significantly higher than pure static environments or non-Roblox style models.

### Step 3: Age Recommendation & Questionnaire

- **Inputs**: Content characteristics of the experience (violence intensity, blood expressions, paid random items, gambling elements, crude language, etc.).
- **Actions**:
  1. Go to Creator Hub -> `Audience` -> `Questionnaire`.
  2. Answer all compliance questions truthfully (the system will automatically generate an age rating based on responses: `All Ages` / `9+` / `13+` / `17+`).
  3. Submit the questionnaire and save the generated `Age Recommendation`.
- **Output Checkpoints**:
  - Experiences that have not completed the questionnaire will be restricted from search and access in certain countries/regions (e.g., regions adhering to IARC standards).
  - If paid gacha/random items are included, the corresponding options must be selected. Refer to the official documentation for `PolicyService.ArePaidRandomItemsRestricted` to ensure code-level compliance.

### Step 4: Server Settings & Device Support

- **Inputs**:
  - Single-server player limit `Max Players` (e.g., 10, 20, 50).
  - Server fill policy `Server Fill` (Roblox Optimizes / Fill Completely).
  - Target device support toggles `Supported Devices` (Computer, Phone, Tablet, Console, VR).
- **Actions**:
  1. Go to `Places` -> select the main Place -> `Access Settings` and `Basic Settings`.
  2. Set `Max Players`. Determine a reasonable capacity limit based on server-side performance testing (Memory/CPU overhead).
  3. Check the supported hardware device types.
- **Output Checkpoints**:
  - If `Console` support (e.g., Xbox/PlayStation) is enabled, ensure all core UI and interactions in the experience are adapted for gamepads via `ContextActionService` or `GuiService.SelectedObject`. Otherwise, the experience risks forced removal during Console platform reviews.

### Step 5: Social Links Configuration

- **Inputs**: Discord invite link, Twitter/X account, YouTube channel, or Roblox Group link.
- **Actions**:
  1. Go to Creator Hub -> `Engagement` -> `Social Links`.
  2. Click `Add Link` and select the appropriate platform type (e.g., `Discord`).
  3. Enter the Title and full URL link, specifying target audience age (typically 13+).
- **Output Checkpoints**:
  - Discord community links must ONLY be added into the designated `Social Links` slots here. It is strictly prohibited to write them directly into the experience Description or in-game signboards; violators will trigger text moderation filters or receive safety warnings.

### Step 6: Audio Asset Authorization Check

- **Inputs**: All audio asset IDs (`rbxassetid://<ID>`) referenced in the experience, especially audio uploaded via Open Cloud API or referenced across different accounts.
- **Actions**:
  1. Log in to Creator Hub -> go to `Development Items` -> `Audio`, and locate the uploaded audio asset.
  2. Open the audio configuration page and check the `Permissions` settings.
  3. Add the target experience's `Universe ID` to the authorization list (Grant Universe Use / Universe Access).
- **Output Checkpoints**:
  - Audio assets uploaded in bulk via Open Cloud API are restricted to the owner by default. You must grant `Universe Use` permission; otherwise, audio will fail to load and throw a permission error when running on the client.

### Step 7: Event Creation

- **Inputs**: Event title, event start and end times (UTC), event banner/thumbnail, and description.
- **Actions**:
  1. Go to Creator Hub -> `Engagement` -> `Events` -> `Create Event`.
  2. Configure event details and link it to the current Experience.
- **Output Checkpoints**:
  - Once published, an event countdown card will display on the experience detail page, where players can click "Notify Me".

### Step 8: Package Save, Publish & Server Restart

- **Inputs**: Project files in Roblox Studio.
- **Actions**:
  1. **Save**: Click `File` -> `Save to Roblox` in Studio (only saves code and assets to cloud history, does not affect the live running version).
  2. **Publish**: After confirming everything is correct, click `File` -> `Publish to Roblox` (packages the current version and sets it as the official live version).
  3. **Restart Servers**: If existing active servers need to immediately apply the newly published code, go to Creator Hub -> `Places` -> menu next to the main Place -> click `Restart All Servers`.
  4. **Make Experience Public**: In Creator Hub -> `Configure` -> `Privacy`, change access permissions from `Private` to `Public`.
- **Output Checkpoints**:
  - Newly joining players and newly spawned servers execute the latest published code.

---

## Common Roblox Pitfalls

1. **Placing Discord Links in Description Triggers Moderation Warning**:
   - Pitfall: Writing Discord group links (e.g., `discord.gg/xyz`) directly in the experience description (`Description`) or title.
   - Impact: Roblox automated text filters will convert them to `###`. Repeated attempts may result in experience moderation or account warnings.
   - Best Practice: Must be added via the `Social Links` module in Creator Hub and restricted to players aged 13 and above.

2. **Open Cloud Uploaded Audio Has No Sound (Access Denied)**:
   - Pitfall: Using an audio ID directly in code after uploading via Open Cloud API without granting Universe permissions manually or via API in Creator Hub.
   - Impact: Audio works for the developer inside Studio, but produces no sound in live client gameplay, throwing `Sound "rbxassetid://..." failed to load: Access denied` in the Developer Console.
   - Best Practice: Explicitly authorize the target Universe (`Universe Use`) in Creator Hub asset permissions prior to launch.

3. **Confusing Save to Roblox with Publish to Roblox**:
   - Pitfall: Clicking `Save to Roblox` in Studio and restarting servers, assuming the live game has been updated.
   - Impact: The live server continues to run the old version code.
   - Best Practice: Clearly distinguish between saving a draft (`Save`) and deploying (`Publish`). Updating live code requires clicking `Publish to Roblox`.

4. **Thumbnail Lacks Iconic Roblox Elements Leading to Low CTR**:
   - Pitfall: Using overly abstract UI renders or text-only promotional images as the primary thumbnail.
   - Impact: Click-through rate (CTR) on the Roblox homepage/search page is extremely low.
   - Best Practice: Feature recognizable blocky avatars (Blocky Characters) performing dynamic actions with vibrant color contrast on the primary thumbnail.

5. **Enabling Console Support Without Gamepad Adaptation**:
   - Pitfall: Enabling `Console` in supported devices without supporting UI gamepad navigation (`GuiService.SelectedObject`) or binding controller inputs.
   - Impact: Receives heavy negative ratings (Dislikes) from players, and in severe cases, platform moderation may suspend Console access due to unplayability.

6. **Version Rollback Causing DataStore Schema Conflicts**:
   - Pitfall: Reverting to a previous Place version in Creator Hub's `Version History` during a critical bug without considering data schema changes.
   - Impact: Legacy code reads DataStore formats written by newer code, causing parsing failures or overwriting/corrupting player save data.
   - Best Practice: Pair code rollbacks with DataStore version compatibility logic (such as version field validation and fallback handling). Refer to official documentation for `DataStoreService`.

---

## Verification Methods

### Test Environment & Devices
- **Test Devices**: PC Roblox Client, Mobile (iOS / Android) Roblox App.
- **Test Accounts**: 1 Developer-permission account, 1 non-permission standard test account (ideally one under-13 and one 13+ account).

### Verification Steps & Acceptance Criteria

#### Scenario 1: Metadata & Social Links Verification
1. Access the experience detail page using a standard test account (Web and Mobile App).
2. Verify that `Title` and `Description` are fully displayed without any `###` filter symbols.
3. Check whether Discord/Twitter icons appear in the `Social Links` slots and navigate properly when clicked.
4. **Acceptance Criteria**: Metadata is complete, social links are in dedicated slot icons, and the description contains no moderation filters.

#### Scenario 2: Audio & Asset Permissions Live Test
1. Launch the experience (join a live server via the client).
2. Press `F12` to open the Developer Console and switch to the `Log` -> `Client` and `Server` tabs.
3. Trigger various background music tracks and sound effects in game.
4. **Acceptance Criteria**: No `Access Denied` or `Failed to Load` errors related to Audio/Assets appear in the console, and sound effects play properly.

#### Scenario 3: Publish & Server Update Verification
1. Modify a code snippet in Studio (e.g., print current version `print("v1.0.1")`).
2. Execute `Publish to Roblox`.
3. Select `Restart All Servers` in Creator Hub.
4. Rejoin the experience via the client.
5. **Acceptance Criteria**: The client console outputs the new version log (`v1.0.1`), old servers are automatically shut down, and new servers are created.

### Troubleshooting

- **Error `Sound failed to load: Access denied`**:
  - Troubleshooting Steps: Copy Audio ID -> Open Creator Hub -> `Development Items` -> `Audio` -> Check permissions list -> Manually add current experience's Universe ID authorization.

- **Discord link displayed as `###`**:
  - Troubleshooting Steps: Check if the Discord URL was written in `Description` or `Title`. Remove the URL from text fields and reconfigure under `Engagement` -> `Social Links`.

- **Players still join old version after update**:
  - Troubleshooting Steps:
    1. Check if only `Save to Roblox` was performed in Studio instead of `Publish to Roblox`.
    2. Check if `Restart All Servers` was clicked in Creator Hub. If players remain in VIP servers, ensure VIP servers are also restarted.
