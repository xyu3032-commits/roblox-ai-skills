# Backlink Discovery — Execution Workflow

## Trigger

User says "discover backlink opportunities for [URL]" or "find backlink platforms for [URL]"

## Step 1: Parse URL

Extract target URL from user input.

## Step 2: Generate Discovery Task Prompt

Generate a complete discovery task prompt, containing:
- Target URL
- Seed keywords (extracted in real-time from URL)
- Search instructions (multi-round search, deriving long-tail words each round)
- Output instructions (write to platforms.json + generate summary.md)

## Step 3: Trigger Discovery Agent

```javascript
sessions_spawn(
  task: "【Discovery task prompt】",
  runtime: "isolated",
  cleanup: "keep"  // Retain session so user can query status
)
```

## Step 4: Immediate Return

```
Started backlink discovery task for {URL}
- Target: 300 platforms
- Discovering, running in background
- Query results: skills/backlink-discovery/memory/{domain}/platforms.json
Automatically write to summary.md upon completion
```

## Step 5: Agent Execution (Inside Isolated Session)

Agent executes the following tasks internally:

### Keyword Extraction

Extract seed keywords from URL:

```
https://robloxcalc.com
→ roblox, calculator, math, lua, game calculator, game, tool
```

### Multi-Round Search (Using web_search Tool)

Round 1: Search using seed keywords to discover initial platforms
Round 2: Derive new keywords from Round 1 results, continue search
Round 3+: Repeat until 300 platforms or no new discoveries

Search at least 5 different queries per round.

### Classification & Judgment

Evaluate each discovered platform:
- Platform type (Forum / GitHub / Wiki / Alternatives / Directory, etc.)
- Best link building method
- Relevance score (0-1)

### Write to Database

Write to platforms.json after each round (prevents loss of progress).

### Reached 300 Platforms → Stop

Generate summary.md and output final report.

## Step 6: User Query

User says "query discovery results for https://xxx.com"

→ Read platforms.json → Return summary

## Data Storage

```
memory/backlink-discovery/{extracted_domain}/
├── platforms.json      # All discovered platforms
├── keywords.json      # Keywords used
├── search_rounds.json # Records per round
└── summary.md        # Final report
```

## Notes

- Return immediately upon trigger; do not wait for discovery completion
- Discovery session runs independently in the background
- Discovery tasks for different URLs do not interfere with each other
- platforms.json appends each round without overwriting
