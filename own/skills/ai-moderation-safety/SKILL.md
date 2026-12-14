---
name: ai-moderation-safety
description: Guides AI assistants and Roblox developers in designing safe chat filtering, UGC guardrails, age-appropriate mechanics, and player reporting flows while keeping deterministic safety boundaries out of LLMs. Use when building or auditing social, chat, UGC, or community features in Roblox.
---

## When to Use

Use this skill when designing, implementing, refactoring, or auditing any Roblox experience feature that touches user-generated text, player-to-player interaction, community content, age-gated mechanics, or abuse/safety reporting:

- **Custom or augmented chat and messaging:** Any system where players send messages, team callouts, party invites, trade notes, clan/guild announcements, or roleplay dialogue—even when built on `TextChatService` rather than legacy chat.
- **User-generated text and naming:** Pet names, plot/base/shop titles, signboards, `SurfaceGui` or `BillboardGui` labels, item descriptions, loadout names, and custom tags stored in `DataStoreService` or replicated across `RemoteEvent` / `RemoteFunction` boundaries.
- **User-generated content (UGC) and catalog/asset integration:** Experiences that let players equip avatar items, import decals or audio asset IDs, build with community templates, place user-uploaded images, or share creations in a gallery or showcase.
- **Age-appropriate design and policy compliance:** Experiences serving mixed-age audiences, enforcing experience maturity labels/content ratings, adapting UI/social/monetization flows to platform age brackets and safety policies (such as age-checked chat brackets and off-platform link restrictions), or designing teen/child-safe gameplay loops.
- **Reporting, blocking, and moderation tooling:** In-experience report UIs, staff/moderator workflows, audit logs, chat/text telemetry, and automated triage pipelines.
- **LLM/AI integration in live games:** Any feature where an external LLM via `HttpService` or an AI assistant generates dialogue, moderates text, classifies toxicity, scores UGC, or makes account/gameplay enforcement decisions.

Do **not** use this skill for pure physics/combat math, terrain or lighting art passes with zero user input or social surface, or single-player offline puzzles that have no text input, UGC, or reporting surface.

---

## Core Principles

1. **Platform filtering is mandatory and non-negotiable; AI/LLMs are supplementary signals, never replacements.**
   Roblox's text filtering pipeline (`TextService:FilterStringAsync` returning a `TextFilterResult`, alongside `TextChatService` filtering) is a legal and platform compliance requirement. An LLM or regex blocklist running on an external server via `HttpService` can never replace `TextService:FilterStringAsync` or `TextChatService`. Even if an LLM says a pet name or sign text is "safe," you must still filter it through `TextService:FilterStringAsync` on the server and respect per-audience filtered strings (`GetNonChatStringForUserAsync` or `GetChatForUserAsync` on `TextFilterResult`).

2. **Never delegate authoritative safety, moderation, or enforcement decisions to an LLM.**
   LLMs hallucinate, suffer prompt injection from adversarial player text, misread slang or context, and introduce network latency and availability failures. Never let an LLM decide whether a message may be shown unfiltered, whether a player is banned/kicked/muted, whether a report is valid or dismissed, or whether an asset or player is "safe" for minors. At most, an offline or asynchronous LLM classifier may produce a *non-blocking risk score or review tag* for human moderators or internal analytics—never a live allow/deny gate on raw user text or account sanctions.

3. **All validation, filtering, rate-limiting, and policy enforcement happen on the server.**
   Client scripts (`LocalScript`) are untrusted. A client can fire any `RemoteEvent` or invoke any `RemoteFunction` with arbitrary strings, spoofed sender metadata, or high-frequency bursts. The server must validate string length, character encoding, cooldowns/rate limits, sender identity (`player.UserId`), and `TextService:FilterStringAsync` results before persisting to `DataStoreService` or broadcasting to other clients.

4. **Assume UGC is adversarial and incomplete.**
   Catalog assets, decals, audio IDs, and player creations can slip past pre-publication checks, change meaning in context (e.g., two benign decals arranged together), or break immersion and performance. Treat every player-supplied asset ID or UGC item as untrusted input that requires server validation, context checks, fallback handling, and a clear way for players to report or hide offending content.

5. **Design for age-appropriate boundaries without creating a false sense of security.**
   Platform safety systems enforce age checks, age-grouped chat brackets, strict filtering for younger users, and restrictions on off-platform links. Do not build workarounds that bypass chat restrictions (such as encoding text into signboards, pet names, or morse/numeric codes to evade chat filters), do not prompt players to share personal info or move to off-platform chat apps, and do not tell players "everyone here is your exact age" in a way that lowers healthy stranger/PII awareness.

6. **Protect server budgets, `DataStore` quotas, and frame times.**
   Moderation and safety code runs inside live servers that also handle physics, `StreamingEnabled` chunk streaming, `RemoteEvent` traffic, `DataStoreService` request budgets, and `HttpService` rate limits. Yielding calls (`FilterStringAsync`, `DataStore` calls, `HttpService` requests) must be wrapped in `pcall`, debounced/rate-limited, and never called inside `RenderStepped` or tight `Heartbeat` loops.

---

## Workflow

Follow these steps in order when implementing or auditing a safety/moderation feature in Roblox:

1. **Map every user-input, UGC, and social surface.**
   List every place a player can type text (chat, signs, pets, clans, trades, search/filter boxes), supply an asset/UGC ID, interact with another player (party, trading, gifting, building on a shared plot), or encounter another player's output. Identify whether each surface is **ephemeral** (live broadcast/chat) or **persistent** (`DataStoreService`, shared worlds/plots).

2. **Define the trust boundary and data flow.**
   Draw the exact flow from `TextBox` / UI on the client -> `RemoteEvent` / `RemoteFunction` -> Server validation -> `TextService:FilterStringAsync` (or `TextChatService`) -> Audience-appropriate output (`TextFilterResult`) and optional `DataStoreService` persistence. Explicitly mark where `HttpService` / external AI is permitted (if at all) and confirm it sits off the critical allow/deny path.

3. **Implement server-side input validation and rate limiting.**
   Before calling `TextService:FilterStringAsync`, enforce:
   - Type check (`type(rawText) == "string"`) and length cap (e.g., byte/grapheme limit appropriate to the UI slot, such as 50–200 chars).
   - Strip or normalize control characters/newlines where single-line text is expected.
   - Per-player cooldowns and burst limits (e.g., token bucket or timestamp check per `UserId`) so players cannot spam `FilterStringAsync` or `DataStoreService` writes.
   - Sender verification: always pass the server-known `player.UserId` as `fromUserId` to `TextService:FilterStringAsync`; never trust a `userId` sent in remote arguments.

4. **Filter text via `TextService:FilterStringAsync` and serve audience-specific results.**
   - Call `TextService:FilterStringAsync(textToFilter, player.UserId, Enum.TextFilterContext.PublicChat)` or `Enum.TextFilterContext.PrivateChat` inside a `pcall`.
   - Remember `FilterStringAsync` yields and can throw on transient/unresolved errors—do not add manual retry loops around it because it has internal retry logic, and if it fails, **do not display the unfiltered text** to any user.
   - Extract the filtered string per recipient using `TextFilterResult` methods (`GetChatForUserAsync(targetUserId)` for chat-like contexts or `GetNonChatStringForUserAsync(targetUserId)` for non-chat UI/world text like pet names or signs).
   - **Critical persistence rule:** Never save raw unfiltered player text to `DataStoreService` to display later. Either filter at display time per viewer/context, or only persist when appropriate and always pass through `TextFilterResult` before rendering to any player. (Note: `TextFilterResult` methods require the `targetUserId` context or live filtering rules—verify exact API behavior for persistent cross-server display and re-filter rather than caching raw strings.)

5. **Harden UGC, catalog items, and shared-space mechanics.**
   - When players supply asset IDs (decals, audio, models, avatar items), validate asset type and loadability safely on the server/client with `pcall` (`MarketplaceService:GetProductInfo` / `InsertService` / `ContentProvider` as appropriate), enforce allowlists or category checks where needed, and provide a safe fallback asset or hidden state if loading fails or is moderated.
   - Design shared spaces (plots, tycoons, lobbies, trades) so one player cannot trap, grief, spam visual clutter, or force unwanted trade/invite prompts on another player. Include per-player mute/block/hide controls where applicable.

6. **Align mechanics with age-appropriate design and platform policies.**
   - Do not build custom "bypass channels" around chat or age brackets.
   - Avoid collecting personally identifiable information (PII)—such as real names, ages, schools, addresses, emails, phone numbers, or social handles—in gameplay prompts, forms, or leaderboards.
   - Respect platform rules against directing users to off-platform communication or social links in experiences or chat.
   - Keep monetization and progression transparent, non-predatory, and aligned with maturity ratings and age expectations.

7. **Build clear reporting and de-escalation flows.**
   - Provide accessible in-experience ways for players to report bad actors or offending user-created content/spaces, and ensure players can block/mute disruptive users immediately.
   - Record structured, minimal, privacy-conscious incident metadata on the server when a player submits an in-game report (e.g., reporting `UserId`, target `UserId` or content/plot ID, `PlaceId`, `JobId`, UTC timestamp, category, and recent context within policy limits)—never log raw un-filtered PII or store sensitive credentials in code/scripts.
   - Never expose raw unfiltered messages or admin/moderation internal notes to regular clients.

8. **Verify performance, mobile budgets, and failure modes.**
   - Check `DataStoreService` request budgets (read/write/ordered/set-async limits per minute and per-key cooldowns) so moderation logs or saved custom names cannot exhaust the server's `DataStore` budget and break player saves.
   - Check `HttpService` limits (requests per minute per server and timeout handling) if calling external services, and ensure external failures degrade gracefully without stalling gameplay or blocking chat/UI updates.
   - Verify UI and `StreamingEnabled` behavior on lower-end mobile devices (e.g., compact sign/label updates, avoiding heavy `BillboardGui` spam on distant streamed instances).

---

## Prompt Templates

### Template 1: Designing a Safe Custom Text / Naming System in Roblox

```text
Design a Roblox server-authoritative system for [FEATURE, e.g., custom pet names / player shop signs / clan mottos] using Luau.

Context & Constraints:
- Persistence: [Ephemeral in-server OR Persistent in DataStoreService]
- Audience: [Single-player UI OR Other players in the same server OR Cross-server]
- Target devices: Desktop and mobile (with StreamingEnabled active)
- Must follow current Roblox APIs: TextService:FilterStringAsync and TextFilterResult (no deprecated Chat filtering methods).

Please provide:
1. Client-to-server RemoteEvent / RemoteFunction contract and input validation rules (type, length, sanitization, rate limiting).
2. Server Luau implementation showing pcall around TextService:FilterStringAsync, handling errors without displaying raw text, and producing audience-appropriate strings via TextFilterResult.
3. DataStore persistence strategy (if persistent) that respects DataStore request budgets and never stores/displays unfiltered strings.
4. Edge cases and failure modes to test (e.g., player leaves mid-request, filter service errors, spam bursts).
```

### Template 2: Auditing an Existing Feature for Safety, UGC, and Policy Risks

```text
Audit the following Roblox Luau scripts and feature design for content moderation, player safety, age-appropriateness, and operational risks.

Feature description:
[Describe what players can type, upload/select via asset IDs, build, trade, or say, and who sees it.]

Code to audit:
[Paste ServerScriptService, ReplicatedStorage/remotes, and LocalScript snippets]

Check specifically for:
1. Missing or client-side text filtering, or improper handling of TextService:FilterStringAsync / TextFilterResult errors.
2. Client trust issues (spoofed userIds, missing rate limits, unbounded strings, unguarded RemoteEvents).
3. Any attempt to use an LLM or external HTTP service as an allow/deny moderation gate or to bypass chat/age rules.
4. UGC/asset ID risks, griefing/harassment vectors in shared spaces, PII collection, or off-platform link prompts.
5. DataStoreService, HttpService, or mobile/StreamingEnabled performance hazards.

Output a prioritized list of findings (Critical, High, Medium, Low) with concrete Luau fixes.
```

### Template 3: Designing an In-Experience Reporting & Griefing Mitigation Flow

```text
Design an in-experience player reporting and griefing-mitigation workflow for a Roblox [GENRE, e.g., social hangout / tycoon / trading hub / roleplay game].

Requirements:
- Players need a fast, low-friction way to report disruptive players or offending user-placed content/builds, plus immediate local mute/block/hide controls.
- Server must rate-limit reports to prevent report spam, validate target IDs, and log structured incident records safely without exposing sensitive data to clients.
- Include how this interacts with Roblox's built-in reporting/blocking and age-appropriate chat/social boundaries.

Provide:
1. UX flow for reporting and immediate self-protection (mute/block/hide).
2. Server-side Luau handler with validation, cooldowns, and structured log payload.
3. Privacy, retention, and DataStore/HttpService budget considerations.
```

---

## Pitfalls

- **Filtering on the client or trusting client-supplied `fromUserId`:** Clients can bypass UI checks and send arbitrary strings or spoof another player's `UserId`. Always filter on the server using the authenticated `player: Player` object's `UserId`.
- **Displaying raw text when `TextService:FilterStringAsync` fails:** `FilterStringAsync` yields and can throw an error. Falling back to `rawText` on `pcall` failure leaks unfiltered text. On failure, reject the submission or display a safe placeholder/empty string.
- **Using an LLM to "pre-approve" or "clean up" text instead of `TextService:FilterStringAsync`:** An LLM cannot satisfy Roblox's text filtering requirements and can be jailbroken with leetspeak, homoglyphs, foreign idioms, or prompt injection. Treat any LLM output as untrusted text that still requires `TextService:FilterStringAsync` if shown to users.
- **Letting an LLM auto-ban, auto-kick, or auto-resolve abuse reports:** False positives from LLM toxicity/intent guesses will punish innocent players or silently drop real safety reports. Keep punitive account/moderation actions deterministic or human-reviewed.
- **Persisting unfiltered strings or caching stale filter results across contexts:** Saving raw input to `DataStoreService` risks serving unmoderated text later; reusing a filter result in a mismatched context can violate audience rules. Validate, filter, and handle `TextFilterResult` carefully per audience/context.
- **Exhausting `DataStoreService` or `HttpService` budgets on every message or report:** Writing every chat line or every low-value event to a `DataStore` key hits per-key write cooldowns and server request quotas, causing real player saves to queue or fail. Batch/rate-limit non-critical logs and keep live chat/UI paths lightweight.
- **Creating "covert chat" mechanics:** Allowing players to communicate hidden messages via custom pet names, signboards, custom emojis/codes, or shared build blocks to route around chat rules or age brackets creates severe moderation and policy risk. Apply text filtering to *all* player-visible text surfaces, not just chat.
- **Prompting for PII or external links:** Asking players for Discord/social handles, real names, ages, or contact info—or letting players post external links—violates safety best practices and platform rules on restricted links and personal information.
- **Spawning heavy `BillboardGui` / `SurfaceGui` elements or unguarded `AssetId` loads on `StreamingEnabled` servers:** Streaming in dozens of player builds with unthrottled `MarketplaceService` / `InsertService` / `ContentProvider` calls or complex UI instances hurts mobile frame rates and memory. Throttle asset lookups, handle load errors cleanly, and clean up UI when instances stream out or players leave.

---

## Acceptance Checklist

Before marking a moderation, chat, UGC, or safety task complete, verify every item:

- [ ] Every player-entered string displayed to any user (chat, signs, pets, clans, trades, labels) is filtered server-side via `TextService:FilterStringAsync` (or `TextChatService`) inside a `pcall`.
- [ ] Failed `FilterStringAsync` calls never fall back to displaying raw unfiltered text.
- [ ] `fromUserId` passed to `TextService:FilterStringAsync` comes from the authenticated server `Player.UserId`, and `TextFilterResult` methods are used appropriately for the target audience/context.
- [ ] No LLM or external `HttpService` call acts as a live allow/deny moderation gate or an automated ban/kick/report-dismissal decision-maker.
- [ ] All `RemoteEvent` and `RemoteFunction` handlers validate argument types, string lengths, sender identity, and per-player rate limits/cooldowns.
- [ ] Persistent storage (`DataStoreService`) never stores unfiltered text for later display and respects `DataStore` request budgets and cooldowns.
- [ ] User-supplied UGC/asset IDs are validated and loaded safely with error fallbacks, and players have clear ways to report or hide/block offending players or content.
- [ ] No features solicit PII or direct players to off-platform links/chat, and no mechanics attempt to bypass chat or age-group boundaries.
- [ ] Server and mobile performance (`StreamingEnabled`, frame time, `DataStoreService`, and `HttpService` limits) were checked with no unguarded loops or missing `pcall` wrappers.