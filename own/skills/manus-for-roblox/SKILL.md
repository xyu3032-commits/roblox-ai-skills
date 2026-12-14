---
name: manus-for-roblox
description: Leverage Manus autonomous agent to execute competitive game research, balance complex virtual economies, build external promotional sites, and generate publisher pitch decks for Roblox experiences.
---

## When to Use

Manus is a generalist autonomous agent operating inside an isolated virtual environment equipped with a headless browser, shell execution, Python/Node runtime, and file generation capabilities. Unlike inline IDE completion tools or chat-only language models, Manus is designed to carry out multi-step, asynchronous objectives that require searching the live web, aggregating data from multiple endpoints, executing code to verify math, and compiling structured deliverables (such as `.xlsx` balance sheets, interactive web pages, and slide decks).

### Ideal Scenarios for Roblox Developers

*   **Pre-Production Market Audits:** Auditing competing Roblox experiences across sub-genres (e.g., anime battlegrounds, asymmetric horror, tycoons) by gathering concurrent user (CCU) patterns, update cadences, game pass price tiers, and player sentiment from public trackers and developer forums.
*   **Mathematical Economy Balancing:** Running Monte Carlo simulations in a Python sandbox to stress-test progression curves, gacha drop rates, Robux sink-to-faucet ratios, and player retention milestones, outputting fully styled Excel (`.xlsx`) workbooks with active formulas.
*   **External Marketing and Pre-Registration Sites:** Generating standalone, responsive promotional landing pages (HTML5/Tailwind/React) with trailer embeds, Discord invite triggers, Roblox experience deep-links (`roblox://experiences/start?placeId=...`), and press kit asset bundles.
*   **Publisher and Accelerator Pitch Collateral:** Preparing formal pitch decks and executive summaries for opportunities like the Roblox Accelerator program, VC gaming funds, or external Roblox publishers (e.g., Gamefam, Voldex, Supersocial).
*   **Roblox Open Cloud Tooling:** Writing, running, and verifying external automation scripts (Node.js/Python) that interface with Roblox Open Cloud APIs (DataStores, MessagingService, Place Publishing, Inventory) without requiring manual scaffolding.

### When NOT to Use Manus

*   **Real-Time Luau Scripting:** Do not use Manus for routine in-experience Luau scripting (e.g., writing client-side character controllers, camera scripts, or replication frameworks). Use Cursor, Claude 3.7 Sonnet, or standard IDE tooling with the Luau LSP for faster feedback loops.
*   **Roblox Studio Native Operations:** Manus cannot boot the native Roblox Studio client, manipulate the 3D viewport, generate native terrain, or visually wire up UI elements inside `.rbxl` files.
*   **Direct 3D Asset Creation:** Manus cannot model, rig, or skin meshes in Blender. It can orchestrate asset pipelines or download free creative-commons base meshes, but it does not replace 3D modeling workflows.

---

## What This AI Is Good At (and Not Good At)

### Superpowers

*   **Autonomous Web Crawling and Synthesis:** Manus navigates search engines, live documentation, analytics platforms (like RoMonitor, Rolimons, and DevForum), and public GitHub repositories without requiring manual link copying.
*   **Sandboxed Code Execution:** When calculating experience math, Manus writes and executes Python scripts to simulate millions of virtual player loops, verifying that probability models work before compiling the data into spreadsheets.
*   **Multi-File Asset Assembly:** It can create complete directory structures containing assets, styled stylesheets, client-side scripts, and documentation, packaging them into downloadable `.zip` archives.
*   **Context Longevity:** Manus retains execution state across hours of research, self-correcting when it encounters missing dependencies, 404s, or syntax errors during task execution.

### Blind Spots and Limitations

*   **Roblox-Specific Binary Files:** Manus cannot natively parse or serialize binary Roblox formats (`.rbxl`, `.rbxm`). It must work with plaintext formats like `.luau`, JSON, or Rojo-compatible project layouts (`default.project.json`).
*   **Proprietary Platform Knowledge Gaps:** While it understands standard Lua and general Luau syntax, it may occasionally hallucinate deprecated Roblox APIs (e.g., using `DataStore:Set()` instead of `DataStore:SetAsync()`, or referencing old physics properties like `Elasticity` instead of `CustomPhysicalProperties`).
*   **High Latency:** Because Manus plans, browses, writes, runs, and audits autonomously, single requests can take 3 to 15 minutes to complete. It is not suitable for synchronous coding sessions.
*   **API Rate Limits:** Manus can encounter Cloudflare challenges, CAPTCHAs, or rate limits when scraping sites like the Roblox Creator Marketplace or public player data endpoints without authentication.

---

## Free Tier and Limits

Manus operates on a credit-based computing consumption model. Each action (launching a headless browser session, running shell commands, generating files, and invoking foundational LLM reasoning) draws down from an account balance.

### Quota Structure and Billing Realities

*   **Dynamic Pricing:** Manus pricing models and daily free allocations change frequently based on infrastructure costs. At present, accounts typically receive a limited allotment of daily free credits (or a one-time onboarding grant) that refills on a 24-hour cycle or requires a paid subscription tier for higher concurrency and heavy browser-agent workloads.
*   **Task Consumption Variance:** Simple browser queries or single-file scripts consume minimal credits. Complex tasks involving deep multi-source research, 20+ browser navigations, sandboxed Python simulations, and compilation of multi-tab `.xlsx` files consume significantly more computational credits.
*   **Verification:** Always inspect current credit costs, token allowances, and active tier thresholds inside the user settings panel of the platform before queueing long-running, multi-step agent tasks.

### Maximizing Resource Efficiency

1.  **Consolidate Requests:** Do not ask Manus to perform small, iterative edits over 10 consecutive prompts. Provide a comprehensive, modular specification in a single prompt to minimize initialization overhead.
2.  **Explicit Bounds:** Specify page limits, target competitor counts, and exact output formats upfront to prevent the agent from wandering through redundant web searches.
3.  **Local Execution for Micro-Tasks:** Save credit consumption for tasks that require live web browsing, sandboxed verification, and multi-file compilation. Write standard Luau helper scripts using standard coding models.

---

## Best Roblox Workflows

### 1. Competitive Intelligence and Genre Market Research

Building a successful Roblox game requires understanding metrics like average playtime, CCU peaks, monetizeable loops, and update frequency within your target genre.

```
                  ┌──────────────────────┐
                  │ Target Genre/Keyword │
                  └──────────┬───────────┘
                             │
                             ▼
             ┌──────────────────────────────┐
             │ Manus Headless Web Research  │
             │ - RoMonitor Stats            │
             │ - Rolimons Marketplace      │
             │ - Roblox Experience Pages    │
             │ - DevForum Post-Mortems      │
             └──────────────┬───────────────┘
                             │
                             ▼
             ┌──────────────────────────────┐
             │ Python Data Normalization    │
             │ - CCU vs Update Frequency    │
             │ - Game Pass Pricing Analysis │
             │ - Like/Dislike Ratios        │
             └──────────────┬───────────────┘
                             │
                             ▼
             ┌──────────────────────────────┐
             │ Deliverables Produced:       │
             │ 1. Markdown Executive Report │
             │ 2. CSV Matrix of Monetization│
             └──────────────────────────────┘
```

#### Step-by-Step Execution:
1.  **Define Scope:** Identify 5 to 10 competing experiences within a specific niche (e.g., "Roblox horror co-op experiences launched or updated in the last 12 months").
2.  **Data Extraction:** Instruct Manus to query public metrics: concurrent players, historical CCU spikes, favorite-to-visit ratios, badge acquisition rates (which indicate player drop-off points), and game pass pricing tiers.
3.  **Analysis:** Manus writes a temporary Python script to normalize price-to-benefit ratios and calculate average monetization densities across competitors.
4.  **Deliverable:** A competitive matrix detailing:
    *   Minimum, median, and maximum game pass pricing (e.g., VIP, speed coils, inventory expansions).
    *   Badge attrition curves (e.g., identifying experiences where 80% of players drop off between "Chapter 1 Complete" and "Chapter 2 Complete").
    *   Content update cadences and player retention impacts.

### 2. Game Economy Math and Balance Spreadsheets

Roblox games often fail due to runaway hyperinflation, broken reward loops, or predatory-feeling progression. Manus can design, mathematically balance, and export a production-grade spreadsheet.

#### Core Math Simulated:
*   **Session Robux Sinks vs. Faucets:** Calculating currency generation rates against continuous upgrade costs.
*   **Gacha/Loot Probability Curves:** Ensuring drop rates respect probability targets and meet platform transparency requirements (such as disclosing exact odds for random virtual items).
*   **Playtime-to-Progression Mapping:** Modeling free-to-play (F2P) progress versus paying player progress to avoid pay-to-win churn.

#### Execution Process:
1.  Manus spins up its Python environment and imports `openpyxl`, `numpy`, and `pandas`.
2.  It scripts a Monte Carlo loop simulating 10,000 players over 30 days of game progression (assuming typical sessions of 15, 30, and 60 minutes).
3.  It checks for progression soft-locks or unintended currency surpluses.
4.  It outputs an Excel workbook with:
    *   **Tab 1: Parameters:** Base variables (XP modifiers, item costs, drop chances).
    *   **Tab 2: Drop Tables:** Exact formulas (`=VLOOKUP`, `=INDEX/MATCH`) driving drop probabilities.
    *   **Tab 3: Level Progression:** Equations linking player level, required XP, cumulative time, and unlocks.
    *   **Tab 4: Robux Monetization:** Game pass pricing, product purchase projections, and Developer Exchange (DevEx) net yield calculations (converting Robux to USD at the current DevEx rate of $0.0035/Robux while accounting for the platform's 30% marketplace fee).

### 3. Investor and Publisher Pitch Decks

When pitching to publishers, venture funds (e.g., a16z SPEEDRUN), or applying for the Roblox Creator Fund, studio founders must present structured operational data, not just game concepts.

#### Key Sections Manus Builds:
*   **Executive Summary:** Vision, core loop, and unique selling proposition (USP).
*   **Market Opportunity:** Total Addressable Market (TAM) using Roblox's official quarterly active user metrics and demographic trends (e.g., aging-up demographics: 17–24 age bracket growth).
*   **Game Mechanics Breakdown:** Diagrams of core loop, meta loop, and social loops.
*   **Monetization & Retention Strategy:** Day 1, Day 7, Day 30 retention tactics, seasonal battle pass structures, and limited-time events (LTE).
*   **Production Roadmap & Budget:** Timeline broken down into Pre-Production, Vertical Slice, Alpha, Beta, and Global Launch, mapped against DevEx cash flows and team salaries.

Manus outputs these decks either as styled, slide-ready HTML5 presentations (using frameworks like reveal.js), multi-page styled PDFs, or clean Marp markdown files.

### 4. Promotional Landing Pages and Press Kits

Driving off-platform traffic from TikTok, YouTube, and Discord to a Roblox experience requires an optimized web landing page with deep-linking functionality.

#### Features Manus Implements:
*   **Roblox Universal Deep Links:** Utilizing mobile deep-link protocols (`roblox://placeId=...`) alongside desktop fallbacks to route players directly into the experience.
*   **Live Metrics Integration:** Pulling public universe stats via Roblox APIs to showcase up-to-date player counts or total visits.
*   **Media Kit Section:** Downloadable, organized high-resolution branding assets (game logos, badges, thumbnails, character renders) formatted for press, content creators, and streamers.
*   **Responsive UI:** Mobile-first layout designed in modern HTML/Tailwind CSS with minimal dependencies, ready for deployment to Vercel, Cloudflare Pages, or GitHub Pages.

### 5. Roblox Open Cloud Integration Scripts

Roblox's Open Cloud APIs allow developers to interface with their experiences programmatically from outside the engine. Manus can build and verify complete integration utilities.

#### Common Automations:
*   **Automated DataStore Backup and Inspection:** CLI tools using Python or Node.js to read, write, or inspect universe DataStores using Open Cloud API keys, respecting the 4 MB per-entry size limit and request throughput rates.
*   **Cross-Server Messaging:** Scripts that publish payloads to `MessagingService` topics via HTTPS, broadcasting server-wide announcements, orchestrating live global events, or kicking bad actors across all live instances.
*   **Continuous Deployment Pipelines:** Scripts to upload assets (`.rbxm` or image assets) and publish place versions via the Open Cloud Assets and Places APIs as part of a GitHub Actions continuous integration flow.

---

## Prompt Templates

### Template 1: Game Economy Simulator and Balance Spreadsheet

```text
Objective: Design, balance, and compile a production-ready economy balance spreadsheet for a new Roblox [INSERT GENRE, e.g., Tycoon / Dungeon Crawler / Simulator].

Context:
- Platform: Roblox
- Monetization Model: Free-to-play with cosmetic game passes, convenience microtransactions (Developer Products), and a seasonal Battle Pass.
- Core Session Length: 12-18 minutes average.
- DevEx Conversion Rate: 100,000 Robux = $350 USD ($0.0035/Robux). Platform cut is 30%.

Requirements:
1. Run a Python Monte Carlo simulation (minimum 10,000 runs) modeling player progression through 50 tiers of content:
   - Calculate progression time for F2P vs. Paying players (assuming 1.5x XP game pass).
   - Verify that there are no mathematical dead zones or hyperinflation of virtual currency.
   - Model the primary soft currency faucet (quest rewards, session playtime) versus sinks (crafting, consumables, territory upkeep).
2. Generate an Excel workbook (.xlsx) using openpyxl containing:
   - Sheet 1: "Configuration" - Global variables (Base XP, Growth Multiplier, Soft Currency drop rates, Robux item prices).
   - Sheet 2: "Level Progression" - Columns for Level (1-50), XP Required, Cumulative XP, Estimated Playtime (Hours), Unlocks, and Soft Currency Awarded. Use live Excel formulas (e.g., EXP, POWER, VLOOKUP), not static raw values.
   - Sheet 3: "Gacha & Item Drop Tables" - Explicit drop probabilities for 4 rarity tiers (Common: 65%, Rare: 25%, Epic: 8%, Legendary: 2%). Include expected cost to roll each tier based on currency sinks.
   - Sheet 4: "DevEx & Monetization Projections" - Projections for 1,000, 10,000, and 50,000 daily active users (DAU) at 2.5% conversion rate, calculating Gross Robux, Net Robux (after platform fee), and Net USD cash-out value.
3. Apply professional visual formatting:
   - Cohesive corporate color palette (slate blue headers, alternating white/light gray row striping).
   - Formatted numbers (currency formats for USD and Robux, comma separators for XP, percentage formatting for drop rates).
   - Auto-fit column widths so no text is clipped.
4. Output the raw Python simulation script and provide the downloadable .xlsx file upon completion.
```

### Template 2: Comprehensive Competitive Intelligence Audit

```text
Objective: Perform an exhaustive competitive landscape analysis of the top 6 experiences in the Roblox [INSERT SPECIFIC GENRE, e.g., Asymmetric Multiplayer Horror] sub-genre.

Execution Steps:
1. Search public metrics and track data across platforms (Roblox, RoMonitor Stats, Rolimons, DevForum, and public community posts).
2. Extract and analyze the following metrics for each experience:
   - Title, Creator/Group Name, Active Place ID, and Launch Date.
   - Current Concurrent Users (CCU), Peak 30-Day CCU, Total Visits, and Like/Dislike Ratio.
   - Content Update Velocity: Date of last 3 updates and release interval.
   - Monetization Audit: List all active Game Passes, their Robux costs, and their functional utility (categorized into: Cosmetic, Convenience/Speed, Progression Bypass, or Pay-to-Win).
   - Retention Check: Examine public badge completion metrics (compare the percentage of players who have the "First Play / Welcome" badge versus intermediate and endgame badges).
3. Synthesize the findings into two deliverables:
   - Deliverable A: A comprehensive Markdown audit document detailing common retention pitfalls, monetization gaps, and underserved player desires within this sub-genre.
   - Deliverable B: A structured CSV file comparing the 6 experiences side-by-side across all tracked numerical parameters.
4. Conclude with 5 actionable, concrete recommendations for how a new indie development team can position a game to differentiate itself and siphon market share from these incumbents.
```

### Template 3: Promotional Landing Page & Media Kit

```text
Objective: Build a high-converting, responsive promotional landing page and downloadable press kit for an upcoming Roblox game titled "[INSERT GAME TITLE]".

Game Information:
- Pitch: [INSERT 1-SENTENCE ELEVATOR PITCH]
- Target Audience: Ages 13-24, Roblox mobile, PC, and console players.
- Place ID: [INSERT PLACE ID OR PLACEHOLDER 123456789]
- Discord Link: [INSERT DISCORD URL]

Functional Specifications:
1. Technical Stack: Single-page responsive HTML5 styled with modern Tailwind CSS (via CDN) and vanilla JavaScript. No complex server-side build dependencies.
2. Key Page Components:
   - Hero Section: Striking typography, high-impact background styling, clear CTA button that executes the universal link to launch the Roblox client: `roblox://experiences/start?placeId=[INSERT PLACE ID]` with a desktop browser fallback.
   - Gameplay Feature Grid: 4 core feature cards highlighting gameplay mechanics, custom physics, and social loops.
   - Media Gallery / Press Kit: Grid showing promotional screenshots and trailer video embed (responsive 16:9 iframe). Add a button to download all press assets as a bundle.
   - Community Section: Embedded Discord invite counter widget and social media redirect links.
   - Live Player Count Banner: JavaScript snippet that queries public Roblox universe APIs (via standard public proxies) to show current active player counts, gracefully falling back to a static "Coming Soon" badge if the API fails.
3. Code Quality:
   - Semantic HTML5 tags (`<header>`, `<main>`, `<section>`, `<footer>`).
   - Mobile-responsive layout, tested down to 375px viewport width.
   - Self-contained and production-ready.
4. Deliver the final assets packed into a clean directory structure with an `index.html` file, a `/styles` directory, and a `README.md` containing local testing and deployment instructions for Vercel or Cloudflare Pages.
```

---

## Division of Labor With Other AIs

Manus serves as the research, analysis, and collateral engine, but it should not be your sole AI tool for Roblox development. Successful studios split workflows across specialized models.

```
┌────────────────────────────────────────────────────────────────────────┐
│                          PROJECT LIFECYCLE                             │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
           ┌────────────────────────┴────────────────────────┐
           ▼                                                 ▼
┌─────────────────────────────┐                   ┌──────────────────────┐
│       EXTERNAL / META       │                   │   IN-ENGINE / LUAU   │
├─────────────────────────────┤                   ├──────────────────────┤
│ MANUS                       │                   │ CLAUDE 3.7 / CURSOR  │
│ - Market & CCU Audits       │                   │ - Luau Type Checking │
│ - Economy Balance (.xlsx)   │                   │ - Knit / Replica     │
│ - Web Landing Pages         │                   │ - UI Stroke / Layout │
│ - Pitch Decks               │                   │ - RunService Loops   │
│ - Open Cloud Automation     │                   │ - Datastore2 / Profile│
└─────────────────────────────┘                   └──────────────────────┘
               │                                             │
               ▼                                             ▼
┌─────────────────────────────┐                   ┌──────────────────────┐
│ MIDJOURNEY / FLUX           │                   │ CHATGPT (O3 / 4o)    │
│ - Concept art               │                   │ - Dialogue writing   │
│ - Game pass icons           │                   │ - Lore documentation │
│ - UI texture plates         │                   │ - Localization text  │
└─────────────────────────────┘                   └──────────────────────┘
```

### Handoff Protocol

1.  **Phase 1: Research and Economy (Manus):**
    *   Manus outputs the balanced progression curve, soft-currency pricing equations, and item drop tables into an Excel file.
2.  **Phase 2: Code Architecture (Claude 3.7 Sonnet / Cursor):**
    *   Feed the mathematical constants and progression curves generated by Manus into Cursor or Claude.
    *   Instruct Claude to construct the Luau implementation (e.g., writing the `ProgressionService`, `DataStoreService` using ProfileService, and networking layer).
3.  **Phase 3: Visual Identity (Midjourney / Stylized Image Models):**
    *   Use image generators to produce 2D game pass icons, badge icons, and concept art based on the aesthetic themes identified in Manus's market audit.
4.  **Phase 4: Launch Operations (Manus):**
    *   Manus builds the pre-launch landing page, sets up the Open Cloud external monitoring scripts, and drafts pitch decks for platform accelerators or publishers.

---

## Pitfalls

Real-world usage of Manus in a game development context comes with platform-specific traps. Avoid these failure modes:

### 1. The Autonomous Research Loop (Credit Drain)
*   **The Trap:** Giving Manus an open-ended prompt like *"Research all anime games on Roblox and tell me everything about them."*
*   **The Result:** The agent will spend 40 minutes traversing hundreds of DevForum pages, YouTube videos, and player profiles, rapidly consuming your computing credits while returning a disorganized, superficial 50-page summary.
*   **Prevention:** Constrain the search breadth explicitly. Instruct Manus: *"Analyze exactly 5 experiences: [Place A], [Place B], [Place C], [Place D], [Place E]. Focus exclusively on game pass pricing and day-one retention loops. Stop after generating the comparison table."*

### 2. Hallucinating Roblox DataStore Engine Limits
*   **The Trap:** Relying on Manus to configure your database networking logic without specifying platform thresholds.
*   **The Reality:** Manus may confuse general NoSQL database capacities with Roblox's strict platform constraints. For example, it might design payloads exceeding the 4,194,304-character (4 MB) per-key limit for DataStore values, or design external Open Cloud synchronization jobs that violate the standard DataStore request budgets:
    $$\text{Requests per minute} = 60 + (\text{numPlayers} \times 10)$$
*   **Prevention:** Explicitly supply all platform boundary limits in the system prompt when requesting architectural advice or Open Cloud sync scripts.

### 3. Outdated Luau Scripting Conventions
*   **The Trap:** Asking Manus to write complete Roblox game scripts directly.
*   **The Reality:** Manus often defaults to legacy Lua 5.1 idioms. It frequently omits modern Luau features such as strict typing (`--!strict`), generalized iteration (`for k, v in t do`), buffer types, native vector math operations, and modern actor-based parallel Luau structures.
*   **Prevention:** Delegate Luau scripting tasks to models directly integrated into your code editor (e.g., Claude 3.7 or Cursor with Rojo) and use Manus for computational models, data synthesis, and file generation.

### 4. Overlooking DevEx Eligibility Realities
*   **The Trap:** Trusting Manus's high-level revenue forecasts without anchoring them to the realities of Roblox's economic platform.
*   **The Reality:** Manus might calculate gross Robux profits and convert them to USD directly, forgetting:
    *   The mandatory 30% platform marketplace fee on game passes and developer products.
    *   The difference between earned Robux (eligible for DevEx) and unearned Robux (transferred or purchased currency).
    *   Monthly DevEx minimum thresholds (currently 100,000 Robux minimum) and identity verification requirements.
*   **Prevention:** Explicitly instruct the agent to incorporate platform fees, tax reserves, and actual DevEx redemption formulas into all financial and progression models.

---

## Acceptance Checklist

Before accepting and integrating deliverables produced by Manus into your Roblox development pipeline, run through this verification checklist:

### For Market Research & Competitor Audits
- [ ] Competitor experiences audited were updated within the last 90 days (metrics are current, not historic).
- [ ] Concurrent User (CCU) stats reflect averages rather than temporary promotional anomalies or sponsored ad spikes.
- [ ] Game pass and developer product prices are documented in exact Robux amounts, with functionality correctly labeled (Cosmetic vs. Pay-to-Win).
- [ ] Retention analysis is grounded in verified public badge data or published developer post-mortems.

### For Economy Balance Spreadsheets (`.xlsx`)
- [ ] Formulas are active and dynamic (using `=SUM()`, `=VLOOKUP()`, `=INDEX/MATCH()`), with no hardcoded calculation results.
- [ ] Level progression curves have been verified by a sandboxed Python script for at least 10,000 player iterations without game-breaking balance breaks.
- [ ] Drop rates on randomized virtual items total exactly 100.0% across all tiers and comply with Roblox's policy requiring disclosed odds.
- [ ] Robux-to-USD conversions deduct the 30% platform marketplace fee and apply the current DevEx conversion rate ($0.0035/Robux).
- [ ] Visual formatting is readable, with distinct header colors, clean numeric formatting, and properly sized column widths.

### For Promotional Sites and Press Kits
- [ ] Experience links use the official mobile deep-link protocol (`roblox://experiences/start?placeId=...`) with desktop web fallbacks.
- [ ] Layout is fully responsive, rendering cleanly on both 375px mobile screens and 1440px desktop viewports.
- [ ] Assets in the press kit (logos, icons, screenshots) are organized into structured directories and packaged as a `.zip` archive.
- [ ] Vanilla JavaScript functions handling external API stats degrade gracefully if blocked by CORS or rate limits.

### For Roblox Open Cloud Scripts
- [ ] Script uses official Open Cloud API v1/v2 endpoints with proper authorization headers (`x-api-key`).
- [ ] Request frequencies stay well within documented Open Cloud rate limits (e.g., DataStores, MessagingService).
- [ ] Payloads destined for DataStores do not exceed the 4 MB per-key size limit.
- [ ] API keys are accessed via secure environment variables (`.env`), never hardcoded in scripts or committed to version control.