# YouTube Game Keywords — OpenClaw Skill Edition

This skill can be used in two ways:

1. **OpenClaw Agent Mode** (Recommended): Agent reads SKILL.md and automatically executes the full workflow.
2. **Python Script Mode**: Run `analyze_keywords.py` directly (fetching still requires openclaw CLI).

## File Description

| File | Description |
|------|------|
| `SKILL.md` | OpenClaw Skill standard format (for Agent calls) |
| `README.md` | This document (includes Python script mode instructions) |
| `scripts/fetch_subscriptions.sh` | Scrapes YouTube subscriptions via OpenClaw Agent (requires openclaw CLI) |
| `scripts/analyze_keywords.py` | Pure Python game keyword extraction (no API key required) |

---

## ⚠️ Most Important Prerequisite: YouTube Login State

**YouTube subscription page (`/feed/subscriptions`) requires login to access.**

This is a YouTube restriction, not a limitation of this skill. Opening the subscription page while unauthenticated redirects to the login page, resulting in no data captured.

### Browser Configuration (Must complete first)

OpenClaw browser and your local browser share the same Chrome profile.

**macOS Example:**

```bash
# 1. Find your Chrome profile
# Usually in ~/Library/Application Support/Google/Chrome/

# 2. Start OpenClaw browser specifying this profile
openclaw browser start --profile ~/Library/Application\ Support/Google/Chrome/Default

# 3. Open https://www.youtube.com in the opened browser and log in
# Only need to log in once, state will be maintained automatically afterwards
```

**Verify Success:**

```bash
# Open subscription page; seeing the channel list instead of a login prompt indicates success
openclaw browser open "https://www.youtube.com/feed/subscriptions"
```

### ⏰ Scheduled Task Configuration

This skill supports automatic daily execution. Run the following command in OpenClaw to enable schedule:

```bash
openclaw cron add \
  --name "YouTube Game Keywords Daily Report" \
  --schedule "0 10 * * *" \
  --tz "Asia/Shanghai" \
  --payload-kind agentTurn \
  --payload-message "Use youtube-game-keywords skill to execute YouTube subscription channel game keyword daily report task. Execute according to the full skill process: 1. Try running official script first (degrade to using browser to scrape YouTube subscription page if timed out) 2. Organize game keyword daily report 3. Send Feishu message to Feishu user 4. Create Feishu Cloud Doc and write full report 5. Attach document link in Feishu message" \
  --payload-timeout 900 \
  --delivery-mode announce \
  --delivery-channel feishu
```

**Or Create Cron Job Manually (JSON):**
```json
{
  "name": "YouTube Game Keywords Daily Report",
  "schedule": { "kind": "cron", "expr": "0 10 * * *", "tz": "Asia/Shanghai" },
  "sessionTarget": "isolated",
  "payload": {
    "kind": "agentTurn",
    "message": "Use youtube-game-keywords skill to execute YouTube subscription channel game keyword daily report task.",
    "timeoutSeconds": 900
  },
  "delivery": {
    "mode": "announce",
    "channel": "feishu",
    "to": "user:YOUR_OPEN_ID",
    "accountId": "default"
  }
}
```

Replace `YOUR_OPEN_ID` with your Feishu open_id. Optional adjustments:
- `expr`: `"0 10 * * *"` → Change to another time (e.g., `"0 18 * * *"` for 18:00 daily)
- `timeoutSeconds`: `900` → 15 minutes is sufficient

---

## Quick Start

### Step 1: Configure Browser + Log into YouTube (One-time)

```bash
mkdir -p ~/openclaw-browser-profile
openclaw browser start --profile ~/openclaw-browser-profile
# Log into YouTube in the opened browser
```

### Step 2: Fetch Data

```bash
cd scripts
chmod +x fetch_subscriptions.sh
./fetch_subscriptions.sh ../data/videos.json
```

### Step 3: Generate Report

```bash
python3 analyze_keywords.py ../data/videos.json --output ../data/report.txt
```

---

## Feishu Bot Permission Configuration

| Permission | Identifier | Description |
|------|------|------|
| Docs | `docx:document` | Create Feishu documents |
| Send Message | `im:message:send_as_bot` | Send Feishu messages |

Enablement path: Feishu Open Platform → Developer Console / Apps → Permission Management → Search permission name → Enable

---

## Game Keyword Dictionary Expansion

Edit the `KNOWN_GAMES` dict in `scripts/analyze_keywords.py` to expand game recognition scope:

```python
"Game Name Keyword": {"type": "Roblox|PC/Console", "genre": "Genre", "tier": "main|sub|rising|trending"}
```
