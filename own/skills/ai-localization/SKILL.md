---
name: ai-localization
description: Extract, translate, and audit in-game strings at scale for Roblox experiences while preserving tokens, protecting game lore, and preventing UI clipping.
---

## When to Use

Use this skill when you need to take a Roblox experience from a single language (typically English) to global distribution, or when managing ongoing live-ops content updates across multiple locales. 

Apply this skill specifically when:
- Preparing an experience for high-growth non-English Roblox markets (particularly Brazil `pt-br`, Latin America `es-es`/`es-419`, Germany `de-de`, France `fr-fr`, Japan `ja-jp`, Korea `ko-kr`, and the Philippines `fil-ph`).
- Migrating hardcoded Lua string literals, notification texts, and static GUI properties into structured Roblox `LocalizationTable` objects.
- Replacing lossy Studio automatic translations with high-context, tone-consistent LLM-generated translations that preserve game lore, idioms, and grammar.
- Setting up automated localization pipelines via Git/Rojo and Roblox Open Cloud APIs.
- Auditing user interfaces for text overflow, broken RichText tags, missing format arguments, and font fallback corruption before rolling out a live release.

Do not use this skill for translating live user-to-user chat; runtime chat is handled directly by Roblox's internal `TextChatService` and filtering pipeline.

---

## Core Principles

### 1. Invariant Key Architecture
Never translate hardcoded UI strings in-place or use the raw English text as an unstable look-up key when dynamic code references it. Decouple logic from presentation. 
- Use namespaced, hierarchical keys: `UI.Inventory.Button.Equip`, `Dialogue.NPC_Blacksmith.Line_001`, `System.Error.DataSaveFailure`.
- Dynamic game logic must only pass keys and parameter tables over `RemoteEvent` instances or local controllers, never pre-rendered translated strings.

### 2. Client-Side Resolution Only
Roblox servers are region-agnostic and frequently host players from four continents in the exact same instance. Translating strings on the server and replicating the translated text over the network breaks localization for everyone except the first player who caused the string to generate.
- Always replicate the invariant `Key` and dynamic arguments (`Tokens`) to the client.
- Resolve the translation on the client using `LocalizationService:GetTranslatorForPlayer(Players.LocalPlayer)` or `LocalizationService:GetTranslatorForLocaleAsync(localeCode)`.

### 3. Strict Token and Tag Immutability
Translators (human and AI alike) routinely mutate technical parameters, converting `{1}` into `(1)`, `{player}` into `{jugador}`, or corrupting RichText tags like `<font color="#FF5500">` into `< font color = "#FF5500" >`.
- Dynamic tokens must follow strict templating syntax (e.g., `{count}`, `{player_name}`).
- RichText elements must be shielded or validated by automated linting before being committed to a `LocalizationTable`.

### 4. Expansion-Aware UI Design
Different languages expand significantly relative to English:
- German, French, Spanish, and Russian expand by **20% to 40%** in length.
- East Asian languages (Japanese, Korean, Simplified/Traditional Chinese) condense horizontally by **20% to 50%**, but require greater line height to prevent character stroke clipping.
- Never use fixed-size containers with fixed-size fonts without text-wrapping configurations or dynamic sizing rules (`AutomaticSize`).
- Over-reliance on `TextScaled` is an anti-pattern: in German, a 35-character sentence inside a fixed-width button shrinks the text to an unreadable 5-pixel micro-font on mobile screens.

### 5. Never Localize DataStore Payloads
Never store localized text in `DataStoreService`. Store the non-localized identifier, item ID, or localization key. If a player changes their system language or if a translation is corrected in a future patch, any localized text saved into a DataStore becomes permanently frozen in the wrong language for that user.

---

## Workflow

### Step 1: Source String Extraction Pipeline

Strings enter a Roblox game through two primary pathways: static GUI objects placed in `StarterGui` (or `Workspace` SurfaceGuis/BillboardGuis) and dynamic strings embedded inside client/server Luau scripts.

#### A. Static GUI Extraction
Run an extraction script in the Studio Command Bar or via a plugin to crawl all GUI objects, extracting readable text while recording the path and GUI hierarchy.

```lua
-- Execute in Studio Command Bar to scrape GUI text into a consolidated table
local LocalizationService = game:GetService("LocalizationService")
local StarterGui = game:GetService("StarterGui")

local extracted = {}
local seenKeys = {}

local function processGui(instance: Instance)
	for _, child in ipairs(instance:GetDescendants()) do
		if (child:IsA("TextLabel") or child:IsA("TextButton") or child:IsA("TextBox")) and child.AutoLocalize then
			local text = child.Text
			if text and text ~= "" and not string.match(text, "^%s+$") then
				-- Filter out raw numerical counters, pure punctuation, or debug text
				if not string.match(text, "^[%d%p%s]+$") then
					local key = child:GetAttribute("LocalizationKey")
					if not key or key == "" then
						-- Auto-generate a hierarchical key from the path
						key = "GUI." .. child:GetFullName():gsub("^StarterGui%.", ""):gsub("%.", "_")
					end
					
					if not seenKeys[key] then
						seenKeys[key] = true
						table.insert(extracted, {
							Key = key,
							Source = text,
							Context = string.format("GUI %s element at: %s", child.ClassName, child:GetFullName()),
							Example = ""
						})
					end
				end
			end
		end
	end
end

processGui(StarterGui)
print(string.format("Extracted %d unique static UI strings.", #extracted))
```

#### B. Dynamic Luau Code Extraction
Audit codebases for programmatic strings. Common offenders include quest dialogues, toast notifications, error messages, and system announcements.

Refactor standard Luau strings into structured localization references:
```lua
-- BAD: Dynamic string concatenation directly in code
local msg = "Welcome back, " .. player.DisplayName .. "! You have " .. coins .. " Gold."
NotificationRemote:FireClient(player, msg)

-- GOOD: Key-based emission with token arguments
NotificationRemote:FireClient(player, {
	Key = "Notifications.WelcomeBack",
	Tokens = {
		player = player.DisplayName,
		count = tostring(coins)
	}
})
```

Extract all dynamic keys and English source patterns into a staging document.

---

### Step 2: Canonical Translation Table Schema Definition

Roblox uses a standard table structure internally represented by `LocalizationTable` instances, which can be uploaded or downloaded via CSV or JSON.

Construct your translation matrix using this standardized JSON schema:

```json
[
  {
    "Key": "UI.Menu.Shop.BuyCoins",
    "Source": "Buy {amount} Gems for <font color=\"#FFD700\">${price}</font>?",
    "Context": "Shop purchase confirmation modal button for purchasing microcurrency packages.",
    "Example": "Buy 500 Gems for $4.99?",
    "Translations": {
      "es-es": "Comprar {amount} gemas por <font color=\"#FFD700\">${price}</font>?",
      "pt-br": "Comprar {amount} Gemas por <font color=\"#FFD700\">${price}</font>?",
      "de-de": "{amount} Edelsteine für <font color=\"#FFD700\">${price}</font> kaufen?",
      "fr-fr": "Acheter {amount} Gemmes pour <font color=\"#FFD700\">${price}</font> ?",
      "ja-jp": "{amount}個のジェムを<font color=\"#FFD700\">${price}</font>で購入しますか？",
      "ko-kr": "<font color=\"#FFD700\">${price}</font>으로 보석 {amount}개를 구매하시겠습니까?"
    }
  }
]
```

Fields must adhere to the following rules:
- **`Key`**: Unique path string. Avoid spaces. Use alphanumeric characters separated by dots.
- **`Source`**: The base English text. Must match the exact string rendered in default mode.
- **`Context`**: Precise explanation of where the text appears, what actions trigger it, grammatical gender of related entities, and character limits.
- **`Example`**: Complete rendered string with all `{tokens}` populated with real sample data.
- **`Translations`**: Object keyed by BCP 47 language codes officially supported by Roblox (`es-es`, `pt-br`, `de-de`, `fr-fr`, `ja-jp`, `ko-kr`, `zh-cjv`, `zh-cn`, `zh-tw`, `it-it`, `ru-ru`, `id-id`, `vi-vn`, `th-th`, `tr-tr`, `pl-pl`, `fil-ph`).

---

### Step 3: Glossary and Proper-Name Protection Setup

Before handing strings to an AI for batch translation, create a rigid glossary. In video games, standard dictionary translations of proper nouns ruin player immersion.

Construct your Glossary Specification:
1. **Never-Translate Entities**:
   - Game brand name (e.g., "Blox Royale", "Aura Battles").
   - Unique currencies (e.g., "Robux", "Soul Shards", "Gold", "Verdant Coins").
   - Character and NPC names (e.g., "Ignis the Blacksmith", "Elder Thorne").
   - Faction and location names (e.g., "Skyward Spire", "Shadow Mire").
2. **Standardized Terms**:
   - Platform concepts: "Obby" (do not translate as obstacle course unless requested; preserve vernacular), "AFK", "Spawn", "PVP", "Leaderboard".
   - Interaction verbs: Map "Equip", "Unequip", "Craft", "Rebirth", "Claim", and "Ascend" to single, consistent verbs across the entire game for each language.
3. **Punctuation & Typography Rules**:
   - French requires non-breaking spaces before two-part punctuation marks (`:`, `;`, `!`, `?`).
   - Spanish requires inverted question and exclamation marks (`¿...?`, `¡...!`).
   - Japanese does not use English punctuation; use `「` `」` for quotation and `。` for periods.

---

### Step 4: Batch LLM Translation Pipeline

Execute translation in batches of **30 to 50 keys**. Exceeding 50 keys per prompt causes modern LLMs to compress context, miss subtler instructions, drop tokens, or hallucinate translations.

Process:
1. Inject the Master Glossary.
2. Inject the Source Array (with Key, Source, Context, and Example).
3. Enforce valid JSON-only output with format verification.
4. Run validation checks against the resulting output.

---

### Step 5: Automated Verification and Structural Linting

Before importing AI-generated translations into Roblox Studio, process them through an automated validation script. This catches formatting regressions that break Lua runtime scripts or crash GUI layout engines.

```python
# localization_linter.py
# Validates translation files before importing into Roblox LocalizationTables
import json
import re
import sys

def extract_tokens(text):
    """Finds all instances of {token}"""
    return set(re.findall(r"\{[a-zA-Z0-9_-]+\}", text))

def extract_rich_tags(text):
    """Finds all opening and closing XML-style RichText tags"""
    tags = re.findall(r"</?[a-zA-Z0-9]+(?:\s+[a-zA-Z0-9]+\s*=\s*(?:\"[^\"]*\"|'[^']*'))*\s*>", text)
    # Return tag names to check structural parity
    simplified = [re.sub(r"\s+.*>", ">", t) for t in tags]
    return simplified

def lint_translations(json_filepath):
    with open(json_filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    errors = []

    for entry in data:
        key = entry.get("Key", "<UNKNOWN>")
        source = entry.get("Source", "")
        translations = entry.get("Translations", {})

        src_tokens = extract_tokens(source)
        src_tags = extract_rich_tags(source)

        for locale, trans in translations.items():
            if not trans or trans.strip() == "":
                errors.append(f"[{locale}] Empty translation at key '{key}'")
                continue

            # 1. Token Parity Check
            trans_tokens = extract_tokens(trans)
            if src_tokens != trans_tokens:
                missing = src_tokens - trans_tokens
                hallucinated = trans_tokens - src_tokens
                errors.append(
                    f"[{locale}] Token mismatch at key '{key}'. "
                    f"Missing: {missing}, Hallucinated: {hallucinated}"
                )

            # 2. RichText Tag Balance Check
            trans_tags = extract_rich_tags(trans)
            if len(src_tags) != len(trans_tags):
                errors.append(
                    f"[{locale}] RichText tag count mismatch at key '{key}'. "
                    f"Source: {src_tags}, Trans: {trans_tags}"
                )

            # 3. Accidental Unescaped Quotes Check
            if trans.count('"') % 2 != 0:
                errors.append(f"[{locale}] Unbalanced double quotes at key '{key}'")

            # 4. Length Expansion Sanity Check (Flag expansions > 250% of English)
            if len(source) > 10 and len(trans) > (len(source) * 2.5):
                errors.append(
                    f"[{locale}] Warning: Extreme text expansion at key '{key}'. "
                    f"Source len: {len(source)}, Trans len: {len(trans)}"
                )

    if errors:
        print(f"FAILED: Found {len(errors)} issues during localization linting:\n")
        for err in errors:
            print(f" - {err}")
        return False
    else:
        print("PASSED: All strings passed token and markup linting.")
        return True

if __name__ == "__main__":
    if len(sys.argv) > 1:
        lint_translations(sys.argv[1])
    else:
        print("Usage: python localization_linter.py <path_to_translations.json>")
```

---

### Step 6: Importing into Roblox Studio and Open Cloud

#### Option A: Direct CSV Import via Studio
Convert your linted JSON to Roblox's standard CSV format. The CSV must have headers structured precisely as follows:
```csv
Key,Source,Context,Example,es-es,pt-br,de-de,fr-fr,ja-jp
UI.Shop.Buy,"Buy","Shop modal buy button","Buy","Comprar","Comprar","Kaufen","Acheter","購入"
```
1. In Roblox Studio, open **Model** > **Localization** > **Tools** > **Localization Service**.
2. Under the **LocalizationTable** property of `LocalizationService`, right-click and choose **Import CSV**.
3. Verify the imported rows in the Localization Portal window.

#### Option B: Dynamic Client-Side Runtime Resolution
If deploying strings dynamically via custom script modules (common for large-scale external localization pipelines syncing via Rojo), resolve translations using a client-side localized manager module:

```lua
-- LocalizedTextManager.luau (Client-side ModuleScript)
local LocalizationService = game:GetService("LocalizationService")
local Players = game:GetService("Players")

local LocalizedTextManager = {}
LocalizedTextManager.__index = LocalizedTextManager

local player = Players.LocalPlayer
local translator: Translator? = nil

-- Attempt to retrieve translator for the active player
local success, result = pcall(function()
	return LocalizationService:GetTranslatorForPlayer(player)
end)

if success and result then
	translator = result
else
	warn("[Localization] Failed to get translator for player, falling back to Source.")
end

-- Refresh translator if the player updates their language setting during the session
LocalizationService:GetPropertyChangedSignal("RobloxLocaleId"):Connect(function()
	pcall(function()
		translator = LocalizationService:GetTranslatorForPlayer(player)
	end)
end)

function LocalizedTextManager.Get(key: string, args: { [string]: string }?, fallback: string?): string
	local text = fallback or key

	if translator then
		local formatSuccess, translated = pcall(function()
			if args then
				-- Translate key with replacement tokens
				return translator:FormatByKey(key, args)
			else
				return translator:FormatByKey(key)
			end
		end)

		if formatSuccess and translated and translated ~= "" then
			return translated
		end
	end

	-- Fallback formatting if translation fails
	if args and fallback then
		for token, value in pairs(args) do
			text = string.gsub(text, "{" .. token .. "}", value)
		end
	end

	return text
end

return LocalizedTextManager
```

---

### Step 7: QA Sampling and Layout Stress Testing

Never ship translated content without visual verification. UI layouts frequently break under German or Russian text expansions.

#### A. Studio Locale Preview Testing
You can force Studio to emulate any locale without changing your system or account language:
1. In Roblox Studio, navigate to the **File** > **Game Settings** > **Localization** tab.
2. In the top bar or via the **Test** tab, locate **Emulate Language**.
3. Cycle through:
   - `de-de` (German) — tests **horizontal overflow** and button clipping.
   - `ja-jp` (Japanese) — tests **font rendering, glyph truncation, and vertical spacing**.
   - `ar-001` (Arabic) — tests **Right-to-Left (RTL)** layout mirroring.

#### B. Programmatic UI Clipping Stress Test
Run this Studio script to scan all rendered `TextLabel` and `TextButton` objects on the client screen and check if the computed `TextBounds` exceeds the UI container's `AbsoluteSize`:

```lua
-- Execute in Studio Client Command Bar during Play Solo
local Players = game:GetService("Players")
local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

local overflowCount = 0

for _, gui in ipairs(playerGui:GetDescendants()) do
	if gui:IsA("TextLabel") or gui:IsA("TextButton") then
		if gui.Visible and gui.Text ~= "" and not gui.TextScaled then
			local bounds = gui.TextBounds
			local absoluteSize = gui.AbsoluteSize

			-- Check if text exceeds container dimensions by more than 2 pixels
			if bounds.X > (absoluteSize.X + 2) or bounds.Y > (absoluteSize.Y + 2) then
				overflowCount += 1
				warn(string.format(
					"[UI OVERFLOW] Object: %s | TextBounds: (%d, %d) | FrameSize: (%d, %d) | Text: '%s'",
					gui:GetFullName(),
					bounds.X, bounds.Y,
					absoluteSize.X, absoluteSize.Y,
					gui.Text
				))
			end
		end
	end
end

print(string.format("Clipping audit complete. %d overflow issues detected.", overflowCount))
```

---

## Prompt Templates

### Template 1: Batch Translation with Context and Token Preservation
Copy and paste this template when generating bulk translations for raw JSON strings:

```markdown
You are a professional video game localization specialist working on a high-retention Roblox experience.

Translate the following JSON array of game strings from English into the specified target languages.

### Target Languages:
- es-es (Spanish - Latin America / International)
- pt-br (Portuguese - Brazil)
- de-de (German)
- fr-fr (French)
- ja-jp (Japanese)
- ko-kr (Korean)

### Game Context & Tone:
- Genre: Action-RPG / Dungeon Crawler on Roblox
- Tone: Exciting, adventurous, casual, accessible to teens and young adults
- Player is referred to using second-person singular informal (Tú / Você / Du / Tu / 君/あなた / 너).

### Strict Glossary (DO NOT translate these terms):
- "BloxShards" (Premium Currency)
- "Gold" (Standard In-game Currency)
- "Aura Strike" (Skill Name)
- "Rebirth" (Game Mechanic)
- "Spawn Island" (Zone Name)
- "Dungeon Master" (Title)

### Strict Technical Rules:
1. PRESERVE ALL TOKENS EXACTLY: Any token shaped like `{token_name}`, `{player}`, `{amount}`, or `{1}` must remain untouched and present in every single translation.
2. PRESERVE RICHTEXT TAGS: Elements like `<font color="#HEX">`, `</font>`, `<b>`, `</b>`, `<i>`, and `</i>` must remain mathematically identical. Do not alter spacing, attributes, or casing.
3. CONTEXT INTEGRATION: Read the "Context" and "Example" fields to disambiguate words (e.g., "Left" meaning departed vs. direction; "Bow" meaning archery weapon vs. bending down).
4. LENGTH EXPANSION AWARENESS: German and French must remain concise. Use natural game terminology, avoiding overly formal or verbose phrasing that causes UI clipping.
5. NO HALLUCINATIONS: Output ONLY a valid, parseable JSON array. No conversational text, no markdown wrapping other than the JSON block.

### Input JSON:
```json
[
  {
    "Key": "UI.Shop.RebirthConfirm",
    "Source": "Spend <font color=\"#00FFAA\">{cost} Gold</font> to perform a Rebirth?",
    "Context": "Modal dialogue asking the player if they want to reset progress for stats.",
    "Example": "Spend 1,000,000 Gold to perform a Rebirth?"
  },
  {
    "Key": "Combat.Skill.Cooldown",
    "Source": "<font color=\"#FF3333\">{skill_name}</font> is on cooldown! Wait {seconds}s.",
    "Context": "Floating combat error notification when pressing an ability too early.",
    "Example": "Aura Strike is on cooldown! Wait 4s."
  },
  {
    "Key": "HUD.Inventory.Capacity",
    "Source": "Backpack: {current}/{max}",
    "Context": "Compact UI HUD indicator showing current inventory slots used.",
    "Example": "Backpack: 14/20"
  }
]
```
```

---

### Template 2: Automated Localization QA and Linguistic Review
Copy and paste this template when auditing translated tables against source requirements:

```markdown
You are a senior Localization Quality Assurance (LQA) lead for Roblox experiences.

Analyze the provided bilingual JSON dataset for grammatical errors, missing tokens, corrupted RichText, cultural insensitivities, and UI expansion problems.

### Tasks to Perform:
1. Token Validation: Identify any source tokens `{name}` missing or mistranslated in the target locale.
2. Markup Check: Inspect all HTML/RichText tags (`<font>`, `<b>`, etc.) for syntax corruption, unclosed tags, or malformed attributes.
3. Tone & Register Audit: Check that the tone remains consistent and matches a gaming context (e.g., German translations must not use formal "Sie"; French translations must use appropriate gaming terms instead of literal dictionary definitions).
4. Truncation Risk Assessment: Identify translations where the target string length exceeds the source length by more than 40%, potentially causing UI clipping on mobile screens. Provide a tightened, punchy alternative translation.
5. Invariant Brand Check: Ensure no protected terms from the glossary were translated.

### Target Glossary:
- Protected Terms: "BloxShards", "Aura", "Dungeon Master", "Rebirth"

### Input Dataset:
```json
[
  {
    "Key": "UI.HUD.LevelUp",
    "Source": "Level Up! You gained <font color=\"#FFD700\">{points}</font> Stat Points!",
    "TargetLocale": "de-de",
    "Translation": "Stufe aufgestiegen! Sie haben <font color=\"#FFD700\">{punkte}</font> Statuspunkte erhalten!"
  },
  {
    "Key": "UI.Trade.Declined",
    "Source": "{player} declined the trade request.",
    "TargetLocale": "ja-jp",
    "Translation": "{player}がトレードリクエストを拒否しました。"
  },
  {
    "Key": "UI.Revive.Prompt",
    "Source": "Pay {amount} BloxShards to revive now?",
    "TargetLocale": "es-es",
    "Translation": "¿Pagar {amount} Fragmentos de Blox para revivir ahora?"
  }
]
```

### Output Format:
Provide a structured report with:
- Severity Level (CRITICAL / HIGH / MEDIUM / LOW)
- Key Name & Locale
- Detected Issue
- Recommended Fix
```

---

## Pitfalls

### 1. RichText Tag Corruption
- **The Failure**: Translators or models translate `<font color="#FFAA00">Equip</font>` into `<font couleur="#FFAA00">Équiper</font>` or `< font color = "#FFAA00" > Équiper </ font >`.
- **The Consequence**: Roblox's TextLabel fails to parse the RichText markup, displaying raw, broken code strings directly to the player: `<font couleur="#FFAA00">Équiper</font>`.
- **The Prevention**: Run regex validation on all RichText tags post-translation. Keep the UI layer's formatting separate from the translated text whenever possible by styling the entire `TextLabel` directly via properties rather than inline RichText.

### 2. The