---
name: ai-balance-simulation
description: Use AI, spreadsheets, and Monte Carlo simulation to tune Roblox economies and combat systems, then convert validated results into pacing targets and server authoritative values for real game releases.
---

## When to Use

Use this skill when a Roblox project needs numerical decisions about progression, rewards, prices, combat, enemy difficulty, drop rates, or session pacing.

Typical situations include:

- Choosing weapon damage, attack speed, cooldowns, health, armor, enemy count, or time to kill.
- Setting prices for upgrades, tools, cosmetics, crafting materials, game passes, or consumable items.
- Estimating how many minutes a player needs to earn an upgrade.
- Comparing several reward curves or enemy scaling formulas.
- Detecting runaway inflation, dead currencies, excessive grinding, or progression walls.
- Testing whether a rare drop is exciting, frustrating, or economically destructive.
- Checking how balance changes affect new players, experienced players, free players, and paying players.
- Validating AI generated numbers before putting them into Roblox scripts or configuration modules.
- Testing whether a combat mechanic remains fair under lag, missed attacks, reconnects, server load, or malicious clients.
- Planning a staged release where a balance change starts with a small percentage of servers or players.

Use it before changing production values and after collecting enough playtest or live telemetry to calibrate the model. A simulation is useful when the game has uncertainty: variable enemy spawns, missed attacks, player choices, random drops, different session lengths, or several possible upgrade paths.

Use a smaller spreadsheet model for a simple deterministic system. For example, a fixed shop price and a fixed reward per match may only need a few formulas. Use Monte Carlo simulation when outcomes depend on random events or player behavior. Use both when possible: the spreadsheet makes assumptions visible, while the simulation shows the distribution of actual outcomes.

Do not use a simulation as a substitute for playtesting. It can identify likely problems and narrow the design space. It cannot measure whether an attack feels responsive, whether a reward feels satisfying, whether a visual effect communicates damage, or whether players understand a purchase.

## Core Principles

### 1. Balance player outcomes, not isolated constants

A damage value has meaning only in a combat context. A price has meaning only relative to income, spending opportunities, session length, and the player’s current goals.

Track outcomes such as:

- Time to defeat a common enemy.
- Time to defeat a boss.
- Damage taken per encounter.
- Probability of dying before reaching a checkpoint.
- Currency earned per minute.
- Time to afford the first, fifth, and tenth upgrade.
- Percentage of a session spent fighting, traveling, waiting, or browsing menus.
- Inventory value after one session, one day, and one week.
- Probability of receiving a desired rare item within a defined number of attempts.
- Difference between a new player and a player with the intended progression level.

The assistant should ask for these outcomes before proposing constants. If the user provides only “make the sword stronger,” identify the relevant measurable target and state the assumptions used.

### 2. Define pacing anchors before tuning formulas

Pacing anchors are target outcomes that give balance work a direction. They should be written in player-facing units.

Examples:

- A new player should defeat the first common enemy in 3 to 5 seconds.
- The first meaningful upgrade should take about 90 seconds of normal play.
- A standard encounter should consume 20% to 35% of a player’s health.
- A boss should take 45 to 90 seconds for a properly equipped group.
- A player should see a purchase opportunity every 3 to 7 minutes.
- A normal 20 minute session should produce enough currency for one major upgrade or several small upgrades.
- A rare 1% item should have a 90% chance of appearing within about 230 independent attempts, because `1 - (1 - 0.01)^230` is approximately 90%.
- The tenth upgrade should take longer than the first, while the increase should remain explainable to the player.

Write down the target percentile when it matters. “Players get the item in 100 runs” could mean the average is 100, the median is 100, or 90% of players get it by 100. Those are different requirements.

### 3. Treat AI numbers as proposals

An AI model can produce plausible looking values that are mathematically inconsistent, use mismatched units, or fail under edge cases. Every proposed value must be recalculated from the project’s formulas and assumptions.

For each AI proposal:

1. Extract the values into a structured table.
2. Record units and the source of each value.
3. Recompute derived values from primary inputs.
4. Compare the result with pacing anchors.
5. Run a sensitivity analysis.
6. Test extreme values and malicious inputs.
7. Review the proposed player experience in a real build.

If the AI says a weapon has 40 damage, 0.5 seconds per attack, and 120 DPS, verify the definition. If the attack interval is 0.5 seconds and every attack hits, the raw DPS is 80. If 120 is intended, another modifier must be stated. Keep raw damage, attack cadence, hit chance, critical chance, armor mitigation, and uptime as separate variables.

### 4. Keep a canonical model

Use one source of truth for each balance value. A spreadsheet, a versioned JSON document, or a Roblox ModuleScript can be the canonical model, but the choice must be explicit.

A useful canonical row includes:

| Field | Example |
|---|---|
| `id` | `IronSword` |
| `value` | `25` |
| `unit` | damage per successful hit |
| `source` | combat design sheet |
| `formula` | base damage plus upgrade bonus |
| `version` | `combat-v12` |
| `effectiveFrom` | release identifier |
| `owner` | design or engineering owner |
| `notes` | assumes 0.8 second attack interval |

Avoid copying the same number into a spreadsheet, a server script, a client script, and a shop UI. Duplicated values drift. The client can display a value received from the server or from a shared presentation configuration, while the server remains authoritative for the actual result.

### 5. Model distributions instead of averages

Average player behavior hides important failures. A model should usually produce a distribution and report at least:

- Mean.
- Median.
- 10th and 90th percentiles.
- 95th or 99th percentile for severe outcomes.
- Failure probability.
- Minimum and maximum after rejecting invalid samples.
- The number of simulated runs.

For a currency economy, the 10th percentile may identify players who progress too slowly. The 90th percentile may identify players who create inflation. For combat, the 95th percentile of time to kill can show whether a particular encounter becomes tedious when players miss attacks.

Monte Carlo runs should usually use at least 10,000 trials for exploratory work. Use 100,000 or more when estimating a small probability or comparing close alternatives. Increase the sample size until the reported result is stable enough for the decision. Use a seeded random generator when comparing versions so that both versions see the same random sequence where practical.

### 6. Separate player behavior from system randomness

Random drops and enemy spawns are only one source of uncertainty. Players also vary in:

- Session length.
- Accuracy and reaction time.
- Route choice.
- Upgrade priorities.
- Willingness to spend currency.
- Group size.
- Time spent in menus or social areas.
- Whether they repeat the most profitable activity.

Create behavior profiles when exact behavior data is unavailable. For example:

- New solo player: 60% combat uptime, 70% hit rate, 8 minute session.
- Experienced solo player: 80% combat uptime, 90% hit rate, 25 minute session.
- Coordinated group: 85% combat uptime, 95% hit rate, shared reward multiplier.
- Explorer: 40% combat uptime, 20% more travel, 30% more optional content.

Label these as assumptions. Do not report them as measured facts. Replace them with telemetry when available.

### 7. Keep economic sources and sinks visible

List every source of each currency:

- Enemy rewards.
- Quest rewards.
- Match completion.
- Selling items.
- Daily rewards.
- Trading.
- Codes or moderation grants.
- Developer products or other purchases that affect the currency.

List every sink:

- Upgrades.
- Repairs.
- Crafting.
- Fast travel.
- Rerolls.
- Consumables.
- Trading fees.
- Cosmetic purchases.
- Item destruction or expiration.

For each simulated period, calculate:

`currency change = total sources - total sinks`

Track the result per player and across the entire population. A player can have a healthy personal balance while the game economy still inflates because currency enters faster than it leaves. Model both individual progression and population-wide supply.

### 8. Preserve the server as the authority

The client can request an action and display a result. The server must decide whether the action is valid and what it changes.

For combat:

- The client sends an attack request through a `RemoteEvent`.
- The server checks the player’s state, equipped item, cooldown, position, target eligibility, line of sight when needed, and attack sequence.
- The server calculates damage using server-side configuration.
- The server applies damage and awards currency on the server.
- The client receives a result for effects, animations, hit markers, and sounds.

For purchases:

- The client sends an item identifier.
- The server looks up the price in a server-owned table.
- The server verifies the player’s currency and inventory state.
- The server deducts currency and grants the item atomically within the game’s data and session design.
- The client updates its display from the server response.

Never accept `damage`, `price`, `reward`, `drop`, `cooldown`, or `isCritical` from the client as an authoritative value.

### 9. Design for repeatability and versioning

A balance change should be reproducible from:

- The configuration version.
- The simulation code version.
- The random seed or seed policy.
- The input data snapshot.
- The assumptions and pacing anchors.
- The output report.

Include a balance version in server logs and player-facing telemetry. When a player reports an unexpected reward, the team should be able to determine which configuration produced it.

Do not silently change a value that affects already owned items unless the design explicitly allows it. Decide whether a change affects existing inventory, only future purchases, only new sessions, or all combat immediately.

### 10. Test the real Roblox runtime constraints

Simulation code often assumes that every object is loaded, every event arrives once, and all servers have identical state. Roblox games do not guarantee those assumptions.

Account for:

- `StreamingEnabled`, where parts outside the player’s streaming radius may not exist on the client.
- Network ownership and client-side physics.
- Remote event spam and disconnected players.
- Server restarts and duplicate requests.
- DataStore throttling and transient failures.
- Mobile frame rate, memory, touch input, and network quality.
- Text filtering for player-created names, listings, and messages.
- Different server populations and group sizes.

A balance value that works in a local test can fail when an enemy is streamed out, a client retries a purchase, or a mobile player sends requests over a high latency connection.

## Workflow

1. **State the decision and the player outcome.**

   Write one sentence such as: “Choose the first three weapon prices so a new solo player can buy the first weapon within 90 seconds and the third weapon within 20 minutes.” Add constraints such as free player access, maximum grind, desired session length, and acceptable failure rate.

   Define whether the result is a target, a limit, or an optimization. “At least 90% of players obtain the item within 200 attempts” is a limit. “Maximize long-term engagement” is too vague until it is translated into measurable constraints.

2. **Inventory the live system.**

   Collect the relevant server configuration, ModuleScripts, shop definitions, combat formulas, quest rewards, enemy stats, DataStore schema, and telemetry. Search for duplicated constants and conversions between studs, seconds, frames, damage, and currency.

   Record the actual Roblox APIs involved. For example, identify which `RemoteEvent` handles an attack, which server script calls `DataStoreService`, and whether an encounter depends on streamed objects.

3. **Create a canonical input table.**

   Put every input in one table with a name, unit, current value, range, source, and confidence. Include:

   - Player health and movement speed.
   - Weapon damage, range, attack interval, stamina cost, and cooldown.
   - Hit chance, critical chance, and mitigation.
   - Enemy health, damage, spawn rate, and reward.
   - Currency sources and sinks.
   - Drop probabilities and pity rules.
   - Session length and behavior profiles.
   - Group size and party bonuses.
   - Network or runtime assumptions.

   Flag values that are inferred. A simulation should distinguish “measured average hit rate: 0.78” from “assumed hit rate: 0.80.”

4. **Build a spreadsheet baseline.**

   Use visible columns for primary inputs and formulas for derived outputs. A combat table might include:

   - `baseDamage`
   - `upgradeDamage`
   - `attackIntervalSeconds`
   - `hitChance`
   - `criticalChance`
   - `criticalMultiplier`
   - `armorReduction`
   - `damagePerSecond`
   - `expectedDamagePerSecond`
   - `timeToKill`

   One possible formula is:

   `expectedDamagePerSecond = ((baseDamage + upgradeDamage) * ((1 - criticalChance) + criticalChance * criticalMultiplier) * hitChance * mitigation) / attackIntervalSeconds`

   `timeToKill = enemyHealth / expectedDamagePerSecond`

   Show each factor separately so a designer can see whether a result comes from damage, accuracy, or cadence.

   An economy table might include:

   `currencyAfterSession = startingCurrency + sessionMinutes * currencyPerMinute - purchases - travelCosts`

   Use a separate row for every source and sink. Add checks for negative prices, zero intervals, rewards larger than intended caps, and probabilities outside 0 to 1.

5. **Define the Monte Carlo experiment.**

   Specify:

   - Number of trials.
   - Random seed policy.
   - Player profile distribution.
   - Initial state.
   - Events sampled each time step.
   - Stopping condition.
   - Outputs.
   - Invalid state handling.

   A combat run may simulate each attack attempt until the enemy dies or the player dies. Sample accuracy, critical hits, target choice, enemy attacks, cooldown timing, and healing. An economy run may simulate a sequence of sessions, quest choices, purchases, drops, and inventory decisions.

   Use time steps that match the game’s real logic. If combat is event based, simulate attack and cooldown events instead of pretending every action occurs once per frame. In Roblox code, do not trust `Heartbeat` frequency as a fixed gameplay clock. Use elapsed time, server-side cooldown timestamps, and validated state.

6. **Calibrate against telemetry and playtests.**

   Compare model outputs with measured values such as:

   - Median session length.
   - Currency earned per minute.
   - Damage dealt per minute.
   - Enemy time to death.
   - Purchase conversion.
   - Death rate.
   - Drop attempts per player.
   - Abandoned sessions before the first upgrade.

   If the model and telemetry disagree, identify the assumption causing the difference. Do not hide the discrepancy by changing several constants at once. Update one assumption, rerun, and record the reason.

7. **Ask AI for proposals with constraints.**

   Give the AI the canonical table, formulas, anchors, and permitted ranges. Ask for several candidate configurations rather than one unexplained answer. Require the AI to return primary inputs, derived outputs, units, and rationale.

   Require explicit handling of edge cases such as zero players, one player, a full party, no valid targets, maximum upgrade level, negative currency, repeated requests, and a player reconnecting during a purchase.

8. **Recalculate every proposal independently.**

   Parse the AI response into the spreadsheet or a validation script. Recompute all formulas from the primary inputs. Reject values that are:

   - Missing units.
   - Outside defined bounds.
   - Inconsistent with derived values.
   - Impossible to represent safely.
   - Too precise for the player experience.
   - Dependent on a client supplied value.
   - Sensitive to a random event that the model did not include.

   Round only at the presentation or transaction boundary. Keep internal calculations precise enough to avoid cumulative errors, then use integer currency and clearly defined rounding rules for player balances.

9. **Run Monte Carlo comparisons and sensitivity analysis.**

   Compare the current configuration with each candidate using the same profiles and, where practical, the same random streams. Report medians and percentiles for each pacing anchor.

   Change one input at a time by a useful amount, such as plus or minus 10%. Identify values that cause large changes in time to upgrade, failure rate, or inflation. These are high leverage values and deserve stronger review and telemetry.

   Test correlated behavior. A high skill player may both hit more often and choose a more profitable activity. Independent random samples can make the economy look safer than it is.

10. **Stress test the runtime and abuse cases.**

    For every remote action, test:

    - A client sending it too quickly.
    - A client sending impossible numbers.
    - A client changing the target after the request.
    - Duplicate requests after a timeout.
    - Requests during respawn, teleport, stun, or death.
    - Requests for an item the client cannot see.
    - A request from a player whose character is not loaded.
    - A request during server shutdown or DataStore failure.

    Use `RemoteEvent.OnServerEvent` for requests that do not need a return value. Use `RemoteFunction` sparingly because `InvokeServer` and `OnServerInvoke` create a synchronous request path that can yield and become a bottleneck. `UnreliableRemoteEvent` is appropriate for disposable, rapidly changing effects when losing an update is acceptable; it must not carry purchases, damage results, currency, or inventory state.

11. **Implement the accepted configuration on the server.**

    Put authoritative combat and economy values in server loaded configuration. A client configuration may contain display values, but it must not grant authority.

    Apply server rate limits per player and per action. Use timestamps or token buckets with sensible limits for attacks, purchases, rerolls, and claims. Validate identifiers against a server table instead of trusting object names sent by the client.

    For persistence, use `DataStoreService` from server scripts. Prefer `UpdateAsync` for state that can be modified concurrently, and make the transform function safe to retry. Store a transaction or grant identifier when a reward can be claimed again after a timeout. `UpdateAsync` callbacks can be invoked again, so do not put non-idempotent side effects inside the callback.

12. **Plan persistence and service budgets.**

    DataStore keys are limited to 50 characters and stored values are limited to 4 MB. Keep player data compact and avoid writing on every attack or currency tick. Batch changes in memory, save at sensible checkpoints, save on `PlayerRemoving` when possible, and handle `BindToClose` without assuming unlimited shutdown time.

    Roblox exposes request budgets through `DataStoreService:GetRequestBudgetForRequestType()`. Common documented standard budgets have historically been around 60 base requests per minute plus 10 per player for several request types, while ordered data and `OnUpdate` use different budgets. These limits and details can change. Query the current budget and leave headroom instead of hardcoding a per-minute assumption. Treat throttling, failures, and server shutdown as expected states in the persistence design.

13. **Check streaming, text, and device behavior.**

    With `StreamingEnabled`, a client may not have every part in `Workspace`. Server combat calculations should not depend on a client finding a streamed enemy. Avoid requiring a client to report a hit because a locally visible part existed. Use server state and validated spatial checks.

    `Player:RequestStreamAroundAsync()` can request that the server stream content around a position, but it yields and does not make arbitrary content permanently available. Do not use it as an authority check or assume it solves every teleport or combat race.

    Filter player-created item names, listings, and messages with `TextService:FilterStringAsync()` on the server and use the appropriate result method for the audience. Store the filtered or safely retrievable form according to the current Roblox text filtering requirements. Do not expose unfiltered user text through a shop or trading UI.

    Test on low and mid-range mobile devices. Roblox does not provide one universal mobile memory, CPU, or network budget that makes every game safe. Measure frame rate, memory, network receive and send rates, server step time, and content streaming behavior. A design that needs precise 60 Hz client input should have a server validation path that remains fair at 30 FPS and high latency.

14. **Release gradually and observe.**

    Give the configuration a version and log outcomes without logging sensitive or unnecessary data. For a balance experiment, compare a control group and a candidate group using the same definitions for currency earned, combat time, deaths, and purchases.

    Use `MemoryStoreService` for short-lived shared state such as a temporary experiment assignment or server coordination when appropriate. Use `DataStoreService` for durable player state. Use `MessagingService` only for suitable cross-server messages and handle delivery limits and loss; it is not a durable transaction system.

    Define rollback conditions before release. Examples include a 10% increase in early abandonment, a 20% increase in unexpected currency creation, or a combat failure rate above the tested bound. Roll back the configuration version, investigate the cause, and preserve the affected telemetry.

## Prompt Templates

### Template 1: Simulation and pacing analyst

```text
Act as a Roblox economy and combat balance analyst.

Decision to make:
Choose values for the first three weapons and the first five enemy types.

Player-facing pacing anchors:
- A new solo player should defeat a common enemy in 3 to 5 seconds.
- The first weapon should be affordable within 90 seconds.
- The third weapon should be affordable within 20 minutes for the median new player.
- A standard encounter should have a 10% to 25% player death probability.
- A boss should take 45 to 90 seconds for a properly equipped solo player.
- At least 90% of players should obtain a 1% rare drop within 230 attempts.

Current canonical inputs:
- Starting player health: 100
- Starting weapon damage: 18
- Starting weapon attack interval: 0.8 seconds
- New player hit chance: 0.70
- Experienced player hit chance: 0.90
- Critical chance: 0.05
- Critical multiplier: 1.5
- Common enemy health: 90
- Common enemy damage per hit: 12
- Common enemy attack interval: 2.5 seconds
- Common enemy reward: 8 coins
- New player combat uptime: 0.60
- Experienced player combat uptime: 0.80
- New player session length: 8 minutes
- Experienced player session length: 25 minutes
- Currency earned from quests per session: 40
- Current weapon prices: 0, 180, 850
- Rare drop probability: 0.01

Required work:
1. Define a spreadsheet style model with named primary inputs and derived formulas.
2. Propose three candidate configurations. Change only values that are allowed by the anchors.
3. Recalculate damage per second, time to kill, expected currency per minute, and time to each weapon.
4. Run a Monte Carlo design with at least 10,000 trials for new solo players and experienced solo players. State every random variable and distribution.
5. Report mean, median, 10th percentile, 90th percentile, failure probability, and sample count.
6. Run a plus or minus 10% sensitivity analysis for weapon damage, hit chance, enemy health, and currency reward.
7. Identify assumptions that need telemetry.
8. Return machine-readable tables using these columns:
   id, value, unit, formula, source, confidence, configuration_version
9. Do not trust client supplied damage, prices, rewards, cooldowns, target identifiers, or drop results.
10. Point out any inconsistent or dimensionally impossible result instead of silently fixing it.
```

### Template 2: Spreadsheet and AI proposal verifier

```text
Act as an independent reviewer of a Roblox balance proposal.

The attached proposal contains AI suggested values for combat and economy. Recalculate every derived number from the primary inputs. Treat the spreadsheet formulas and the rules below as authoritative.

Rules:
- Currency is an integer number of coins.
- Attack interval and cooldown are seconds and must be greater than 0.
- Probabilities are decimal values from 0 to 1.
- Damage is applied only after the server validates the attack.
- The client may request an action through a RemoteEvent, but it cannot provide authoritative damage, price, reward, critical result, target validity, or cooldown completion.
- A purchase must be safe to retry after a network timeout.
- A DataStore UpdateAsync callback may run more than once, so external side effects must be idempotent.
- StreamingEnabled may mean that the client does not have every enemy part locally.
- Text entered by players must be filtered with TextService before it is displayed to other players.
- Do not write currency to a DataStore on every attack.

For each proposal:
1. List all primary inputs with units.
2. Recalculate:
   expected damage per second,
   time to kill,
   expected currency per minute,
   time to each upgrade,
   rare item probability by 10, 50, 100, 200, and 230 attempts,
   and the 10th, 50th, and 90th percentile outcomes when the required data is available.
3. Show the exact formula used for each result.
4. Identify unit mismatches, missing inputs, impossible probabilities, negative outcomes, integer rounding errors, and values copied into both client and server code.
5. Check whether the proposed remote flow is server authoritative and rate limited.
6. Check whether the persistence flow handles retries, duplicate claims, throttling, server shutdown, and player reconnects.
7. Return one of: ACCEPT, ACCEPT WITH CHANGES, or REJECT.
8. If changes are needed, return a corrected table and explain each correction.
```

### Template 3: Roblox exploit and balance audit

```text
Audit the following Roblox combat and economy design for exploits that could change simulated or live outcomes.

System description:
A client sends an attack request with a target identifier. The server checks the player cooldown and applies damage. A client sends a purchase request with an item identifier. The server subtracts currency and grants the item. Enemy rewards are saved periodically. Item names can be entered by players and displayed in a trading menu.

Audit requirements:
- Trace every value from client input to server state.
- Mark each value as trusted, validated, or rejected.
- Verify that the server owns damage, hit validation, target eligibility, cooldown, reward, price, inventory, and currency changes.
- Test remote spam, duplicate requests, replayed requests, impossible target identifiers, target changes between request and validation, negative quantities, oversized quantities, NaN or infinity values, invalid strings, disconnected players, respawning players, and requests during teleport or stun.
- Check whether RemoteFunction could yield a server callback and whether an UnreliableRemoteEvent is being used for a value that must be reliable.
- Check idempotency when DataStore UpdateAsync retries and when a player reconnects after a timeout.
- Check behavior when StreamingEnabled leaves a target absent on the client.
- Check TextService filtering before user created names or listings are shown.
- Check DataStore budget use, write frequency, key size, value size, and shutdown behavior.
- Check whether the design remains playable at 30 FPS mobile performance and high network latency.
- Return a table with: issue, exploit or failure mode, affected value, server-side fix, test case, and severity.
- Finish with a short list of balance metrics that should be logged after deployment.
```

## Pitfalls

### Balancing around averages

A mean currency gain can look healthy while the slowest 10% of players never reach the first upgrade. Report percentiles and segment by player profile, session length, party size, and progression level.

### Using expected damage as guaranteed damage

Expected DPS assumes a long enough sample and repeated opportunities to attack. A player can miss several attacks, lose uptime, get interrupted, or fight a moving target. Simulate short encounters separately from long farming sessions.

### Trusting client combat results

A client can call `RemoteEvent:FireServer()` with arbitrary arguments. It can report a fake hit, a fake critical result, a fake target, or a fake cooldown state. The server must derive or verify all authoritative results.

### Accepting client supplied prices or rewards

A request such as `BuyItem:FireServer("Sword", 1, 5)` must not use the supplied price or quantity without validation. Look up the item on the server, validate quantity bounds, calculate the total, and perform the transaction using server state.

### Letting a RemoteFunction become a transaction system

`RemoteFunction` can make a request appear convenient, but `OnServerInvoke` can yield and block the caller path. It also encourages synchronous assumptions during disconnects and lag. Use `RemoteEvent` for most commands and send a separate server result. Make every purchase safe to retry.

### Saving every small economy event

Writing every hit, coin, or pickup to `DataStoreService` creates unnecessary request pressure and can lose data when throttled. Keep a server session state, batch durable saves, use `UpdateAsync` where concurrent changes are possible, and make reward grants idempotent.

### Treating DataStore limits as a throughput target

The documented budget is a throttle boundary, not a performance budget. Budgets vary by request type and player count. Query `GetRequestBudgetForRequestType()`, monitor failures, and leave headroom. A single player action can cause several requests if the design is careless.

### Confusing DataStore, MemoryStore, and MessagingService

`DataStoreService` is for durable data. `MemoryStoreService` is for temporary shared data with expiration. `MessagingService` is for cross-server messages and does not provide durable delivery. Selecting the wrong service can corrupt experiments, lose rewards, or create stale assignments.

### Ignoring StreamingEnabled

A client may not have a streamed enemy, trigger, or map part. Client raycasts and local object existence cannot prove that a server action is valid. Keep authoritative combat state on the server and design teleports and encounter activation around streaming behavior.

### Applying balance changes without versioning

Changing a ModuleScript while old servers are still running can produce mixed configurations. Include a configuration version in logs and experiment assignments. Decide how the server handles a player carrying an item created under an older version.

### Simulating independent variables that are correlated in play

A skilled player may have higher accuracy, faster route selection, better upgrade choices, and longer sessions together. Sampling each variable independently can produce unrealistic players. Use measured correlations or behavior profiles.

### Calculating drop rates without cumulative probability

A 1% drop does not mean one item every 100 attempts. The probability of at least one drop after `n` attempts is:

`1 - (1 - p)^n`

With `p = 0.01`, the chance after 100 attempts is about 63.4%, and the chance after 230 attempts is about 90%. State whether the system has pity, duplicate protection, party sharing, or a changing probability.

### Adding a pity system without simulating it

A pity counter changes the distribution and can create a large reward spike near the threshold. Simulate the exact state machine, including reconnects, failed claims, duplicate rewards, and whether the counter is saved.

### Rounding at the wrong stage

Rounding damage, reward multipliers, or currency after every operation can create systematic drift. Keep precise values internally where appropriate, define when currency becomes an integer, and test long sessions for cumulative error.

### Ignoring invalid numerical values

Remote arguments can include values that are out of range or otherwise unsafe for calculations. Validate types and bounds before arithmetic. Reject non-finite numeric input, negative counts, oversized arrays, unknown identifiers, and strings that exceed expected lengths.

### Treating mobile performance as a fixed number

Roblox has no single mobile budget that applies equally to every experience. Device class, map size, effects, textures, physics, scripts, and network conditions all matter. Measure representative devices and make the economy and combat loop fair when frame rate and latency vary.

### Filtering user generated text too late

Player-created item names, trade listings, guild text, and signs must be filtered through the Roblox text filtering APIs on the server before display to other users. Do not simulate or publish economy content using unfiltered names from the client.

### Overfitting to a small playtest

A few skilled testers can make the economy look generous and combat look easy. Include new players, mobile players, solo players, parties, and players who do not follow the intended route. Preserve the raw sample and report uncertainty.

## Acceptance Checklist

- [ ] The balance decision is stated as measurable player outcomes.
- [ ] Pacing anchors include units, target percentiles, and acceptable ranges.
- [ ] All economy sources and sinks are listed.
- [ ] All combat inputs have units and clear definitions.
- [ ] A canonical table identifies each value, source, version, and confidence.
- [ ] Spreadsheet formulas expose derived values instead of hiding them in copied constants.
- [ ] AI proposed numbers have been independently recalculated.
- [ ] Probabilities use decimal values from 0 to 1 and are checked at boundary cases.
- [ ] Monte Carlo runs include documented distributions, stopping conditions, seeds, and sample counts.
- [ ] Results include median, relevant percentiles, failure probability, and uncertainty or stability checks.
- [ ] New, experienced, solo, group, short-session, and long-session profiles are represented where relevant.
- [ ] Sensitivity analysis identifies values that strongly affect pacing or inflation.
- [ ] Rare drop results use cumulative probability and include pity or duplicate rules.
- [ ] Combat calculations happen on the server after validating state and targets.
- [ ] Purchases use server-side prices, quantities, currency, and inventory state.
- [ ] Client supplied damage, reward, price, critical result, cooldown, and drop results are ignored or rejected.
- [ ] RemoteEvents have per-player and per-action rate limits.
- [ ] RemoteFunction is not used for a long-running or critical transaction path without timeout and retry handling.
- [ ] UnreliableRemoteEvent is used only for disposable updates such as effects or rapidly changing presentation.
- [ ] Requests handle replay, duplicate delivery, disconnects, respawns, teleporting, and invalid identifiers.
- [ ] DataStore values remain within the 4 MB per-value limit and keys remain within the 50 character key limit.
- [ ] DataStore writes are batched and budget-aware.
- [ ] The design queries `GetRequestBudgetForRequestType()` and handles throttling and service failure.
- [ ] `UpdateAsync` transformations are safe to retry and reward grants are idempotent.
- [ ] `BindToClose` and `PlayerRemoving` behavior has been considered for durable state.
- [ ] MemoryStoreService, DataStoreService, and MessagingService are used for their appropriate lifetimes and delivery guarantees.
- [ ] StreamingEnabled behavior has been tested for combat, teleports, enemy visibility, and client requests.
- [ ] `Player:RequestStreamAroundAsync()` is not treated as an authority check or guaranteed loading mechanism.
- [ ] Player-created text is filtered with `TextService` on the server before being shown to other players.
- [ ] Tests include representative low and mid-range mobile devices, around 30 FPS conditions, and high latency.
- [ ] Configuration versions appear in logs and experiment assignments.
- [ ] Rollback thresholds and post-release metrics are defined.
- [ ] The final configuration has been tested in a real Roblox server with real remote and persistence paths.
- [ ] A playtest has reviewed feel, clarity, and perceived fairness alongside the numerical results.