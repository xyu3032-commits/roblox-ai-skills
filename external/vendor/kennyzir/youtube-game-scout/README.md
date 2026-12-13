# YouTube Game Scout

Automate YouTube subscription channel scraping via CDP to identify new game discovery signals.

## Quick Start

### 1. Launch Chrome Remote Debugging

```bash
# macOS
open -a "Google Chrome" --args --remote-debugging-port=18800

# Windows
chrome.exe --remote-debugging-port=18800

# Linux
google-chrome --remote-debugging-port=18800
```

### 2. Install Dependencies

```bash
npm install -g ws
```

### 3. Run Scraping

```bash
NODE_PATH=$HOME/.npm-global/lib/node_modules \
  node scripts/cdp_game_scout.js
```

### 4. Analyze Results

```bash
python3 scripts/analyze_game_discovery.py
```

## Directory Structure

```
youtube-game-scout/
├── SKILL.md           # Skill documentation
├── README.md          # This file
└── scripts/
    ├── cdp_game_scout.js      # CDP scraping script
    └── analyze_game_discovery.py  # Signal analyzer
```

## Signal Scoring

Goal: Mine trending hot and new games for SEO traffic arbitrage.

| Score | Type | Description |
|------|------|------|
| 15-20 | High Certainty | New release + strong signal |
| 8-14 | Medium Certainty | Rising phase / follower content |
| 0-7 | Low Certainty | Old game / weak signal |

## Applicable Scenarios

- YouTube subscription channel batch analysis
- Game discovery SEO content research
- Roblox/Steam/itch.io new game monitoring
