---
name: roblox-monetization-pricing-playbook
description: A practical, numbers-first playbook for pricing Roblox experiences, handling sales, and preparing a compliant launch.
---

## Purpose

Use this playbook to choose what to sell, set initial prices, measure results, and check launch readiness.

Treat prices and experiments as hypotheses. Use real player behavior to decide what to change.

Check current Roblox Creator Hub and DevEx documentation before relying on platform rules, fees, eligibility, or payout details.

## 1. Choose the product type

| Player receives | Use | Typical examples | When this is the wrong choice |
|---|---|---|---|
| A repeatable or consumable benefit | Developer Product | Coins, extra lives, temporary boosts, revives | Wrong for a permanent unlock the player should retain |
| A one-time permanent unlock | Game Pass | VIP access, a permanent inventory slot, a permanent ability | Wrong for items players should buy repeatedly or consume |

- [ ] Confirm the benefit matches the product type before publishing.
- [ ] Explain clearly whether a purchase is permanent, temporary, or repeatable.
- [ ] Do not sell the same entitlement through conflicting product types without a clear reason.
- [ ] Do not promise a benefit that the game cannot reliably deliver.

### Developer Product receipt handling

`ProcessReceipt` can be called again for the same purchase. Make receipt processing idempotent.

- Store processed `PurchaseId` values durably.
- Grant the benefit only if that purchase ID has not already been granted.
- Record the grant before returning `PurchaseGranted`.
- Return `NotProcessedYet` if the grant cannot be safely completed.
- Test retries, server restarts, and failed data writes before launch.

### Regional pricing

Regional pricing may be available for eligible items and experiences. Check current Creator Hub documentation for eligibility, setup, and how displayed prices work.

- [ ] Confirm the price players see in each supported region.
- [ ] Check that regional prices preserve the intended value and progression balance.
- [ ] Do not assume a single displayed Robux price means every player pays the same local amount.
- [ ] Recheck analytics and player reports after enabling regional pricing.

## 2. Build a pricing ladder

Start with a spread of prices so players can choose between a small trial, a useful purchase, and a high-value option.

| Role | Starting price anchors | Suitable examples |
|---|---:|---|
| Impulse | 49, 99 | Small currency pack, one revive, short boost |
| Core | 149, 199, 399 | Useful bundle, larger currency pack, repeatable convenience |
| Whale | 799, 1499 | Large pack, premium bundle, high-volume convenience |

These are test anchors, not guaranteed market rates. Check the value players receive and the economy's ability to support each price.

- [ ] Give each tier a distinct amount of value.
- [ ] Never price every offer the same; make the choice between offers meaningful.
- [ ] Use charm pricing selectively. Prices such as 99 or 199 can feel like a smaller step than 100 or 200.
- [ ] Do not rely on charm pricing to hide poor value or unclear contents.
- [ ] Set a clear entry offer for a player who has never purchased.
- [ ] Keep core progression achievable without spending.
- [ ] Avoid making the first purchase require a large commitment.

### Anchor and decoy

Show a small, core, and large option together when the comparison helps players judge value.

Example:

| Offer | Price | Amount | Amount per Robux |
|---|---:|---:|---:|
| Small | 99 | 500 coins | 5.05 |
| Core | 199 | 1,200 coins | 6.03 |
| Large | 399 | 2,800 coins | 7.02 |

The small tier establishes an entry point. The large tier can make the core option easier to compare. A decoy should still be a real, honestly described offer; do not make it intentionally misleading.

- [ ] Show total contents and any limits before purchase.
- [ ] Check that the amount-per-Robux comparison uses the same unit and excludes no hidden cost.
- [ ] Make sure each tier has a reason to exist.

## 3. Robux economics and DevEx

These are planning references, not current guarantees. Verify official rules before making financial decisions.

- The creator share of in-experience sales is commonly cited as 70%, with the platform taking 30%; commonly cited — verify against official Roblox Creator Hub / DevEx docs before relying on it; rates and thresholds change.
- The DevEx conversion rate is commonly cited around US$0.0035–US$0.0038 per earned Robux; commonly cited — verify against official Roblox Creator Hub / DevEx docs before relying on it; rates and thresholds change.
- The DevEx minimum cash-out threshold is commonly cited as 30,000 earned Robux; commonly cited — verify against official Roblox Creator Hub / DevEx docs before relying on it; rates and thresholds change.

Understand what each balance represents:

- Earned Robux and purchased Robux are not interchangeable for DevEx eligibility.
- Do not calculate cash-out value from a player's purchase price for Robux.
- Premium payouts are a separate line from item sales. Review current program details and track them separately.
- Fees, eligibility, exchange rates, and thresholds can change. Use current official documentation for forecasts and reporting.
- Keep gross sales, platform deductions, earned balances, and payouts as distinct records.

## 4. Test prices with controlled experiments

Change one variable at a time. If price, item contents, placement, and artwork all change together, the result will not tell you which change mattered.

### Experiment setup

1. Write down the hypothesis, such as: “A lower entry price will increase revenue per DAU.”
2. Select one item and one price change.
3. Keep placement, description, contents, and promotion consistent during the comparison.
4. Split comparable players into groups where your setup allows it.
5. Set the test window in advance. Run for at least seven days to cover weekday and weekend patterns; seek at least 1,000 eligible players per variant where traffic allows.
6. If traffic is lower, run longer and report the result as uncertain rather than treating a small sample as conclusive.
7. Compare revenue per daily active user (revenue per DAU) and purchase conversion. Use raw sales as context, not the deciding metric.
8. Check refunds, repeat purchases, retention, and player complaints for harmful effects.

These sample and runtime targets are practical starting points, not statistical guarantees. Consider seasonality, updates, and unusual traffic before making a decision.

### Results template

| Variant | Price | Eligible players | Buyers | Conversion | Revenue | Revenue per DAU | Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| Control |  |  |  |  |  |  |  |
| Test |  |  |  |  |  |  |  |

### Avoid false winners

- Do not stop a test as soon as one variant looks ahead.
- Do not repeatedly check results and stop at a favorable moment.
- Do not run overlapping tests on the same offer unless their effects can be separated.
- Do not compare different traffic sources or event periods as if they were equivalent.
- Roll out a winner gradually, then monitor revenue per DAU, conversion, retention, and support reports.
- Keep the previous price and results recorded so you can revert if the rollout changes player behavior.

## 5. First-purchase offers, bundles, and limited-time offers

A first-purchase offer should make trying the purchase easy while keeping its contents and ongoing value clear.

- Start with a modest discount, such as 10–20%, and test whether it improves revenue per DAU.
- Make the standard price and offer price easy to understand.
- Do not use a fake discount, inflated reference price, or a misleading “was” price.
- Do not imply that an offer is exclusive if the same offer is always available elsewhere.
- Avoid making a paid offer necessary to complete normal progression.

### Bundle math example

Suppose a bundle contains a boost normally sold for 99 Robux and a cosmetic normally sold for 149 Robux.

- Separate reference total: 99 + 149 = 248 Robux.
- Bundle price: 199 Robux.
- Difference: 49 Robux, or about 20% off the reference total.
- Show both contents and the basis for the comparison. Confirm each item is actually available at its stated separate price.

### Limited-time offer rules

- Use a countdown only when the offer really ends at that time.
- State the end time and time zone clearly.
- Do not reset timers to create false urgency.
- Do not repeatedly relaunch a supposedly one-time offer as if players have one last chance.
- Keep the offer understandable on small screens and before the purchase prompt.

## 6. Tax, DevEx, and minor sellers

Eligibility and payment processes can change. Read current DevEx, Creator Store, and payment-provider documentation before applying.

- DevEx has age and account eligibility requirements (a minimum age of 13 is commonly cited — verify the current rule and required account status in official DevEx docs).
- For minors, involve a parent or guardian in understanding eligibility, payment setup, and required documentation.
- Do not use someone else's account to bypass age rules.
- Creator Store seller accounts require identity verification and have minimum-age eligibility (18+ is commonly cited for selling avatar items — verify current requirements before publishing or selling assets).
- Roblox or its payment provider may request tax forms, such as a W-9 for US persons or a W-8BEN for non-US persons. Follow the current provider instructions for the correct form.
- Keep records of sales, fees, payouts, receipts, asset expenses, and tax documents.
- Income may be taxable. This is not tax advice; consult a qualified professional and current official documentation.
- Do not hide income or provide false account, identity, or tax information.

## 7. Common pitfalls

- Pricing by intuition without tracking conversion and revenue per DAU.
- Changing multiple offer details during a price test.
- Making every offer the same price or giving tiers unclear value differences.
- Calling a temporary consumable a permanent unlock, or selling a permanent unlock as a repeatable product.
- Granting a Developer Product before recording its receipt, which can create duplicate benefits.
- Assuming DevEx conversion applies to all Robux balances.
- Treating Premium payouts as ordinary product sales.
- Using fake discounts, misleading timers, or unclear bundle comparisons.
- Making core progression frustrating to pressure players into purchases.
- Publishing regional prices without checking how they affect player expectations.
- Forecasting income with old platform rates or thresholds.
- Forgetting to monitor complaints, refunds, retention, and purchase errors after a price change.

## 8. Launch acceptance checklist

### Product and implementation

- [ ] Each offer uses the correct product type.
- [ ] Product descriptions state contents, duration, and permanence clearly.
- [ ] Developer Product receipt handling is idempotent and tested against retries.
- [ ] Purchase failure and data-store failure paths are handled safely.
- [ ] Prices and granted amounts match the live configuration.

### Pricing and measurement

- [ ] The ladder includes an accessible entry offer, a core option, and a higher-value option.
- [ ] Offers have distinct value and are not all priced identically.
- [ ] Any bundle comparison uses real, available standalone prices.
- [ ] Discounts and end times are honest and easy to understand.
- [ ] Analytics track eligible players, buyers, conversion, revenue, and revenue per DAU.
- [ ] A price test has one planned variable and a written decision rule.
- [ ] The rollout plan includes monitoring and a way to restore the prior price.

### Operations and compliance

- [ ] Regional pricing behavior and eligibility were checked in current official documentation.
- [ ] DevEx and Creator Store eligibility were checked against current official documentation.
- [ ] A minor seller has appropriate parent or guardian involvement.
- [ ] Tax forms and identity requirements are handled through the correct official process.
- [ ] Sales and payout records are retained.
- [ ] No purchase flow depends on misleading claims or pressure.