---
name: youtube-game-scout
description: Scrape and analyze new game signals from YouTube subscription content, generating game discovery reports with scoring and platform classification. Suitable for monitoring channels and filtering potential games via Chrome CDP.
---

> Translated from the original Chinese (MIT, kennyzir).

# YouTube Game Scout Skill

## Overview

Automate YouTube subscription channel scraping via CDP (Chrome DevTools Protocol), identify new game discovery signals, and generate structured game discovery reports.

## Core Features

1. **CDP Scroll Scraping** — Connect to Chrome browser, scroll YouTube subscription feed, extract video metadata
2. **Game Signal Analysis** — 0-20 point signal scoring, identifying NEW/UPDATE/EMERGING keywords
3. **Platform Classification** — Distinguish Roblox/Steam/itch.io/HTML5/AAA games
4. **Report Generation** — Output Markdown format game discovery reports

## Script Descriptions

### `cdp_game_scout.js`

CDP game scouting script. Connects to browser via Chrome remote debugging port, scrolls subscription feed, and extracts video data.

**Prerequisites:**
- Chrome browser with remote debugging port enabled: `--remote-debugging-port=18800`
- Node.js environment
- `ws` npm module: `npm install -g ws`

**Usage:**
```bash
# 1. Launch Chrome (macOS)
open -a "Google Chrome" --args --remote-debugging-port=18800

# 2. Run scraping script
NODE_PATH=$HOME/.npm-global/lib/node_modules \
  node cdp_game_scout.js
```

**Output:**
- `/tmp/yt_games_final.json` — Raw video data
- Terminal outputs scraping progress

### `analyze_game_discovery.py`

Game discovery signal analyzer. Reads JSON data and outputs scored game discovery report.

**Prerequisites:**
- Python 3.7+
- No additional dependencies

**Usage:**
```bash
python3 analyze_game_discovery.py
```

**Scoring Dimensions (0-20 Points):**

| Signal | Score Range | Description |
|------|---------|------|
| NEW GAME | +5-10 | First discovery/new release |
| UPDATE | +3-5 | Game update version |
| EMERGING | +4-8 | Rising phase game |
| PLATFORM | +1-3 | Platform clarity |
| GENRE | +1-2 | Genre clarity |
| PERSONAL REVIEW | +2 | "I played/tried" hands-on signal |
| WORTH IT | +1 | Value evaluation signal |

**Output:**
- `/tmp/game_discovery_report.md` — Structured report

## Workflow

```
Manually browse subscription channel (browser tool)
    ↓
Run cdp_game_scout.js to scrape data
    ↓
Run analyze_game_discovery.py to analyze
    ↓
Generate game discovery report
    ↓
(Optional) Push to Feishu Document
```

## Configuration

- **CDP WebSocket URL**: `ws://127.0.0.1:18800/devtools/page/<TARGET_ID>`
- **Scrape Depth**: 25 scrolls (~5 days video coverage)
- **Data Storage**: `/tmp/yt_games_final.json`

## Limitations

- Requires manual YouTube login to obtain subscription feed access permissions
- Channel name extraction is affected by YouTube Shadow DOM
- Scroll depth is limited; videos beyond the window will not be scraped
- Recommended to use alongside YouTube Game Keywords cron (10:00 CST)
