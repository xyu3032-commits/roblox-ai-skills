---
name: roblox-balance-spreadsheet
description: Builds, recalculates, and validates spreadsheet-driven Roblox game balance; use it when designing or changing combat curves, economy prices, upgrade growth, progression pacing, or the balance tables consumed by Luau code.
---

## When to Use

Use this skill before implementing a new economy or combat system, when changing an existing progression curve, and before shipping any change to damage, health, prices, income, rewards, or unlock requirements.

Apply it when a request sounds subjective: “make the next weapon feel stronger,” “reduce the early grind,” or “players finish too quickly.” Translate that request into measurable targets, update the authoritative table, recalculate dependent values, and verify the resulting behavior in Roblox Studio.

The deliverable is a reviewable balance model plus generated game data, with evidence that the shipped values reproduce the model. A visually plausible spreadsheet is insufficient. Numbers must be recalculated, not eyeballed.

If the project already has a balance workbook, exporter, economy service, or profile system, extend those systems. Preserve established identifiers and saved progression unless the task explicitly includes migration.

## Core Principles

- **Use one authoring source.** Keep editable balance inputs in one versioned workbook or equivalent structured table. Export a generated ModuleScript that gameplay reads. Generated files are build artifacts and must not be edited independently. Calculated workbook views and generated Luau may duplicate values mechanically; they must not become competing authoring sources.
- **Define units and timing.** Label damage per hit, shots per second, seconds between shots, currency per second, and seconds per unlock. State whether the first hit occurs immediately, whether production ticks discretely, and whether a price is paid before its benefit begins.
- **Calculate discrete outcomes.** Average DPS does not determine actual kills. Round required hits upward, model magazines and reloads, and examine relevant health breakpoints. Currency rounding, payout ticks, and unlock prerequisites also change results.
- **Make assumptions visible.** Separate base parameters from derived values. Record accuracy, active play fraction, travel time, reward frequency, and purchase order. Never hide a pacing correction in an undocumented multiplier.
- **Use explicit acceptance budgets.** Unless the project specifies otherwise, require zero invalid rows, exact agreement for exported integers, and deterministic model agreement within one production tick. Treat percentage tolerances later in this skill as starting project policies, not Roblox platform guarantees.
- **Treat 86 minutes as a reference anchor.** A full progression around 86 minutes to maximum is a proven pacing anchor for tycoon-style games. Use it as a starting hypothesis for a comparable loop, with explicit assumptions. It does not establish the ideal length for every Roblox game or predict retention by itself.
- **Keep authority on the server.** The server chooses prices, rewards, cooldowns, and unlock eligibility from its loaded balance data. Clients may display replicated values and request actions. A client-provided price, damage result, or completion claim is never authoritative.
- **Version the model.** Associate each export with a balance version, source revision, and exporter version. Record which version a playtest used. A useful result must be reproducible after another balance edit.

## Workflow

1. **Establish the balance contract and baseline.**

   Inspect the existing gameplay loop, save schema, purchase handling, combat calculation, and UI formatting. Locate every place that embeds a relevant number. Identify whether boosts, game passes, offline earnings, premium purchases, or random rewards affect the requested curve.

   Write a compact contract before editing. For example: ten sequential upgrades; starting production of 10 currency/second; no offline earnings; no boosts; no optional spending; immediate production increases after purchase; approximately 86 active minutes to maximum. For combat, specify target health bands such as 100, 250, and 1,000 HP, plus supported armor and resistance rules.

   Preserve a baseline export and its calculated results. State the intended change numerically: “reduce median time to upgrade four from 15 to 12 minutes while keeping completion between 80 and 90 minutes.” If requirements are incomplete, document working assumptions and continue with reversible modeling.

2. **Create tables with stable identifiers and explicit units.**

   Use separate tables for weapons, targets, upgrades, and pacing scenarios. Suggested weapon columns are `Id`, `DamagePerHit`, `IntervalSeconds`, `MagazineSize`, `ReloadSeconds`, `PriceCurrency`, and role. Suggested upgrade columns are `Id`, prerequisite, purchase cost, resulting income, and unlock condition.

   Keep derived columns visibly separate: sustained DPS, hits to kill, TTK, cost per DPS, payback seconds, cumulative spending, and cumulative unlock time. Store numeric values as numbers, not strings containing suffixes such as `1.2K`.

   Give every row a stable machine identifier such as `drill_03`. Display names may change without changing identifiers. Store explicit upgrade order instead of relying on alphabetical sorting. Include a units note and a rounding policy in the workbook.

   Establish reasonable project bounds. For an initial economy, a cap of 10^12 currency for balances and individual prices leaves ample room below Luau's exact-integer boundary. Raise it only after reviewing arithmetic, formatting, persistence, and purchase validation together.

3. **Calculate combat curves and health breakpoints.**

   For a simple weapon with damage `D` and interval `I`, use `DPS = D / I`. Against health `H`, calculate `hits = ceil(H / D)`. If the first hit lands at time zero, `TTK = (hits - 1) * I`. Add acquisition delay, windup, or projectile travel separately when the measurement includes them.

   Example: at 100 HP, a 20-damage weapon firing every 0.25 seconds has 80 DPS, requires five hits, and kills in 1.00 second. A 45-damage weapon firing every 0.60 seconds has 75 DPS, requires three hits, and kills in 1.20 seconds. A 50-damage weapon firing every 0.80 seconds has only 62.5 DPS but kills in 0.80 seconds. The health breakpoint explains the result.

   For magazine size `M` and reload duration `R`, define the reload convention first. If reload begins immediately after the last shot and the next shot fires when reload finishes, use:

   `sustained DPS = M * D / ((M - 1) * I + R)`

   For finite TTK with that convention, let `n = ceil(H / D)` and `q = floor((n - 1) / M)`. Then:

   `TTK = (n - 1 - q) * I + q * R`

   If the game waits an additional firing interval before reloading, model that delay explicitly. Do not reuse the formula unchanged.

   Calculate results against every intended health band and around thresholds: health equal to damage, one point above it, and one point below the next multiple. For misses and critical hits, use an explicit simulation or probability model; replacing damage with expected damage can misrepresent expected TTK.

4. **Compare cost against useful power.**

   Add `price / DPS`, `price / effective health`, or another role-appropriate ratio. For upgrades, calculate marginal efficiency: `additional cost / additional benefit`. For income producers, calculate payback time as `cost / additional currency per second`.

   Example: a 1,200-currency upgrade that increases income from 10 to 20 per second has a 120-second payback time. A 3,600-currency upgrade increasing income from 20 to 40 has a 180-second payback time. These calculations describe the benefit of buying now; they do not automatically equal total unlock time when the player carries savings or spends elsewhere.

   Flag an adjacent-tier increase greater than 15% in cost per intended power unit unless the design calls for diminishing returns. Flag a nominal upgrade that reduces its primary metric. Inspect any option that costs more while being no better across all relevant metrics and unlock conditions; it may be dominated.

   Compare within roles before flattening everything into one score. Range, area damage, control, survivability, and burst windows can justify different DPS efficiency. Quantify those benefits where possible and record exceptions. Do not silently inflate a vague “power score” until an expensive item looks acceptable.

5. **Choose growth formulas and calculate affordability.**

   For geometric upgrade costs, use zero-based index `k`:

   `C(k) = ceil(C0 * r^k)`

   With `C0 = 100` and `r = 1.25`, the first five costs are 100, 125, 157, 196, and 245. For `n` purchases, the unrounded geometric total is `C0 * (r^n - 1) / (r - 1)` when `r` differs from 1. Sum the rounded row costs to get the actual payable total. For `r = 1`, the unrounded total is `n * C0`.

   Compare cost growth with income growth. If cost grows by 1.25 per tier and income grows by 1.15, waiting time grows approximately by `1.25 / 1.15`, or 1.087 per tier, before other effects. Across 20 tier intervals, that becomes roughly 5.3 times the initial wait. Small ratio changes accumulate.

   Prefer explicit exported rows even when formulas generate them. This makes caps, rounding, and approved exceptions reviewable. Use a piecewise curve if onboarding needs fast purchases followed by slower progression. Validate the boundary between pieces for accidental spikes.

   When a target wait is known, solve backward: `cost = starting wallet + net income rate * target wait`, assuming no intervening transactions. Round using the game's purchase rule, then recalculate the achieved wait. A smooth-looking price curve is not evidence of smooth pacing.

6. **Build and recalculate a complete unlock timeline.**

   The following deterministic tycoon scenario reaches maximum in exactly 5,160 seconds, or 86 minutes. Each purchase consumes the full accumulated wallet, doubles production immediately, and starts the next interval with zero currency. Starting income is 10 currency/second.

   | Upgrade | Income before purchase / second | Cost | Wait seconds | Cumulative minutes |
   | --- | ---: | ---: | ---: | ---: |
   | 1 | 10 | 1,200 | 120 | 2 |
   | 2 | 20 | 3,600 | 180 | 5 |
   | 3 | 40 | 9,600 | 240 | 9 |
   | 4 | 80 | 28,800 | 360 | 15 |
   | 5 | 160 | 76,800 | 480 | 23 |
   | 6 | 320 | 192,000 | 600 | 33 |
   | 7 | 640 | 422,400 | 660 | 44 |
   | 8 | 1,280 | 921,600 | 720 | 56 |
   | 9 | 2,560 | 2,150,400 | 840 | 70 |
   | 10 | 5,120 | 4,915,200 | 960 | 86 |

   The final production rate is 10,240 currency/second. These prices derive from target waits and are not a single geometric cost sequence.

   This model assumes immediate purchases and uninterrupted income. If income is earned only during active work and players are productive 80% of the time, unchanged prices imply approximately `86 / 0.8 = 107.5` elapsed minutes. Travel, optional spending, and collection delays require their own adjustments. Do not apply an activity discount to truly passive income.

   For a general purchase sequence, carry wallet state forward. Calculate `wait = max(0, cost - wallet) / netIncome`, advance time, collect income, pay the cost, and apply the benefit. A positive unmet cost with zero or negative net income is an unreachable unlock. If production arrives in one-second ticks, simulate those ticks or solve using the actual tick phase and payout schedule.

   As initial review thresholds, flag a single wait exceeding twice the previous wait, a final unlock consuming over 25% of total progression time, or any unplanned backward movement in expected purchasing order. Exceptions require a stated design reason.

7. **Run sensitivity scenarios before accepting the curve.**

   Calculate at least baseline, slower, and faster scenarios. Include active earning at 80% and 100% where relevant, a 25% income boost, and a recurring optional sink if the game includes one. Record time to the first purchase, first meaningful feature, midpoint, and maximum.

   For stochastic rewards, use the actual reward distribution and eligibility rules. Record the random seed and sample count. Start with 1,000 simulated runs and report median and 10th/90th percentiles; increase the count if those estimates remain unstable across seeds. An expected reward rate alone cannot reveal long unlucky waits.

   Tie acceptance to the intended audience. A sample policy is a first purchase within two active minutes, a baseline completion window of 80–90 minutes, and a 90th-percentile completion below 120 minutes. Treat these as project targets to confirm, not platform requirements. Compare simulated strategies when players can choose between upgrades.

8. **Export one authoritative runtime table.**

   Recalculate the workbook using a spreadsheet engine before exporting. A library that reads or writes formula cells may preserve stale cached results without evaluating formulas. Fail the export if calculated values are missing, stale, or inconsistent with independently checked examples.

   Export gameplay inputs into a generated ModuleScript. Validate unique identifiers, required fields, finite numbers, positive costs, valid references, and explicit ordering. Reject formula errors, blanks converted to zero, duplicate rows, and truncated exports.

   Place public balance data in `ReplicatedStorage` when both UI and server need it. Put server-only reward logic or hidden configuration in an appropriate server container. Shared public prices do not weaken server authority when the server independently selects and validates them.

   Make code changes alongside the generated data so gameplay stops using replaced constants. Search for old values and alternate tables. Include a version field and deterministic export formatting so a reviewer can inspect the actual changes.

9. **Review consequences and prepare a reversible release.**

   Summarize changed rows, changes in predicted TTK, changes in unlock times, and affected player cohorts. Check existing owners, partially completed upgrades, saved currency, and previously unlocked content. Explicitly decide whether changed prices affect only future purchases.

   Preserve the previous balance export. A rollback may also require handling newly saved progression; restoring a table alone does not undo granted items or spent currency. Keep data migration separate unless it is necessary for the requested change.

## Luau Patterns

Generate a ModuleScript named `Balance` in `ReplicatedStorage`. This compact example contains the complete ten-upgrade curve above. Freeze the nested tables as well as the outer table because `table.freeze` is shallow.

```luau
-- ReplicatedStorage/Balance; generated, do not edit manually.
local costs = table.freeze({
    1200, 3600, 9600, 28800, 76800,
    192000, 422400, 921600, 2150400, 4915200,
})

local weapons = table.freeze({
    needle = table.freeze({ Damage = 20, Interval = 0.25 }),
    cannon = table.freeze({ Damage = 45, Interval = 0.60 }),
    hammer = table.freeze({ Damage = 50, Interval = 0.80 }),
})

return table.freeze({
    Version = "balance-example-1",
    StartingIncome = 10,
    IncomeMultiplier = 2,
    UpgradeCosts = costs,
    Weapons = weapons,
})
```

Use Roblox services to load the generated table and compute a discrete combat preview. This preview assumes no armor, misses, reloads, or travel time. Gameplay must use the same damage rules before its results can be compared with this calculation.

```luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Balance = require(ReplicatedStorage:WaitForChild("Balance"))

local function combatPreview(weaponId: string, health: number)
    assert(health > 0 and health < math.huge, "Invalid health")
    local weapon = Balance.Weapons[weaponId]
    assert(weapon ~= nil, "Unknown weapon")
    local hits = math.ceil(health / weapon.Damage)
    return weapon.Damage / weapon.Interval,
        (hits - 1) * weapon.Interval
end

local dps, ttk = combatPreview("needle", 100)
print(Balance.Version, dps, ttk) -- 80, 1
```

Run this deterministic audit from a Script in `ServerScriptService`. It reads the same generated values as gameplay and independently verifies the pacing fixture. Keep this check in development tooling; a deliberate future curve change should update its approved expected result.

```luau
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Balance = require(ReplicatedStorage:WaitForChild("Balance"))

local income = Balance.StartingIncome
local elapsed = 0
assert(#Balance.UpgradeCosts == 10, "Unexpected upgrade count")

for level, cost in ipairs(Balance.UpgradeCosts) do
    assert(cost == cost and cost > 0 and cost < math.huge)
    assert(cost % 1 == 0, "Cost must be an integer")
    assert(income > 0 and income < math.huge)
    elapsed += cost / income
    income *= Balance.IncomeMultiplier
    print(level, cost, elapsed)
end

assert(math.abs(elapsed - 5160) < 0.001, "Pacing drift")
assert(income == 10240, "Final income drift")
```

In purchase handling, read the next cost from this table using the player's server-owned progression. Validate prerequisites and available funds, then deduct funds and advance the level without yielding between validation and mutation. If the existing architecture can yield or process transactions concurrently, use its transaction queue or lock. Integrate with the existing profile service rather than introducing a second wallet.

A remote request should express intent, such as purchasing the next upgrade. The server determines the row and price. Apply request throttling, reject malformed arguments, and publish the resulting authoritative state for UI refresh.

## Platform Pitfalls

- **Editor fields can clamp values.** Edit-time field limits in some editors or plugins clamp entered values. After entering a large value, read back the stored value and compare it with the design value. Repeat after saving and reopening the place. Inspect any conversion into attributes, value objects, or plugin configuration, not only the visible input field.
- **Displayed precision can conceal changes.** A label showing `1.2K` cannot prove whether the price is 1,200 or 1,249. Compare raw values during verification. Keep display abbreviations out of purchase arithmetic.
- **Luau numbers have finite precision.** Consecutive integers are exactly representable only through `2^53 - 1`. Multiplication can cross that boundary before a final cap is applied. Validate intermediate values and avoid unchecked exponential growth. Reject NaN and infinity at input boundaries.
- **Scheduler time is not economy time.** A loop that assumes every `task.wait(1)` takes exactly one second can underpay during delays. Base accrual on measured elapsed time, preserve fractional remainder where needed, and define a catch-up policy. A production tick model must match that policy.
- **Reward ordering changes TTK and pacing.** Define whether a kill reward arrives before a simultaneous purchase, whether damage resolves before healing, and whether an upgrade affects projectiles already in flight. Spreadsheet assumptions must match implementation ordering.
- **Replication adds delay.** A client may briefly display stale funds. Resolve affordability on the server and update UI from authoritative results. Measure display latency separately from the economic calculation.
- **ModuleScript state can be mutated.** Requiring a module returns shared state within its execution environment. Freeze generated configuration or enforce immutability. Clients and servers have separate environments; a shared location does not make their mutable state synchronized.
- **Saving is not a purchase calculation.** Avoid DataStore writes on every income tick. Follow the game's established persistence and session ownership design. Test reconnects so stale saved data cannot duplicate purchases or erase completed upgrades.

## Verification

Prove the model, export, runtime integration, and player experience separately.

First, recalculate the workbook and independently verify representative rows: the first purchase, a middle purchase, the final purchase, and every piecewise boundary. Confirm the example curve totals 5,160 seconds. Check combat at damage thresholds and across reload boundaries. Require exact equality for integer outputs and document any floating-point tolerance.

Second, compare exported values against the recalculated source. Require all identifiers and row counts to match, integer prices to match exactly, and no missing references. Verify the generated version in Studio's Output window. Read back any editor-entered settings after saving and reopening, especially large prices or multipliers.

Third, run Studio's server/client testing with at least two clients. Exercise simultaneous purchase requests, repeated requests, insufficient funds, maximum level, and reconnect behavior. Confirm the server selects the price and grants each purchase once. Check that one player's transaction does not change another player's wallet or balance configuration.

Use a development harness to start near late-game purchases and health breakpoints. Keep its controls server-side and restricted to development. An accelerated economy can check ordering and arithmetic, but it does not establish real perceived pacing. Run a deterministic accrual check over five minutes and require credited income to match the defined elapsed-time or tick policy within its rounding budget.

For combat, record authoritative damage event timestamps. Compare first-damage-to-lethal-damage duration with the modeled TTK; measure input-to-first-hit separately. Allow at most one configured simulation step of timing difference in a controlled test, then investigate larger differences rather than widening tolerance automatically.

Finally, play on a representative mobile device and a desktop client. Check abbreviated prices, purchase feedback, low-frame-rate behavior, and network-delayed UI. Perform at least one unaccelerated baseline progression run for a major economy revision, recording purchase timestamps and optional spending. Investigate milestone deviations above 5% before approving the curve, separating player decisions from calculation errors. Record observed results and limitations alongside the balance version.

## Tuning Checklist

- [ ] One versioned source owns editable balance inputs; generated tables are reproducible.
- [ ] Units, purchase order, timing conventions, and rounding rules are explicit.
- [ ] Formulas were recalculated using an engine that evaluates them.
- [ ] DPS, health breakpoints, reloads, and TTK match actual combat rules.
- [ ] Cost-versus-power and marginal returns have no unexplained regressions.
- [ ] Rounded upgrade costs, cumulative spending, and unlock times are recomputed.
- [ ] The 86-minute anchor is accepted or replaced with an explicit target.
- [ ] Activity assumptions, boosts, sinks, and random rewards have scenarios.
- [ ] Invalid numbers, unreachable unlocks, and unintended wait spikes fail validation.
- [ ] Stored editor values match design values after save and reopen.
- [ ] Server purchase logic consumes the exported table and owns transactions.
- [ ] Studio, multiple-client, persistence, and representative-device checks passed.
- [ ] Results include the balance version, expected outcomes, observed outcomes, and rollback implications.
