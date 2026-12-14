---
name: roblox-growth-playbook
description: Operational, metrics-first guide for launching, acquiring players, and scaling games on the Roblox platform.
---

## 1. Icon and Thumbnail A/B Testing

Treat the icon as your primary acquisition funnel. Test visual changes inside Creator Hub under **Experience > Analytics > A/B Testing**.

### What to Vary
- **Focal point:** Single high-contrast character face or dynamic action pose vs. wide landscape.
- **Silhouette clarity:** Assets must be identifiable at 64x64 pixels (mobile feed size).
- **Text:** Do not include micro-text; use bold single-word status indicators only if essential.
- **Color contrast:** Saturate primary subject against a dark or complementary background to stand out against default dark-mode UI.

### Testing Rules
1. Test **one variable at a time** (e.g., smiling expression vs. neutral expression; do not change character and background simultaneously).
2. Gather a minimum of **10,000 impressions per variant** and run across at least **72 consecutive hours** to capture both weekday and weekend player behavior.
3. **Kill/Keep Rule:** Keep the challenger only if it achieves statistical significance ($p < 0.05$ or Creator Hub confidence indicator $\ge 95\%$) with at least a $+0.3\%$ absolute CTR lift, without causing a downstream drop in Session Length or Day 1 retention. Otherwise, revert.

### CTR Benchmarks
> *Rule of thumb, varies by genre — measure your own baseline.*
- **Browse / Discovery CTR:** Poor: $< 1.5\%$ | Average: $2.0\% - 3.0\%$ | High-Performing: $> 3.8\%$
- **Search Result CTR:** Poor: $< 8.0\%$ | Average: $10.0\% - 14.0\%$ | High-Performing: $> 18.0\%$

---

## 2. Title and Description Optimization (Search & Browse)

### Title Optimization
- Limit the title to **30 characters or fewer** so it displays without truncation on mobile devices.
- Formula: `[Game Name] - [Core Verb / Hook]` (e.g., `Dungeon Delvers - Co-op RPG`).
- **Policy Risk:** Never stuff keywords or copy unrelated trending titles (e.g., `Dungeon Delvers OBBY ESCAPE TYCOON`). Roblox search indexes keyword spam as low-quality behavior and may demote or sanction the experience.

### Description Structure Template
```text
⚔️ Delve into infinite randomized dungeons, collect legendary loot, and slay bosses!

✨ LATEST UPDATE:
- 2 New Bosses: The Iron Golem & Necromancer
- 15 New Weapons in the Abyss Chest
- Performance optimizations for mobile devices

🎮 CONTROLS:
- PC: [Shift] to Sprint, [Q] to Dash, [LMB] to Attack
- Console: [R2] Attack, [L3] Sprint

👍 10k Likes Goal unlocks the Void Scythe! Like and Favorite to support updates.

[Community links go in the Creator Hub social-links slots, not pasted raw into the description.]
```

### Search vs. Browse Strategy
- **Search Discovery:** Relies on strict token matches in Title, Description, and tags, alongside recent play velocity for those search tokens.
- **Browse Discovery (Home / Discover tabs):** Driven by engagement signals (Retention, Average Playtime, CCU momentum).
- **Localization:** Use Creator Hub to provide translated titles and descriptions for top territories (US, BR, PH, MX, DE, FR, KR, JP). Unlocalized metadata reduces conversion in non-English regions.

---

## 3. Sponsored Experiences & Ads Manager

Run paid acquisition only to gather baseline retention data or kickstart initial concurrent users (CCU) for multiplayer matchmaking.

### Campaign Setup
1. Navigate to **Creator Hub > Monetization > Ads Manager**.
2. Select campaign type: **Sponsored Experiences** (appears directly within search and browse feeds).
3. Set targeting parameters:
   - **Placements:** Focus on Mobile (iOS/Android) for volume, Desktop/Console for higher monetization/longer sessions.
   - **Demographics:** Age group targeting (e.g., 13+ vs. All Ages) based on content maturity.
   - **Bidding:** Set daily budget in Robux or Creator Ad Credits with a maximum Cost-Per-Click (CPC) cap.

### Starter Budgets
- **Validation Run:** 1,000–3,000 Robux/day for 3 days (total: 3,000–9,000 Robux). Collects enough visits to validate D1 retention.
- **Scale Run:** 10,000–25,000 Robux/day once unit economics are positive.

### When NOT to Advertise
**Do not spend Robux if Day 1 retention is below 10% or average session length is under 6 minutes.** Paid users will churn immediately, resulting in 100% capital loss.

### Unit Economics Calculation
$$\text{Cost Per Visit (CPV)} = \frac{\text{Total Robux Spent}}{\text{Total Acquired Visits}}$$
$$\text{Revenue Per Visit (ARPV)} = \frac{\text{Total Net Robux Earned from Cohort}}{\text{Total Cohort Visits}}$$

**Worked Numeric Example:**
- Spend: 12,000 Robux generating 3,000 visits $\rightarrow \text{CPV} = 4.0\text{ Robux}$.
- Monetization from that cohort over 7 days: 4,500 Robux earned after Roblox platform cut $\rightarrow \text{ARPV} = \frac{4,500}{3,000} = 1.5\text{ Robux}$.
- Net return: $1.5 - 4.0 = -2.5\text{ Robux}$ per visit (Negative ROI). 
- *Action:* Halt ads immediately. Improve in-game conversion, passes, or core retention before spending further.

---

## 4. Recommendation Algorithm Factors

Roblox recommendations run on continuous ranking systems that match experiences to user clusters.

| Metric Factor | Impact Weight | Algorithm Role |
| :--- | :--- | :--- |
| **CTR** | Top-of-Funnel | Dictates whether impressions convert to session starts. |
| **Session Length (Playtime)** | Critical | Validates that the icon was not clickbait; rewards deep engagement. |
| **D1 / D7 Retention** | Critical | Primary signal for long-term platform value. Determines Home sort priority. |
| **CCU Velocity** | Medium-High | Rate of change in concurrent users pushes games into "Trending" sorts. |
| **Like / Favorite Ratio** | Quality Gate | Protects sorts against broken, scam, or unplayable experiences. |
| **Update Recency** | Baseline Boost | Signals ongoing support; triggers alerts for returning players. |

### Factor Interactions
- **CTR without Retention destroys rank:** High CTR with low playtime flags the experience as clickbait, resulting in reduced impressions.
- **Genre-Relative Evaluation:** The algorithm evaluates metrics relative to genre baselines. A simulation game requires longer sessions than a short-burst obby to rank equally.
- *Verify current platform algorithmic signals in the official Roblox Creator Hub documentation.*

---

## 5. Update Cadence & Release Management

### Cadence Rhythm
Maintain a **weekly** or **bi-weekly** release schedule on the same day and time (e.g., Friday, 4:00 PM UTC) to align with peak weekend traffic.

### Save Protection Protocol
1. Never alter the primary key structure in production `DataStore` tables without backwards compatibility layers.
2. Default any new fields using fallbacks: `local level = savedData.Level or 1`.
3. Test schema migrations on an isolated testing place ID before production releases.

### Update-Day Execution Checklist
- [ ] Push build to staging place and verify DataStore read/write with fresh test accounts.
- [ ] Verify game passes and developer products process correctly in the live client.
- [ ] Schedule in-game Creator Hub Event 48 hours in advance to capture user notifications.
- [ ] Deploy update using **Migrate to Latest Update** in Developer Console to preserve active servers without hard disconnection.
- [ ] Post verified patch notes to in-game changelog UI and community channels.

---

## 6. Community Operations & Safety

### Setup and Channels
- Establish an age-gated (13+) community server. Minimum structure: `#announcements`, `#updates-changelog`, `#bug-reports`, `#suggestions`.
- Use threaded forms for `#bug-reports` requiring: Device, Client Version, Repro Steps, Video/Screenshot.

### Events Calendar Template
| Day | Scheduled Operation |
| :--- | :--- |
| **Monday** | Review metrics from weekend; triage bug reports into dev backlog. |
| **Wednesday** | Teaser asset (15-second gameplay clip) posted to socials. |
| **Friday** | Main update deploy + double XP / in-game weekend event start. |
| **Sunday** | In-game event closes; log feedback sentiment. |

### Minor Safety & Platform Rules
- **No off-platform solicitation:** Strictly forbid linking off-platform sites to audiences under 13.
- Do not redirect players to non-approved social links; check `PolicyService:GetPolicyInfoForPlayerAsync()` (e.g. `AllowedExternalLinkReferences`) before showing any external link, and put community links in the Creator Hub social-links slots.
- Never collect personal identifiable information (PII) inside game scripts or community portals.

---

## 7. Metrics Dashboard & Creator Hub Review

Review these metrics inside **Creator Hub > Analytics**.

### Core Review Metrics
- **Visits & Peak CCU:** Monitored daily for unexpected drops.
- **Average Session Length:** Target: $> 10\text{ minutes}$ (Core games: $> 15\text{ minutes}$).
- **Day 1 Retention:** Target: $> 12\% - 15\%$ baseline.
- **Day 7 Retention:** Target: $> 3\% - 5\%$ baseline.
- **D1/D30 Payer Conversion:** Target: $> 0.5\% - 1.5\%$.
- **Average Revenue Per Daily Active User (ARPDAU):** Measure against genre averages.
- **Crash Rate:** Keep $< 1.0\%$ across all platform cuts (Mobile/Console/PC).

### Weekly Review Table Template
| Date Range | Total Visits | Avg Session | D1 Ret | D7 Ret | Robux Rev | ARPDAU | Like Ratio |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| May 01 - May 07 | 45,200 | 12.4m | 14.1% | 3.8% | 34,000 R$ | 0.82 R$ | 89.2% |
| May 08 - May 14 | | | | | | | |

### Red-Flag Thresholds
> *Rules of thumb — investigate immediately if breached:*
- **D1 Retention $< 8\%$:** Core onboarding/FTUE is broken or unengaging.
- **Session Length $< 5\text{ mins}$:** Gameplay loop lacks clear goals or has performance blocks.
- **Like Ratio $< 70\%$:** Experience has game-breaking bugs, exploiter spam, or misleading marketing.
- **Mobile Crash Rate $> 2.5\%$:** Immediate client memory leak or unoptimized texture budget.

---

## 8. Critical Failure Modes (Pitfalls)

1. **Premature Ad Scaling:** Spending Robux on ads before validating that D1 retention holds above 10%.
2. **Hard Server Disconnects:** Shutting down servers manually during updates instead of using `Migrate to Latest Update`, wiping match progress and alienating players.
3. **Data Loss Schema Changes:** Modifying DataStore dictionaries without handling `nil` fields for returning players.
4. **Ignoring Low-End Mobile Performance:** Building exclusively on high-end PCs. If your experience lags on a 2GB RAM mobile device, you forfeit over 50% of the platform's user base.
5. **Clickbait Discrepancy:** Rendering icons that showcase features not present in the initial 5 minutes of gameplay. This destroys session length and produces negative ratings.

---

## 9. Launch & Growth Acceptance Checklist

- [ ] **First-Time User Experience (FTUE):** Core loop introduced within the first 60 seconds without walls of static text.
- [ ] **Performance Profile:** Memory footprint under 1.2 GB to prevent mobile OS memory terminations.
- [ ] **Analytics Instrumentation:** Custom funnel events implemented (e.g., `Tutorial_Start`, `Tutorial_Complete`, `First_Purchase_Prompt`).
- [ ] **Metadata Assets:** 512x512 icon verified at 64x64 resolution; 1920x1080 thumbnails tested on dark/light themes.
- [ ] **Data Safety:** `DataStoreService` calls wrapped in `pcall` with retry logic and session-locking implemented.
- [ ] **Localization Base:** Auto-translation enabled and validated for system strings.
- [ ] **Monetization Check:** At least 3 tiers of developer products and 2 permanent game passes functional.
- [ ] **Community Compliance:** In-game social icons compliant with `PolicyService` filtering.
- [ ] **Update Plan:** Week 1 and Week 2 post-launch content patches completed and staged.
- [ ] **A/B Baseline Ready:** Primary icon variant active with initial impression counter zeroed.
