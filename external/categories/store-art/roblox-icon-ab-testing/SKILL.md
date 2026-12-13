---
name: roblox-icon-ab-testing
description: This skill provides a comprehensive framework for optimizing Roblox experience icons and thumbnails using Creator Hub analytics to maximize Click-Through Rate (CTR) and Play Conversion while ensuring long-term player retention.
---

## When to Use

Icon and thumbnail A/B testing is a critical optimization phase in the lifecycle of a Roblox experience. You should utilize this skill during the following stages of development and live operations:

1.  **Pre-Launch Validation:** When you have multiple art styles (e.g., stylized 3D renders vs. illustrated "clickbait" style) and need to determine which resonates most with your target demographic before spending Robux on sponsored ads.
2.  **Growth Stagnation:** When your experience has a high impression count in the "Discovery" or "Recommended" tabs but a low number of daily active users (DAU). This indicates a failure at the top of the funnel.
3.  **Post-Major Update:** After a significant content expansion, you should test if updating the icon to reflect new features improves CTR compared to the "classic" icon.
4.  **Ad Campaign Optimization:** Before scaling a high-budget Credit or Robux-based ad campaign, use organic A/B testing to identify the most efficient creative asset to minimize Cost Per Play (CPP).
5.  **Seasonal Refresh:** Testing whether "Winter" or "Halloween" themed variations actually outperform the standard icon or if the visual noise of seasonal changes is detrimental.

## Core Principles

To achieve scientifically valid results that lead to genuine growth rather than statistical noise, you must adhere to these core principles:

### 1. The Single Variable Rule
You must only change one visual element per test. If you change the character pose, the background color, and the logo font simultaneously, you cannot determine which change caused the shift in performance. A valid test isolates variables like "Background Vibrancy," "Character Focus," or "Action vs. Idle."

### 2. Statistical Significance and Sample Size
Roblox analytics require a sufficient volume of impressions to reach a "Confident" result. Small games (under 500 CCU) often need 7 to 14 days to collect enough data. A test with only 1,000 impressions is susceptible to "The Law of Small Numbers," where a few random clicks can drastically skew the CTR. Aim for at least 50,000+ impressions per variant for high-confidence results.

### 3. The CTR vs. Retention Trade-off
A high Click-Through Rate is meaningless if it leads to a low Conversion-to-Play rate or poor D1 (Day 1) Retention. This is known as the "Overpromise Trap." If your icon depicts a high-fidelity cinematic battle but your game is a low-poly simulator, users will bounce immediately. Always monitor "Average Session Time" and "Play Conversion" alongside CTR.

### 4. Demographic Awareness
Roblox’s audience varies wildly by age. Icons that appeal to the <13 demographic (high saturation, large faces, "shock" expressions) may alienate the 17+ demographic (minimalist, atmospheric, cinematic). Use the Creator Hub's "Audience" filters to see if your new icon is performing better with your target age bracket even if the global average is lower.

### 5. Control and Variation
Always maintain a "Control" (the current icon). The "Variation" is the challenger. Never delete your control asset until the variation has proven a statistically significant uplift of at least 5-10% consistently over several days.

## Workflow

### Step 1: Hypothesis Formation
Before creating art, define what you are testing.
*   *Weak Hypothesis:* "I want a better icon."
*   *Strong Hypothesis:* "Adding a high-contrast yellow border to the icon will increase mobile CTR by making it stand out against the dark Roblox UI."

### Step 2: Asset Preparation
Create two versions of your icon.
*   **Variant A (Control):** Your existing icon.
*   **Variant B (Challenger):** The icon with exactly one modification (e.g., changed background color).
*   **Specs:** Ensure both are 512x512 pixels. Check readability at 128x128 pixels (the size on many mobile devices).

### Step 3: Setting up the Experiment in Creator Hub
1.  Navigate to the **Creator Hub** > **Experiences**.
2.  Select your experience and go to **Analytics** > **A/B Testing** (Note: Access depends on experience traffic thresholds).
3.  Click **Create Experiment**.
4.  Select **Icon** or **Thumbnail** as the experiment type.
5.  Upload the challenger asset.
6.  Set the **Traffic Split** to 50/50 for the fastest results.

### Step 4: Monitoring Data
Allow the test to run for a minimum of 48 hours before checking. Ignore the first 12 hours of data as it often fluctuates wildly due to cache updates and inconsistent user distribution.

### Step 5: Analyzing Results
Look at the following metrics provided in the dashboard:
*   **CTR (Click-Through Rate):** The primary indicator of "hook" strength.
*   **Play Conversion:** The percentage of users who clicked and then actually pressed the "Play" button.
*   **Average Playtime:** Check if the new icon attracted "low quality" users who leave immediately.

### Step 6: Determination
*   **Winner:** If Variant B shows a statistically significant increase (95%+ confidence) in CTR without a drop in playtime, promote Variant B to the permanent icon.
*   **Inconclusive:** If the difference is <2% or confidence is low, the change was likely too subtle. End the test and try a more distinct variable.
*   **Loser:** If CTR drops, revert immediately and analyze why the visual change repelled users.

### Step 7: Documentation
Keep a log of every test result. This prevents you from repeating failed experiments six months later.

## Luau Patterns

While Icon A/B testing is managed via the Creator Hub UI, an AI agent should implement Luau-side tracking to correlate the user's entry with in-game behavior. This allows for deeper analysis than the dashboard provides.

### Pattern 1: Attributing Entry Point to In-Game Analytics
Use `AnalyticsService` to log custom events when a player joins, which can be correlated with the timeframe of your A/B test.

```luau
-- Server script to track custom join events during an A/B test period
local AnalyticsService = game:GetService("AnalyticsService")
local Players = game:GetService("Players")

local function onPlayerAdded(player: Player)
	-- We track the join event. While we can't see the specific Icon Variant via API,
	-- we tag the session with the current Experiment ID we are running manually.
	-- This allows us to filter data in the Analytics Dashboard later.
	
	local joinData = player:GetJoinData()
	local source = joinData.Source or "Unknown"
	
	-- Log custom event for tracking user "Quality" during the test
	-- Replace "Icon_Test_V2" with your current experiment name
	AnalyticsService:LogCustomEvent(
		player,
		"Icon_Experiment_Entry",
		{
			["ExperimentName"] = "HighContrast_Vs_Original",
			["EntrySource"] = tostring(source),
			["AccountAge"] = player.AccountAge
		}
	)
end

Players.PlayerAdded:Connect(onPlayerAdded)
```

### Pattern 2: Funnel Tracking for "Play Conversion"
If your icons are for "Experience Thumbnails" (the images on the game page), you want to ensure the "Play" button is actually pressed. You can track "First Action" time to see if one icon attracts more "decisive" players.

```luau
-- LocalScript inside StarterPlayerScripts to track time-to-first-action
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local AnalyticsService = game:GetService("AnalyticsService")

local startTime = os.clock()
local hasActed = false

local function trackFirstAction()
	if hasActed then return end
	hasActed = true
	
	local timeToAct = os.clock() - startTime
	-- Log how long it took for the player to actually start playing after loading
	-- A "confused" player attracted by a misleading icon might take longer to move or engage.
	print(`Player engaged after {timeToAct} seconds`)
	
	-- Fire a remote to log this on the server or use direct Analytics if enabled
	-- game.ReplicatedStorage.Events.LogEngagement:FireServer(timeToAct)
end

-- Track movement or interaction
UserInputService.InputBegan:Connect(function(input, processed)
	if processed then return end
	if input.UserInputType == Enum.UserInputType.Keyboard or input.UserInputType == Enum.UserInputType.Touch then
		trackFirstAction()
	end
end)
```

## Platform Pitfalls

1.  **The Weekend Bias:** Conversion rates and player behavior change drastically on Friday nights through Sunday. Never start a test on Thursday and end it on Saturday. You must always capture a full weekly cycle (7 days) to account for school schedules.
2.  **Moderation Lag:** When you upload a new icon for a test, it must pass through Roblox's moderation queue. If your Variant B is pending for 4 hours while Variant A is live, the experiment data for that day is skewed. Wait until the asset is fully approved before officially "starting" your observation window.
3.  **The "Newness" Spike:** Frequent players might click a new icon simply because it looks different, not because it is better. This can cause a temporary "fake" uplift in CTR that disappears after 3 days. This is why 7-day tests are the industry standard.
4.  **Device Variability:** An icon with small text might perform well on "Desktop" but fail miserably on "Phone" because the text is unreadable. Always check the "CTR by Device" breakdown in the Creator Hub. If your game is 80% mobile, prioritize the mobile CTR even if desktop CTR drops.
5.  **Thumbnail Auto-Play:** Roblox now supports auto-playing video thumbnails on some platforms. If you are A/B testing a static image against a video, the video will almost always have a higher CTR, but it costs significantly more to produce. Ensure you are comparing "like-for-like" assets.

## Verification

To verify that your A/B test is running correctly and producing actionable data, perform the following checks:

1.  **The "Incognito" Check:** Open a browser in Incognito mode and navigate to your experience page. Refresh several times. You should eventually see both variants of the icon if the traffic split is 50/50.
2.  **Live Status Check:** In the Creator Hub Analytics dashboard, confirm the status says **"Running"** and not "Pending" or "Draft."
3.  **Sample Count Check:** Look at the "Impressions" count for both variants. They should be within a 5% margin of each other. If Variant A has 10,000 impressions and Variant B has only 1,000, the experiment distribution is bugged or the asset was recently moderated.
4.  **The "Common Sense" Filter:** If a variant shows a 500% increase in CTR, it is likely a tracking error or bot traffic. Organic increases are usually in the 5% to 25% range.

## Tuning Checklist

*   [ ] **Is the variable isolated?** (Only one thing changed?)
*   [ ] **Is the text readable?** (Check at 100x100px resolution.)
*   [ ] **Is the contrast sufficient?** (Does it pop against both Light and Dark Roblox themes?)
*   [ ] **Have you scheduled a 7-day run?** (To capture the full weekly cycle.)
*   [ ] **Are you monitoring Play Conversion?** (To ensure you aren't clickbaiting.)
*   [ ] **Is the image size 512x512?** (Standard for Icons.)
*   [ ] **Did you verify the "Confidence" interval?** (Wait for 95% before making a choice.)
*   [ ] **Are you checking "D1 Retention" for the test period?** (Ensure new players are actually staying.)
*   [ ] **Is the icon representative of the gameplay?** (Check the "Average Session Time" metric.)
*   [ ] **Have you cleared the cache?** (If testing manually on your own device, ensure you see the new assets.)
