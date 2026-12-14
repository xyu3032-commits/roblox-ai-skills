---
name: gemini-for-roblox
description: Leverage Google Gemini's million-token context window and multimodal vision in Roblox Studio workflows, covering repo-wide audits, UI deconstruction, and visual asset debugging.
---

## When to Use

Google Gemini (specifically models in the Gemini 1.5 Pro, 1.5 Flash, and Gemini 2.0 series) offers two distinct architectural advantages for Roblox developers: an exceptionally massive context window (ranging from 1 million to over 2 million tokens) and native, high-fidelity multimodal processing. 

Use Gemini when:
- **Auditing Whole Codebases at Once**: You manage a Rojo-based codebase with dozens or hundreds of ModuleScripts, network controllers, and config files. Instead of feeding isolated snippets, you can feed the entire client-server architecture into a single prompt to trace race conditions, memory leaks, and RemoteEvent authorization flaws.
- **Deconstructing UI Screenshots into Luau Hierarchy**: You have screenshots of Figma designs, competitor interfaces, or legacy Roblox GUIs, and need them converted into exact Luau instantiation scripts or declarative UI components (Roact, React-Lua, Fusion) complete with correct `AnchorPoint`, `UDim2` offset/scale math, and layout constraints.
- **Visual Studio Diagnostics**: You need to diagnose rendering, terrain alignment, lighting bugs, or MicroProfiler dumps. You can upload Studio viewport captures, physics wireframe views, or MicroProfiler frame graphs directly into the prompt.
- **Economy and Balance Simulation**: You need to stress-test drop tables, gacha mechanics, progression curves, or simulator upgrade multipliers using extensive CSV/JSON tables alongside your gameplay source code.
- **Mass Localization and String Extraction**: You are localizing your experience across dozens of languages supported by Roblox's `LocalizationService`, requiring contextual understanding of in-game terminology without breaking string replacement tokens (e.g., `{1}`, `{PlayerName}`).

Do **not** rely on Gemini as your primary tool for dense, isolated algorithmic Luau coding where exact zero-shot syntax compliance for bleeding-edge Luau typing is critical; other frontier coding models (such as Claude 3.5 Sonnet) frequently hold an edge in raw, low-context Luau syntax precision. Use Gemini when the problem requires broad situational context, cross-file tracking, or visual-spatial interpretation.

---

## What This AI Is Good At (and Not Good At)

### Where Gemini Excels

1. **Massive Context Consumption (Repo Ingestion)**
   Gemini can ingest your entire codebase: server scripts, client controllers, shared utility libraries, data models, and network packets. It traces data flow across the client-server boundary (e.g., verifying that every single client-side `FireServer` has a corresponding server-side `OnServerEvent` validation check).
2. **Visual Hierarchy Extraction**
   Gemini's vision system understands spatial grouping. It can distinguish between a background container `Frame`, an inner `ScrollingFrame`, dynamic `UIListLayout` elements, and absolute-positioned close buttons, mapping visual padding and alignments directly to Roblox GuiObject properties.
3. **DataStore and Schema Evolution Auditing**
   By ingesting historical DataStore serialization logic, migration scripts, and profile schemas (such as ProfileService or Lapis configurations), Gemini can evaluate whether a new schema modification will corrupt existing player records or violate the 4MB per-key limit in `DataStoreService`.
4. **Document and Changelog Ingestion**
   You can provide Gemini with the entire official Roblox Engine API Reference diff, recent DevForum release notes, and your custom project documentation in one prompt. It will reason across the engine changes without suffering from catastrophic forgetting.
5. **High-Speed Prototyping on Flash Models**
   Gemini 1.5 Flash and 2.0 Flash offer ultra-low latency, making them ideal for integration into local CLI tools, Rojo file-watchers, or custom Studio plugins that automate comment-to-code generation.

### Where Gemini Struggles

1. **Hallucination of Obsolete Roblox APIs**
   Gemini has a strong historical bias toward legacy Lua 5.1 and outdated Roblox patterns. Without explicit system prompt constraints, it may output deprecated APIs such as:
   - `Workspace:FindPartOnRay` instead of `Workspace:Raycast`
   - Global `spawn()` instead of `task.spawn()`
   - `wait()` instead of `task.wait()`
   - `coroutine.resume()` without tracking engine thread safety instead of `task.defer()`
   - Legacy `BodyPosition`, `BodyGyro`, `BodyVelocity` instead of modern `AlignPosition`, `AlignOrientation`, `LinearVelocity`
2. **Strict Luau Typechecking Edge Cases**
   Gemini often writes code that resembles idiomatic Luau but fails under `--!strict` mode. Common failures include incorrect generic function syntax, improper handling of `nil` union types, failure to cast `Instance` down to specific types (e.g., `part :: BasePart`), and misunderstandings of `typeof()` vs `type()`.
3. **Spatial Coordinate Math Without Visual Anchors**
   While Gemini can interpret a screenshot, asking it to calculate complex 3D `CFrame` transformations, procedural matrix math, or inverse kinematics purely from text descriptions can lead to subtle geometric errors (e.g., inverted look vectors, incorrect Euler order).
4. **Context Saturation Laziness**
   When provided with more than 500,000 tokens, Gemini may exhibit "lazy" answers (e.g., writing `-- rest of code here` or summarizing ModuleScripts instead of writing functional Luau) unless firmly instructed to generate complete, production-ready code.

---

## Free Tier and Limits

Google AI Studio provides a generous free tier, making it one of the most accessible environments for indie Roblox developers and small studios. However, the limits, token allowances, and data-logging policies differ radically between tiers.

*Note: Quotas and terms change frequently. Always verify the latest numbers on the official Google AI documentation portal (`ai.google.dev/pricing`) or inside the Google AI Studio console.*

### Free Tier Characteristics (Google AI Studio)

- **Cost**: $0.00.
- **Model Access**: Typically grants access to current production models such as `gemini-1.5-flash`, `gemini-1.5-pro`, and experimental previews (e.g., `gemini-2.0-flash`).
- **Rate Limits**:
  - **RPM (Requests Per Minute)**: Generally capped at 15 RPM for Flash models and 2 to 5 RPM for Pro models.
  - **TPM (Tokens Per Minute)**: Usually capped between 32,000 and 1,000,000 TPM depending on the model and region.
  - **RPD (Requests Per Day)**: Often constrained to approximately 1,500 requests per day for Flash, and significantly lower (e.g., 50 RPD) for high-end Pro models.
- **Data Logging and Privacy**:
  - **Crucial Warning**: On the **Free Tier**, Google logs your input prompts, code, uploaded screenshots, and responses. This data is reviewed by human reviewers and used to train future Google models.
  - **Action**: Never upload proprietary production assets, unreleased game IPs, private API keys (e.g., Open Cloud API keys, Discord webhook URLs), or private player DataStore dumps containing PII to the free tier.

### Paid (Pay-As-You-Go) Tier

- **Cost**: Charged per 1,000 characters or 1 million tokens (split between prompt and completion tokens), with tiered pricing depending on whether the input context exceeds 128k tokens.
- **Limits**: Drastically higher RPM (up to 1,000+ RPM) and TPM (several million tokens per minute).
- **Data Privacy**: Your inputs and outputs are **not** used to train Google models and are not reviewed by humans, making it safe for commercial Roblox development.

---

## Best Roblox Workflows

### 1. Multimodal UI Deconstruction (Design to Luau / Frameworks)

Translating a UI mockup into Roblox's nested GuiObject system can consume hours of manual property adjustments. Gemini can analyze a raw image and write production-grade code.

#### Execution Process:
1. Capture a clean image of your UI mockup (from Figma, Photoshop, or another reference).
2. Set model to **Gemini 1.5 Pro** or **Gemini 2.0 Flash**.
3. Direct the model to generate either:
   - A pure Luau script creating the hierarchy (`Instance.new`), or
   - Declarative UI components using Roact, React-Lua, or Fusion.
4. Demand explicit handling of:
   - `AnchorPoint` (standardizing on `Vector2.new(0.5, 0.5)` for centered elements).
   - Scale vs. Offset: Require scale for responsive positioning and offset for fixed borders/padding.
   - Sizing constraints (`UIAspectRatioConstraint`, `UISizeConstraint`).
   - Clean hierarchy names matching Roblox standards (`Frame`, `CanvasGroup`, `ImageLabel`, `TextLabel`).

```
[UI Screenshot Uploaded]
Prompt: Deconstruct this inventory UI screenshot into a clean, reusable React-Lua component.
Include responsive sizing using scale for containers, offset for borders, and include a UIAspectRatioConstraint.
```

### 2. Whole-Codebase Network & Security Audits

Exploiters frequently manipulate network traffic by calling RemoteEvents with malicious payloads. A single missing type validation or authorization check on the server can break an economy or grant infinite health.

#### Execution Process:
1. Use a tool (such as a shell script, Python script, or Rojo file concatenate tool) to dump all `src/server` and `src/shared` Luau files into a single structured text document.
2. Ingest the entire file into Gemini 1.5 Pro (often 100k–500k tokens).
3. Instruct Gemini to execute an offensive penetration audit:
   - Find every instance of `RemoteEvent.OnServerEvent` and `RemoteFunction.OnServerInvoke`.
   - Trace the first parameter (`player`) and verify that the code never trusts client-sent player identities.
   - Verify server-side sanity checks: distance checks (`(character.PrimaryPart.Position - target.Position).Magnitude < MAX_DIST`), currency checks, inventory state validation, and cooldown/debounce enforcement.
   - Flag any remote where an attacker can pass arbitrary quantities, negative numbers, or invalid enum types.

### 3. DataStore Architecture and Migration Audits

DataStore corruptions can terminate an experience's growth. When upgrading serialization logic (e.g., moving from an array-based inventory to a dictionary with unique UUIDs), edge cases can wipe player inventories.

#### Execution Process:
1. Provide Gemini with:
   - Your legacy profile template and serialization parser.
   - Your proposed new schema.
   - Your migration/reconciliation logic.
2. Prompt Gemini to simulate 10 real-world player states:
   - A brand new player joining for the first time.
   - A player who hasn't logged in for 3 years (missing 5 intermediate migrations).
   - A player whose save data is near the 4,194,304-byte `DataStoreService` limit.
   - A player disconnecting mid-session during an `UpdateAsync` call.
3. Review Gemini's line-by-line audit to locate missing default values, type mismatches during deserialization, or race conditions during rapid joins/leaves.

### 4. MicroProfiler and Performance Optimization

Roblox developers frequently struggle to decode the visual output of the built-in MicroProfiler (`Ctrl + F6`).

#### Execution Process:
1. In Roblox Studio or the desktop client, reproduce a lag spike.
2. Pause the MicroProfiler and zoom into the problematic frame (e.g., where frame time exceeds 16.6ms).
3. Take a high-resolution screenshot of the expanded frame graph showing the colored label bars (e.g., `Perform`, `PreRender`, `Update`, `PhysicsStep`, `WorkerThreads`, `RunService.Stepped`).
4. Upload the screenshot to Gemini.
5. Ask Gemini to identify:
   - Whether the bottleneck is CPU-bound (render thread, physics thread, or Luau script execution) or GPU-bound.
   - The specific engine systems causing the frame overrun.
   - Recommended engine mitigations (e.g., disabling `CanTouch`/`CanQuery` on non-interactive parts, adjusting `StreamingEnabled` target radius, reducing draw calls by packing textures into atlases, moving heavy Raycasting to parallel Luau actors).

### 5. Bulk Localization Pipeline

Roblox experiences reach massive global audiences in Brazil, South Korea, Japan, France, and Germany. Hardcoded strings across hundreds of UI scripts must be localized cleanly.

#### Execution Process:
1. Upload your primary client UI scripts and dialogue ModuleScripts.
2. Provide your game's glossary (character names, fantasy terms, specialized game verbs that should *not* be translated).
3. Instruct Gemini to:
   - Extract all human-readable string literals into a standard Roblox Localization CSV table format (`Key, Source, Context, Example, [LanguageCodes]`).
   - Replace the raw strings in the scripts with `LocalizationService:GetTranslatorForPlayer(player):FormatByKey(key)`.
   - Translate the source strings accurately into 10+ Roblox target languages while preserving placeholder syntax like `{value}` or `{name}`.

---

## Prompt Templates

### Template 1: Multimodal UI Screenshot to Luau Hierarchy

Copy and paste this template into Google AI Studio when providing an image of a UI element.

```markdown
You are an expert Roblox UI/UX engineer specializing in clean, responsive Luau code for production experiences.

Analyze the attached screenshot of the UI design. I need you to translate this interface into a high-performance Luau script that programmatically instantiates this UI hierarchy inside a given parent ScreenGui.

### Technical Constraints:
1. Modern Luau standards: Use `--!strict`, proper Luau typing, and `task.wait()` / `task.spawn()` if animations are needed.
2. Sizing Strategy:
   - Root containers must use Scale for dynamic scaling across Mobile, Tablet, Console, and PC.
   - Use `AnchorPoint = Vector2.new(0.5, 0.5)` for all centered panels and frames.
   - Include a `UIAspectRatioConstraint` on the primary frame to prevent aspect ratio distortion on wide displays.
   - Inner buttons, icons, and text labels must use a clean combination of Scale (proportional positioning) and Offset (padding/borders).
3. Visual Styling:
   - Extract colors from the image and represent them accurately as `Color3.fromRGB(...)`.
   - Add `UICorner`, `UIStroke`, and `UIGradient` objects where visible in the screenshot.
   - Add a `UIPadding` object to containers to keep child items from clipping boundaries.
4. Clean Hierarchy:
   - Name every single GuiObject with descriptive PascalCase names (e.g., `HeaderLabel`, `CloseButton`, `ItemGridContainer`).
   - Organize the layout cleanly: Root -> MainContainer -> ContentFrame / HeaderFrame / FooterFrame.

### Output:
Return a single self-contained Luau ModuleScript with a constructor function `UIComponent.new(parentScreenGui: ScreenGui): GuiObject` that builds, connects basic hover/click effects, and returns the root frame.
```

### Template 2: Whole-Repository RemoteEvent Security Audit

Copy and paste this template along with your concatenated server and shared codebase.

```markdown
You are a senior Roblox security researcher and backend engineer auditing a Rojo-managed production codebase.

Attached below is the complete codebase containing our server scripts, shared network definitions, and controller logic. 

Your objective is to identify any client-to-server vulnerability that could allow an exploiter using an injection client (e.g., executing arbitrary `game:GetService("ReplicatedStorage").Remotes...:FireServer(...)`) to manipulate server state, disrupt game balance, crash the server, or read unauthorized data.

### Auditing Rules:
1. Check every single `OnServerEvent` and `OnServerInvoke` connection.
2. Assume the client sends completely hostile parameters: `nil`, strings where numbers are expected, negative numbers, extremely large floats (e.g., `1e308`), `NaN`, malicious tables, or instances pointing to arbitrary game objects.
3. Validate Authorization:
   - Does the handler verify the firing player has permission to perform this action?
   - Does it verify physical proximity (e.g., checking character magnitude for interaction)?
   - Does it enforce a server-side cooldown/debounce, or can it be spammed 500 times per second to exhaust server memory or CPU?
4. Validate Economy/State:
   - Can a player trade items they do not own?
   - Can purchase quantities be negative to credit currency instead of deducting it?
5. Engine Edge Cases:
   - Does any remote pass client instances directly into `workspace:Destroy()` or parent changes?
   - Can an exploiter pass a table with recursive self-references to cause a stack overflow during deep serialization?

### Output Format:
For every vulnerability found, output:
- **Severity**: [CRITICAL / HIGH / MEDIUM / LOW]
- **File & Line / Remote Name**: [Exact identifier]
- **Exploitation Scenario**: Exactly what payload an exploiter fires.
- **Vulnerable Code Snippet**: The current implementation.
- **Fixed Luau Code**: The secure version incorporating robust parameter validation, strict typeguards, magnitude checks, and rate-limiting.
```

### Template 3: Physics & Part Spatial Bottleneck Diagnostic

Use this template when uploading screenshots of Studio wireframes, Collision Groups visualizer, or dense geometry.

```markdown
You are a Roblox engine optimization specialist focusing on physics replication, streaming, and geometry budgets.

Examine the attached Studio screenshot showing our scene layout / physics visualizer. 

### Context:
Our experience is experiencing physical performance drops on low-end mobile devices and consoles when multiple characters enter this zone.

### Analyze the following:
1. **Collision Geometry**: Identify any visible dense meshes or unoptimized models that likely have `CollisionFidelity` set to `Default` or `PreciseConvexDecomposition` instead of `Box` or `Hull`.
2. **Part Counts & Draw Calls**: Point out clusters of individual small parts that should be grouped, instanced, or converted into single MeshParts with baked texture maps.
3. **Engine Settings Recommendations**:
   - Provide explicit code to set `CanTouch = false`, `CanQuery = false`, and `CanCollide = false` on decorative geometry.
   - Suggest optimal `StreamingEnabled` settings (`StreamingMinRadius`, `StreamingTargetRadius`) for this scene density.
   - Outline an implementation of Roblox's `CollisionGroups` to ensure non-essential decorative physics calculations are disabled between character limbs and ambient clutter.
```

---

## Division of Labor With Other AIs

No single model handles every stage of Roblox development with equal proficiency. The most efficient studios deploy a multi-model pipeline where Gemini's expansive context and vision capabilities complement other specialized frontier models.

| Task Domain | Primary AI | Role / Justification | When to Hand Off to Gemini |
| :--- | :--- | :--- | :--- |
| **Architectural Ingestion & Cross-File Tracing** | **Google Gemini (1.5 Pro / 2.0 Flash)** | Unmatched 1M–2M token context window allows auditing 150+ scripts, network manifests, and data tables simultaneously. | Use Gemini from the start; do not segment your codebase for smaller-window models. |
| **Visual Deconstruction (UI / Viewport / Profiler)** | **Google Gemini** | Native multimodal vision processes raw UI mockups, 3D screenshots, and MicroProfiler timelines cleanly into layout models. | Hand off the visual analysis to Gemini, then copy the generated specs to coding models if deeper typing is needed. |
| **Deep Algorithmic Luau & Metatable Design** | **Anthropic Claude (3.5 Sonnet)** | Superior zero-shot accuracy with strict Luau typing (`--!strict`), generic function constraints, custom vector/quaternion math, and edge-case engine APIs. | Take Gemini's architectural plan or UI component outline and pass it to Claude for final Luau syntax polishing and type-safety hardening. |
| **Complex Logic, State Machines & Mathematics** | **OpenAI (o1 / o3-mini)** | Deep analytical reasoning models excel at complex mathematical proofs, 3D pathfinding algorithms, inverse kinematics, and complex state machine validation. | Use reasoning models to invent complex mechanics (e.g., custom vehicle physics); use Gemini to integrate those mechanics across the entire Rojo repository. |
| **High-Frequency Autocomplete & In-Editor Generation** | **Gemini 1.5 Flash / Local Models** | Extremely low latency and low token costs allow running Flash models directly against file-watchers in VS Code or local Studio plugins. | Use Flash for micro-refactoring, documentation extraction, and auto-generating standard boilerplate. |

### Practical Multi-Model Chain Example:
1. **Gemini 1.5 Pro**: Ingests a 30-page game design document (GDD) alongside a Figma UI screenshot and the current project's shared network directory. It produces the complete component hierarchy blueprint, remote network contracts, and DataStore schema specifications.
2. **Claude 3.5 Sonnet**: Takes Gemini's specification for a single intricate module (e.g., the inventory trading reconciler) and writes strictly-typed, error-free Luau code with zero deprecated APIs.
3. **Gemini 2.0 Flash**: Takes the completed module and runs a rapid regression sweep across all other ModuleScripts in the repository to ensure no broken function signatures or unhandled RemoteEvent payloads exist.

---

## Pitfalls

### 1. Legacy API Hallucination (The "Pre-2020 Roblox" Bias)
Gemini's training data contains a vast amount of legacy Roblox code from outdated tutorials, ancient free models, and old DevForum threads. If not explicitly constrained, it will produce:
- `part.Velocity = Vector3.new(...)` instead of setting `part.AssemblyLinearVelocity`.
- `workspace:FindPartOnRayWithIgnoreList(...)` instead of constructing a `RaycastParams` object and invoking `workspace:Raycast(...)`.
- `Humanoid:LoadAnimation(anim)` instead of `Animator:LoadAnimation(anim)`.
- `table.getn(tbl)` instead of the length operator `#tbl`.

*Mitigation*: Prepend every prompt with a strict rule: *"You are coding for the latest Roblox Luau engine. Do not use deprecated APIs. Use modern task library methods, Assembly velocities, modern Raycasting with RaycastParams, and strict Luau conventions."*

### 2. Luau Type Checking Flaws under `--!strict`
Gemini often outputs Luau types that look syntactically plausible but trigger engine script analysis warnings:
- Attempting to index non-optional properties on union types without runtime type guards.
- Writing `local myTable: table = {}` instead of `local myTable: { [string]: any } = {}` or concrete types.
- Incorrect usage of `export type` across modules without properly importing them via `typeof(require(...))` or module type references.

*Mitigation*: When pasting Gemini code into Studio or VS Code, monitor your Script Analysis window immediately. Run `selene` and `luau-lsp` in your Rojo pipeline to flag type mismatches before committing.

### 3. Context Attention Degradation ("Needle in the Haystack" Failure)
While Gemini can ingest 1,000,000+ tokens, its attention is not perfectly uniform throughout the entire context window. If you paste 80 scripts and hide a small prompt instruction in the dead center (e.g., script 42, line 100), it may overlook that specific constraint.

*Mitigation*: 
- Use the **system instructions** field in Google AI Studio to anchor core rules.
- Place critical task constraints, specific function signatures, and instructions at the **very beginning** and the **very end** of your prompt (primacy and recency effects).
- Format concatenated repositories with explicit markdown delimiters:
  ```markdown
  ### FILE: src/ServerStorage/Services/CombatService.luau
  ```

### 4. Visual Hallucinations on Complex UI Hierarchies
When analyzing UI screenshots, Gemini may misinterpret design subtleties:
- Confusing a 9-slice sliced image border with a standard flat background frame.
- Overlooking transparent overlay buttons placed over visually rich image elements.
- Estimating pixel dimensions incorrectly when dynamic resolutions are involved.

*Mitigation*: Never ask Gemini to guess exact pixel sizes from a screenshot if you have access to the source design. Provide the source canvas resolution (e.g., *"This screenshot is taken from a 1920x1080 canvas"*) and require the output to use relative scale values whenever possible.

---

## Acceptance Checklist

Before merging, deploying, or testing any Gemini-generated Luau code or architecture in Roblox Studio, run through this verification checklist:

- [ ] **No Deprecated APIs**: 
  - Verified no calls to `wait()`, `spawn()`, `delay()`. Replaced with `task.wait()`, `task.spawn()`, `task.defer()`.
  - Verified no usage of `BodyMover` instances (`BodyVelocity`, `BodyPosition`, etc.). Replaced with `Constraint` equivalents (`LinearVelocity`, `AlignPosition`).
  - Verified no usage of `FindPartOnRay`. Replaced with `workspace:Raycast()`.
- [ ] **Thread & Physics Safety**:
  - `AssemblyLinearVelocity` and `AssemblyAngularVelocity` are used instead of `.Velocity` or `.RotVelocity`.
  - Animations are loaded onto the `Animator` object, not directly onto the `Humanoid` or `AnimationController`.
- [ ] **Type Check Verification**:
  - Script passes Luau `--!strict` analysis in Roblox Studio or via `luau-lsp` without red/orange squigglies.
  - No illegal type assertions (`:: any` used as an escape hatch without safety checks).
- [ ] **Remote Security**:
  - Every server-side `OnServerEvent` validates that the first parameter (`player`) matches expectations.
  - Numerical inputs from the client are verified with `typeof(val) == "number"` and checked for `NaN`, infinite values (`math.huge`), and negative ranges where forbidden.
  - Proximity/distance validation is implemented on interactions using character positions.
- [ ] **UI Scaling and Anchoring**:
  - Root frames use `AnchorPoint = Vector2.new(0.5, 0.5)` for centralized responsive positioning.
  - `UIAspectRatioConstraint` is present on fixed-ratio visual elements to prevent squishing on different aspect ratios.
  - No pure-offset absolute sizing used on parent containers intended to adapt across Mobile and PC.
- [ ] **DataStore Safety**:
  - All write operations wrap within `DataStoreService:UpdateAsync` rather than unsafe `SetAsync` calls.
  - Save payloads are checked to guarantee they stay well below the 4MB limit and do not contain cyclic tables or Roblox engine types (`Vector3`, `CFrame`, `Color3`) that cannot be natively serialized to JSON.
- [ ] **Data Privacy Check**:
  - Confirmed that no production player data, production Open Cloud API keys, or proprietary private asset IDs were included in prompts sent to the Google AI Studio free tier.