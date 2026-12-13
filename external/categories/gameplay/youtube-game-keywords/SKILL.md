---
name: youtube-game-keywords
description: |
  YouTube subscription channel game keyword extraction tool. Automatically scrapes subscribed channels' videos, identifies game keywords,
  categorizes them into tracks like Roblox / Indie Games / Console & PC, and generates structured daily reports.
  Triggers: YouTube game keywords daily report / YouTube subscription feed / game popularity / YouTube game keywords.
---

> Translated from the original Chinese (MIT, kennyzir).

# YouTube Game Keywords Skill

Extract game-related content from YouTube subscription channels, identify game keywords, and generate a structured daily report.

---

## 🚀 Quick Start

### Prerequisites

| Dependency | Description |
|------|------|
| **OpenClaw** | This skill runs in the OpenClaw environment (https://openclaw.ai) |
| **Feishu Bot** | Requires a configured Feishu Bot with `feishu_doc` / `message` tool permissions |
| **Browser Tool + YouTube Login State** | Used to scrape subscription pages (⚠️ Must be logged into YouTube, see details below) |
| **OpenClaw Browser Configuration** | See "Browser Configuration Instructions" section |

### Required Permissions for Feishu Bot

| Permission Name | Permission ID | Usage |
|---------|---------|------|
| **Docs** | `docx:document` | Create Feishu Cloud Docs and write daily reports |
| **Send Message** | `im:message:send_as_bot` | Send Feishu messages to users |
| **Read Message** | `im:message` | Message interaction (optional) |

> 💡 Permission enablement path: Feishu Open Platform → Developer Console / Apps → Permission Management → Search permission name → Enable

### Environment Variables

| Variable | Description | Required |
|------|------|------|
| `FEISHU_TARGET_USER` | `open_id` of the target user for Feishu notifications | Optional (defaults to sending to the current conversation user) |

### ⏰ Scheduled Task Configuration

This skill supports automatic daily execution. Create the following cron job in OpenClaw:

**Creation command:**
```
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


**Full Cron Job JSON (Used when creating manually):**
```json
{
  "name": "YouTube Game Keywords Daily Report",
  "schedule": { "kind": "cron", "expr": "0 10 * * *", "tz": "Asia/Shanghai" },
  "sessionTarget": "isolated",
  "payload": {
    "kind": "agentTurn",
    "message": "Use youtube-game-keywords skill to execute YouTube subscription channel game keyword daily report task. Execute according to the full skill process: 1. Try running official script first (degrade to using browser to scrape YouTube subscription page if timed out) 2. Organize game keyword daily report 3. Send Feishu message to Feishu user 4. Create Feishu Cloud Doc and write full report 5. Attach document link in Feishu message",
    "timeoutSeconds": 900
  },
  "delivery": {
    "mode": "announce",
    "channel": "feishu",
    "to": "user:YOUR_OPEN_ID",
    "accountId": "default",
    "bestEffort": true
  }
}
```

**Parameters Description:**
| Parameter | Value | Description |
|------|-----|------|
| `schedule.expr` | `0 10 * * *` | Executes daily at 10:00, configurable to other times |
| `delivery.to` | `user:ou_xxxx` | Replace with the `open_id` of the Feishu user receiving notifications |
| `timeoutSeconds` | `900` | 15-minute timeout to cover browser scraping duration |
| `sessionTarget` | `isolated` | Runs in an isolated session without affecting the main conversation |

---

## 🔐 Browser Configuration Instructions (Must Complete First)

### Why is login state required?

YouTube subscription page `/feed/subscriptions` **cannot be accessed by unauthenticated users**. Without logging in, you only see "Recommended subscriptions" content, not your actual subscription list.

OpenClaw's browser and your local browser **share the same browser profile**, so:

1. You log into YouTube in Chrome/Safari/Edge
2. OpenClaw browser opens the subscription page automatically carrying your login state

### Configuration Steps

**Method 1: Use an existing Chrome profile (Recommended)**

```bash
# Find your Chrome profile directory
# macOS default:
# ~/Library/Application Support/Google/Chrome/

# Start OpenClaw browser using the specified profile
openclaw browser start --profile ~/Library/Application\ Support/Google/Chrome/Default

# Then manually log into YouTube in the browser (only needed once)
```

**Method 2: Start a dedicated Chrome profile for OpenClaw**

```bash
# 1. Create a new Chrome profile directory
mkdir -p ~/openclaw-browser-profile

# 2. Start OpenClaw browser specifying this profile
openclaw browser start --profile ~/openclaw-browser-profile

# 3. First time use: Browser opens https://www.youtube.com and log in
# Login state will be maintained automatically for subsequent runs
```

### Verify Configuration Success

Run in OpenClaw:

```javascript
browser(action=open, url="https://www.youtube.com/feed/subscriptions")
// Wait for page to load (3-5 seconds), then:
browser(action=snapshot)
// If you see "Subscriptions" content (channel list) instead of a "Sign in" prompt, configuration is successful
```

### ⚠️ FAQ

| Issue | Cause | Solution |
|------|------|------|
| Page shows "Sign in to YouTube" | Browser has no YouTube login state | Manually log into YouTube in OpenClaw browser |
| Opens successfully but video list is empty | Subscription list is empty or page hasn't finished loading | Page requires multiple scrolls to trigger lazy loading |
| Error "not logged in" | `fetch_subscriptions.sh` detected unauthenticated state | Log into YouTube in browser first |
| Cron job fails to capture data | Scheduled task browser session differs from manual session | Ensure browser profile persistence |

---

## 📁 Skill File Description

```
youtube-game-keywords/
├── SKILL.md                        # Standard Skill format (this file)
├── README.md                       # Instructions (including Python script mode)
└── scripts/
    ├── fetch_subscriptions.sh       # OpenClaw Agent scraping script
    └── analyze_keywords.py         # Pure Python keyword analysis (no API key required)
```

---

## 📋 Execution Workflow

### Step 1: Scrape YouTube Subscription Page via Browser

> ⚠️ **Important**: Before executing this step, confirm that OpenClaw browser is logged into YouTube (see configuration instructions above).

```javascript
browser(action=open, url="https://www.youtube.com/feed/subscriptions")
```

After the page finishes loading (3-5 seconds recommended):
```javascript
browser(action=snapshot, refs="aria")
```

**Must scroll multiple times** (due to infinite scroll list):
```javascript
browser(action=act, kind="press", key="End", times=5)
```

Parse video list on page, extract:
- `title`: Video title
- `channel_name`: Channel name
- `view_text`: View count (e.g. "123K views")
- `published_text`: Publish time (e.g. "2 days ago")
- `url`: Video link

### Step 2: Identify Game Keywords

Use `scripts/analyze_keywords.py` (pure rules, no API key required):

```bash
python3 scripts/analyze_keywords.py data/videos.json --output data/report.txt
```

Or use Agent directly for LLM classification.

Game Categorization:

| Category | Description |
|------|------|
| Roblox | Roblox-related content |
| Indie Games | Deckbuilder / Roguelike / Horror / Adventure, etc. |
| Console/PC Blockbusters | AAA / Mainstream games |
| Livestream | Twitch / Livestream related |
| Others | Not belonging to above categories |

### Step 3: Organize Daily Report Format

```
📺 YouTube Subscribed Channels Daily — YYYY-MM-DD

【Today's Summary】One sentence summary of today's most significant trend

【Roblox Track】
- [Game Name] — [Channel] — [Views] — [One-line Description]

【Indie Game Track】
- [Game Name] — [Channel] — [Views] — [One-line Description]

【Console/PC Track】
- [Game Name] — [Channel] — [Views] — [One-line Description]

【Indie Games Worth Watching】(Non-Roblox games with views >50K)
| Game | Channel | Views | Genre | Highlights |

【Algorithm Traffic Curiosities】(High views but non-mainstream content)
| Game | Channel | Views | Curiosity Point |
```

### Step 4: Send Feishu Message

```javascript
message(action=send, channel="feishu", target="user:$FEISHU_TARGET_USER", message=Full report content)
```

### Step 5: Create Feishu Cloud Doc

```javascript
feishu_doc(action=create, title="YouTube Subscribed Channels Daily YYYY-MM-DD", owner_open_id="$FEISHU_TARGET_USER")
feishu_doc(action=write, doc_token=<created doc token>, content=Full report content)
```

### Step 6: Attach Document Link in Feishu Message

---

## 🔧 Python Script Mode (Command Line Only, No Agent Required)

```bash
# 1. Fetch data
chmod +x scripts/fetch_subscriptions.sh
./scripts/fetch_subscriptions.sh ./data/videos.json

# 2. Analyze keywords
python3 scripts/analyze_keywords.py ./data/videos.json --output ./data/report.txt

# 3. View report
cat ./data/report.txt
```

> ⚠️ Running standalone also requires ensuring `openclaw` CLI is logged into YouTube before running (log in once in browser).

---

## ⚠️ Notes

1. **YouTube login state is mandatory**: If Browser is not logged in, it cannot scrape subscription pages at all. This is a YouTube restriction and cannot be bypassed.
2. **Content with views >100K** is prioritized.
3. **When no game content**: Note "No game-related updates in subscribed channels today".
4. **Obtaining open_id**: Feishu user `open_id` can be retrieved from event payload when Bot receives a message.
5. **This skill does not contain any API Keys**; all external dependencies are integrated via environment variables or local scripts.
6. **Browser profile must be persisted**: In scheduled task scenarios, ensure the browser profile is not wiped every time, forcing re-login.
