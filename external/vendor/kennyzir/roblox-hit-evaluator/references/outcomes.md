# Freeze Predictions and Verify Subsequent Outcomes

## Define "Hit" First, Then Observe Results

A "hit" involves at least two distinct questions: whether a game exhibits clear and sustained growth, and whether it reaches a large scale. This version records them separately; doubled metrics for small-scale games cannot be passed off as platform-level massive hits.

The following targets are working definitions for this version, not official Roblox standards or proof of statistical thresholds from legacy research.

| Label | Definition in this Version | Purpose |
|---|---|---|
| sustained_breakout_30d (Primary Label) | Within 30 full UTC days after freezing, at least 3 consecutive eligible days with daily median CCU ≥ max(10000, 3 × last full day median CCU before freezing) | Evaluate sustained growth; does not equal 100k-level scale |
| scale_hit_30d | Within the same window, 3 consecutive eligible days with daily median CCU ≥ 100,000 | Separately evaluate 100k-level sustained scale |
| peak_100k (Diagnostic) | CCU ≥ 100,000 actually observed in snapshots within the same window | Distinguish temporary event spikes from sustained scale; not observed does not equal did not happen |

Each eligible day requires ≥ 18 distinct hour buckets, with the longest continuous missing gap ≤ 4 hours. Intra-hour data is aggregated by median first to avoid bias from dense sampling during events.

The window starts at the next UTC midnight following the prediction cutoff time and covers 30 full days. It is not substituted with "exactly 720 hours post-prediction"; specific start/end timestamps must be output.

When no reliable baseline exists, the primary label threshold is `null`, and no relative growth target is manufactured. Scale labels can still be tracked; the prediction vote is `ABSTAIN`. Users may explicitly specify targets, but these must be frozen before this evaluation and use a new version—standards cannot be changed after results emerge.

## Prediction File

The `scored.json` output by `evaluate.py score` includes sub-objects for prediction: version, game ID, data_as_of, baseline, targets, sampling rules, score, coverage, POSITIVE/NEGATIVE/ABSTAIN, and hash. The file uses non-overwriting writes.

The hash only checks whether the file has been altered; it is not a trusted timestamp or proof against malicious rewriting. With a real repository, files can be committed as time records upon user authorization, but automatic commit/push is not performed by default.

In this version, POSITIVE corresponds only to HIGH_POTENTIAL; high coverage with score < 45 is NEGATIVE; all others are ABSTAIN. These are not probabilities. Different targets cannot be merged into a single "hit rate".

## How to Re-evaluate at 7 / 14 / 30 Days

Re-evaluation is a new research run that requires external scheduling or user re-triggering. The Skill itself is not persistent and does not guarantee automatic future execution. At 7/14 days, intermediate states are provided; failing to reach 30 days is not treated as failure.

Read the original prediction, merge subsequent actual snapshots for the same Universe, and run with the new review cutoff time:

```bash
python "<SKILL_DIR>/scripts/evaluate.py" review "<ORIGINAL_RUN>/scored.json" "<HISTORY_JSONL>" --as-of "<REVIEW_UTC>" --out "<NEW_REVIEW_DIR>/review.json"
```

Statuses:
- `HIT`: Observed 3 consecutive eligible days meeting the freeze threshold; can be confirmed early. When calculating complete 30-day cohort metrics, it is still processed as a matured cohort.
- `NOT_HIT`: Window expired, eligible data exists for all 30 days, but no sequence met the target.
- `PENDING`: Window has not ended and no qualifying streak has been observed yet.
- `INCOMPLETE`: Window ended but data is missing; continuous 3 days that might have occurred within data gaps cannot be marked as failure.
- `UNAVAILABLE`: No frozen baseline exists, primary label cannot be verified.

`peak_100k=NOT_OBSERVED` only indicates it was not sampled, and cannot serve as evidence that an instantaneous peak did not occur.

Frozen scoring uses only data collected at that time. Data backfilled later can only be used for outcome re-evaluation and cannot quietly overwrite missing items to claim predictive accuracy.

## Evaluating Rule Utility Across Multiple Games

Fully retain candidates entering the pool, including unselected ones; do not only review successful recommendation cases. Deduplicate by Universe and freeze timestamp; multiple predictions for the same game are grouped and handled together, not treated as independent samples to artificially boost sample size.

Cohorts are partitioned by prediction timestamp into training/tuning and subsequent validation. The old 60 samples can be used for hypothesis generation, but cannot simultaneously serve as an independent test set. 2026 samples are reported separately from the previous two years, paying attention to sampling and data leakage.

Output at least:

```text
eligible_matured_predictions
positive_predictions / negative_predictions / abstentions
observable_outcomes / incomplete_outcomes
TP / FP / FN / TN
precision = TP / (TP+FP)                  # denominator 0 => null
recall_within_scored_cohort = TP/(TP+FN)  # not total Roblox recall
abstention_rate
coverage_rate
precision_at_k for a frozen same-day ranked pool
lead_time_days = timestamp when freeze condition first met - prediction timestamp
```

Subsequent hits among ABSTAIN items are reported separately as "pending candidate hits" rather than hidden. Only by continuously tracking non-recommended/low-score candidates can false negatives be detected. Do not exaggerate success rates with small samples; provide numerators, denominators, and necessary confidence intervals.

Consider probability calibration only when sufficient, time-separated forward actual outcomes are available. Do not use hardcoded logistic functions to turn a score of 80 into 80% or 90%. This version does not automatically train, update weights online, or introduce machine learning platforms.

Each misjudgment review records only: what the evidence was at the time, what happened later, whether it was missing data / wrong metric scope / rule error / unpredictable event, and specifically which rule to change in the next version. Do not replace verification with hindsight narratives.
