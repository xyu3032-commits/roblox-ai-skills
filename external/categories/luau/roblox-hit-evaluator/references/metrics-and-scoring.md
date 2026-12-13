# Metrics, Definitions, Scoring, and Missing Data

Model `qilu-hit-v0.1`, an **exploratory heuristic**. Weights, thresholds, coverage standards, and observation periods are working assumptions for this version; there is no randomized sample, out-of-sample backtest, or probability calibration. Do not claim it was “validated on 100 independent games.”

## 1. Five Groups Are Not Five Labels, but 15 Auditable Inputs

| Dimension | Maximum weight | Scoring inputs (weight of total score in parentheses) | Collected at the same time, not scored directly |
|---|---:|---|---|
| G Growth | 30 | Seven-day CCU multiple (15), daily floor rise (5), weekly net visits growth multiple (5), weekly net favorites growth multiple (5) | Current/median CCU, sample coverage, peaks, votes, positive rating, events, promotion |
| C Gameplay and content | 25 | Core loop (8), replay depth (8), design differentiation (9) | Deduplicated entity count, additions in the last 14 days, time to first reward, different scenarios/rounds |
| D Decisions and participation | 15 | Actual decision depth (8), evidence of player participation (7) | Issue categories, deduplicated participants, cooperation/challenge/sharing samples |
| V Sharing | 20 | Seven-day unique creators (7), new-video weekly multiple (6), matched-video first-24h view-speed multiple (4), shareable moments (3) | New-video sample, format, concentration among top creators, promotion labels |
| U Updates | 10 | Valid content updates in 14 days (3), post-update baseline multiple (7) | New entities/tasks/issues, event/promotion confounders |

Google search term volume and competition are not included in the table. They answer “what can a website serve,” not whether a game will become a hit.

## 2. Data Status

Use the following statuses for numeric fields:

- `observed`: a directly observed value or a specific observation encoded by tier, with a citation.
- `derived`: calculated using a fixed formula, with inputs and window.
- `unknown`: not yet knowable; not 0.
- `not_collected`: collection has not yet been performed; the reason must be explained.
- `unavailable`: cannot be obtained after an attempt.
- `partial`: scope is truncated, estimated, or inconsistent; cannot be treated as a complete input.
- `conflicting`: unresolved conflict between sources.
- `stale`: beyond its period of applicability and not refreshed.
- `not_applicable`: for example, no update effect for a pre-launch game. Preserve this as missing when calculating score bounds; do not silently reallocate it as if the score totaled 100.

Only the first two statuses can have a non-null value. Put observed samples for other statuses in `diagnostics`; use `value=null` for scoring. If a limited check does not reveal a mechanic, it is generally unknown, not proof that the mechanic does not exist.

## 3. Historical Data and Time Definitions

Use UTC throughout. Let the cutoff date be T; hours on the current, incomplete day are excluded from full-day metrics. The latest comparison day is T-1; the baseline day is T-8.

1. For multiple CCU samples within an hour, first take the median; give each hour equal weight to prevent denser sampling during events from inflating the metric.
2. A day must have at least 18 distinct hourly buckets, with no more than 4 consecutive missing hours, to calculate its daily median and P20. Otherwise, daily metrics are null. This is a v0.1 sampling rule, not a platform standard.
3. Align by actual calendar date; do not silently substitute the most recent day with data for a missing baseline date.
4. Both days in a seven-day comparison must be valid. Do not calculate a multiple if the baseline is 0, historical data is insufficient, sources are mixed, or a chart cannot be independently reviewed.
5. P20 is the 20th percentile of valid hourly bucket values, with linear interpolation; it is a “daily floor proxy,” not the lowest player count for the whole day.
6. Difference Visits/Favorites using boundary snapshots at T, T-7, and T-14. Each boundary may be within ±2 hours; the two window lengths must differ by no more than 2.5%, and actual times must be recorded. If boundary snapshots are missing, do not substitute cumulative totals for net changes.
7. If counts fall, first investigate unfavoriting, data rollback, or changes in definitions. The script conservatively outputs unknown while retaining the net change; do not directly call it cheating or say the game has collapsed.
8. Do not add 1 to a missing denominator to force division. Do not treat 10→100 and 2000→20000 as equivalent market sizes; display absolute scale separately.
9. Report age-cohort percentiles only when there is a genuine comparable candidate pool: publish pool size, age buckets, genre, sampling method, and date. Do not claim “top 10%” without a pool. In v0.1, do not include uncalibrated percentiles in the default score.

### Four G Formulas

```text
ccu_g7 = median_CCU(T-1) / median_CCU(T-8)
ccu_floor_g7 = P20_CCU(T-1) / P20_CCU(T-8)
visits_accel7 = [Visits(T)-Visits(T-7)] / [Visits(T-7)-Visits(T-14)]
favorites_accel7 = [Favorites(T)-Favorites(T-7)] / [Favorites(T-7)-Favorites(T-14)]
```

Votes and favorites/visits ratios are diagnostics only; they are not equivalent to satisfaction, conversion, or retention. API Visits are not unique visitors. Use backend D1/D7, DAU, revenue, etc. only with authorization.

## 4. Deterministic Tiers for Numeric Metrics

For each threshold in the tables, use “equal to or greater than”; take the highest tier met without subjective adjustment. If the value cannot be found, do not include it in these tables.

| Input | Raw value → score (0–100) |
|---|---|
| ccu_g7 | 0→0; 0.5→10; 1→30; 1.5→45; 2→60; 3→75; 5→90; 8→100 |
| ccu_floor_g7 | 0→0; 0.5→15; 1→40; 1.2→60; 1.5→80; 2→100 |
| visits_accel7 / favorites_accel7 | 0→0; 0.5→15; 1→40; 1.5→65; 2→85; 3→100 |
| yt_creators7 | 0→0; 1→15; 3→30; 5→45; 10→60; 15→75; 30→90; 50→100 |
| yt_videos_g7 / yt_velocity_ratio | 0→0; 0.5→15; 1→40; 1.5→65; 2→85; 3→100 |
| content_updates14 | 0→0; 1→60; 2→80; 3→90; 4→100 |
| post_update_baseline | 0→0; 0.5→15; 1→40; 1.2→65; 1.5→85; 2→100 |

“3x/5x, 15/30 channels” carry forward the old report’s initial screening logic; the refined tiers and new weights are part of this design. They are not conclusions about statistical significance, nor mandatory targets that must be met.

**Video definitions:**

```text
yt_creators7 = number of independent non-official channels verified as relevant to the game within the collection scope for the last 7 days
yt_videos_g7 = deduplicated new videos from the last 7 days / deduplicated new videos from the preceding 7 days
yt_velocity_ratio = median first-24h view speed of matched videos in the new batch / corresponding median for the prior batch
```

Record same-name false matches, official ads, and re-uploads separately; do not present them as independent organic sharing. Use the same query strategy, pagination, and scope for both weeks. If truncation in either window makes them incomparable, mark `partial`. Channel totals describe observations within the stated scope, not totals across the entire internet.

Each speed sample must include at least 5 matched videos with actual first-24h snapshots. This minimum is a v0.1 quality threshold to prevent a single video from dominating; it does not mean the sample is statistically sufficient. Snapshot tolerance is ±2 hours. Record actual observation durations and divide by the corresponding durations; match format and channel scale as closely as possible between batches. Videos not yet 24 hours old cannot be compared with mature 24-hour performance. If there are no matched samples, use null.

**Update definitions:**

`content_updates14` counts only deduplicated versions released in the last 14 complete UTC days that change gameplay content or goals. Announcement edits, small fixes, discounts, and code releases do not count; record these activities in diagnostics. If the game has not been public for 14 days or records are incomplete, use `partial`/`not_applicable`; do not treat “has not existed for 14 days” as 0.

Let the public release date of the most recent valid update be U. `post_update_baseline` compares U+2, U+3, U+4 with U-5, U-4, U-3 (a seven-day offset). Each comparison day must meet coverage requirements. First aggregate by hour, then take the median of the hourly values across each group of three days and calculate the ratio. If an event continues throughout the observation window, mark it as a confounder; if it clearly cannot be separated, use `partial`. If there is no valid update with a qualifying window, use null.

Do not call this number a “return rate” or claim that the update caused the increase.

## 5. Observational Metrics Also Require Fixed Tiers

The following allow only 0/25/50/75/100. Setting `status=observed` means “encoded after observation”; it is not an objective physical measurement. Reports must state whether coding was done by a human or an agent. Each item requires at least one locatable piece of actual evidence; promotional copy alone does not support a score. If observation was not possible, use unknown.

Choose the highest tier supported by the evidence. Multiple dimensions may cite the same video, but state distinct observed facts for each; the same “has gacha” fact cannot earn 100 on every item.

### core_loop (weight: 8)

0: Actual observation shows that core gameplay cannot be entered or the loop is continuously broken; this does not mean “never played.”
25: The action can be started, but there is clear evidence that the goal/feedback is unclear or repeatedly gets stuck at the same step.
50: One full round can be shown clearly: action → feedback → reward/failure → next goal.
75: In two rounds or two independent observations, the player can be seen completing the loop smoothly and entering the next round.
100: In addition to the 75 tier, short-term and medium-term goals can be observed connecting, and the player voluntarily tries again, rather than merely claiming the game is “addictive.”

Time to first reward in seconds is diagnostic; not every genre must give a reward within a minute.

### replay_depth (8)

0: Observation shows no repeatable interaction after the content ends, and the scope of the current version has been verified.
25: The content is repeatable, but only the same action and a numerical change have been seen, with no further variation to support it yet.
50: At least two different situations, goals, skill routes, or outcomes have been observed.
75: Three or more substantially different replay situations have been observed, and it is possible to explain why the player changes behavior.
100: In addition to the 75 tier, further skill, cooperation, creation, exploration, or progression is actually seen across rounds or days.

Entities, classes, and equipment can provide evidence, as can UGC, random scenarios, social interactions, and racing skills. A large number of names alone earns no credit.

### design_difference (9)

First check two genuinely similar games. 0: Evidence shows that the main interaction is entirely reused and lacks a discernible change in the current version; 25: the main change is packaging or theme; 50: there is one actual difference that changes gameplay or player experience; 75: the difference can be observed repeatedly through the complete core loop; 100: in addition to the 75 tier, multiple independent players/creators have produced different gameplay or content around that difference. If there is no comparison or only title similarity, use unknown.

This is not a legal determination of plagiarism and does not mean an imitation game cannot become a hit.

### decision_depth (8)

0: Complete observation shows that key decisions make no difference to outcomes; 25: a simple choice can be identified, but no tradeoff is visible; 50: at least two actual strategies/skills/choices change the outcome; 75: choices vary by phase/teammate/scenario, with tradeoffs under at least two different constraints; 100: multiple players can be verified as testing and adjusting choices and reviewing results.

Timing, routes, coordination, and skill count in action games; an economy system is not required. Record `distinct_decision_types` as an evidence summary.

### community_participation (7)

0: Valid observations repeatedly show problems that prevent normal participation/cooperation, with no positive participation examples; explicitly state the sample scope. 25: One independent player provides a real example of a choice/sharing/cooperation. 50: At least two independent players participate. 75: At least five, covering two forms of participation. 100: At least ten, covering three forms and spanning more than one day or sharing chain.

Forms include questions, strategy discussion, challenges, recruitment for cooperation, sharing creations, valuation, or UGC. Counts are observations within the frozen sample; do not claim community penetration or retention. If no player posts were found, use unknown rather than 0.

### shareable_moments (3)

0: Actual material fails to form an understandable event, and players/creators have explicitly reported this problem; 25: only a demonstrative moment is available, making repeatability hard to judge; 50: one clear moment that an ordinary player can reproduce or encounter can be located; 75: different players show two types of events or different outcomes from the same event; 100: multiple independent creators have already used these events to make different content.

Give timestamps and event descriptions; do not write “I think it would work well as a short video.” Large text and rare-drop promotions are not empirical evidence.

## 6. Scores, Coverage, and Missing-Data Bounds

For each item, weight w_i and score s_i (0–100) come from the tables and tiers above.

```text
K = sum of weights for observed/calculable items   # 0..100
A = Σ(known item w_i × s_i / 100)                  # known contribution, 0..100
observed_subscore = 100 × A / K                    # locally normalized score, when K>0
coverage = K / 100
score_bounds = [A, A + (100-K)]
```

The bounds represent theoretical lower and upper scores if all unknown items were 0 or 100; they are **not a 95% confidence interval or a hit-probability range**. If there are no usable items, the local score is null and the bounds are [0,100].

Provide the overall `score` only when K≥60, at least 3 groups have evidence, and `ccu_g7` is valid; otherwise use null and show the early structural assessment and bounds. Do not write “hit score 95” when only gameplay is available at 25 points of weight and its local score is 95.

Classification:

- `HIGH_POTENTIAL`: overall score ≥75, K≥80, and all six source categories were actually attempted.
- `WATCHLIST`: overall score ≥60, or a high score with insufficient evidence to enter the previous category.
- `LOW_PRIORITY`: overall score 45–59.9.
- `WEAK_CURRENT_EVIDENCE`: overall score <45.
- `EARLY_CANDIDATE`: no comparable overall score, but at least one of C/D/V has an observed partial score ≥65.
- `INSUFFICIENT_EVIDENCE`: cannot make a substantive potential assessment.
- `IDENTITY_UNRESOLVED`: the subject has not been identified; do not score it.

Classification indicates research priority, not an investment, website-building, or purchasing decision. Early candidates may continue to be observed; they need not first reach 15 channels, 3000 CCU, or 7 days of history to enter the pool.

`evidence_sufficiency=HIGH/MEDIUM/LOW` is tiered using K≥80/60/lower. It must be shown alongside collection status, source quality, and conflicts. It is not a probability that the sources are genuine.

## 7. Counterevidence, Risks, and Limitations

A 70% drop after a one-day peak is not a universal failure label; the denominator for an event peak can mislead. Check whether the ordinary baseline for the same weekday is still rising. This version does not retain hard thresholds such as “must retain 50% after a peak” or “an update peak must be 50% higher.”

Disclose paid promotion, dependence on a single creator, time zones, holidays, school breaks, coordinated promotion by groups of developers, multiple sources reusing the same data, and selection bias in content samples. An anomaly does not mean cheating.

The old 60-sample success definition already included sharing/search characteristics, creating selection and hindsight bias. Do not use the same characteristics again to prove the accuracy of your own predictions. Differences in scale across years also require recalibration.

If the user requests new weights, save them as a new model version and preserve the old output; do not adjust the default rules while evaluating a game in this run so that it receives a higher score.
