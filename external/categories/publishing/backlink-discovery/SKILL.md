---
name: backlink-discovery
description: |
  Backlink opportunity discovery engine. User inputs a target URL, immediately starts multi-round keyword derivative searches using web_search,
  automatically stops upon discovering 300 relevant platforms, and saves results into a dedicated database for that URL.
  Unrestricted link building methods (forums/GitHub/Wiki/directories, etc.), discovery only without execution.
  Triggers: User provides URL, says "discover backlinks", "find backlink opportunities", "discover backlink opportunities".
---

> Translated from the original Chinese (MIT, kennyzir).

# Backlink Discovery — Backlink Opportunity Discovery Engine

## Core Logic

**Each URL = Independent discovery task, target 300 platforms.**

```
User inputs https://xxx.com
  → Immediately start foreground search using web_search
  → Multi-round keyword derivation, continuous discovery
  → Stop after reaching 300 platforms
  → Save results into database

Next time user inputs https://yyy.com
  → New independent discovery task
  → Respective databases, no mutual interference
```

## Triggers

```
Discover backlink opportunities for https://xxx.com (target 300)
```

## Execution Workflow (Foreground web_search)

### Step 1: Receive Task, Extract Seed Keywords

Parse target URL and extract seed keywords in real-time (not hardcoded):

```
https://robloxcalc.com
  ↓
Seed keywords: roblox, calculator, math, lua, game, game calculator, gaming, education, tool
```

### Step 2: Multi-Round web_search (Foreground Execution)

Each round uses `web_search` to query 8-12 search strings, extracting platform domains from results → classifying → evaluating relevance.

**Broaden search query thinking**, do not just search "xxx alternatives":
- Competitor + "free tools list"
- Competitor + "directory submit"
- Competitor + "community"
- Competitor + "tutorial resources"
- Competitor + "wiki"
- Competitor + "github me list"
- Competitor + "for kids/math/education"
- Competitor + "game dev"
- Competitor + "fan sites blogs"
- Competitor + "similar games"
- Competitor + "submit free"

After each round, derive new keywords from discovered results → proceed to next round.

Stop Conditions:
- Reached 300 platforms → Stop
- 2 consecutive rounds with zero new discoveries → Stop

### Step 3: Write Results to Database

Each URL has an independent database directory:

```
memory/backlink-discovery/{extracted_domain}/
├── platforms.json      # All discovered platforms (including relevance, method classification)
└── summary.md         # Summary report
```

### Step 4: Return Results

Return upon completion of discovery:
- Total platform count + P0/P1/P2 distribution
- Link building method distribution
- Top 10 high-relevance platforms
- Data storage path

When queried by the user, read database and return latest status.

## Database Reading

```
Query backlink discovery results for https://xxx.com
→ Read memory/backlink-discovery/xxx_com/platforms.json
→ Return P0/P1/P2 classification + link building method distribution + completion status
```

## Platform Classification System

| Classification | Relevance | Description |
|------|--------|------|
| 🔴 P0 | ≥0.7 | Highly relevant topic, clear backlink opportunity |
| 🟡 P1 | 0.4-0.7 | Moderately relevant, worth trying |
| 🟢 P2 | <0.4 | Weak association |

## Link Building Method Classification

| Method | Applicable Platform |
|------|---------|
| forum_post | Reddit, Discord, GameFAQs, and other communities |
| github_pr | GitHub Awesome Lists, resource lists |
| wiki_edit | Wikipedia, Fandom Wiki |
| alternatives_article | Alternatives / comparison article sites |
| directory_submit | Directory sites, product submission pages |
| guest_post | Dev.to, Hashnode, tech blogs |
| email_outreach | Any platform with contact emails |
| social_post | Twitter, LinkedIn |
| manual_review | Other methods |

## Output Format

```
# {Website} Backlink Opportunity Discovery Report

## Discovery Status
- Status: Completed
- Platform Repository: X / 300
- Discovery Time: Timestamp

## 🔴 P0 High Relevance Platforms (X)
[Table]

## 🟡 P1 Medium Relevance Platforms (X)
[Listed grouped by type]

## 🟢 P2 Low Relevance Platforms (X)

## 📊 Link Building Method Distribution
- Forum posting: X
- GitHub PR: X
- Alternatives Outreach: X
- Directory submission: X
- Others: X

## 🔄 Next Steps
Recommend executing backlink-executor to process P0 platforms
```

## Notes

- **Foreground Execution** — Run directly with web_search, do not use sessions_spawn (Playwright gets blocked by search engines)
- **Broad Thinking** — Games, education, tools, communities, blogs, GitHub, and Wiki are all backlink sources
- **Do not assume "reached the cap"** — The number of relevant platforms is often much higher than initial estimations
- **Independent Task per URL** — Different URLs do not interfere with each other
- **Target 300 Platforms** — Automatically stop upon reaching target
- **Discovery Only, No Execution** — Execution is left to backlink-executor
- **Long-term Accumulation** — Database is appended to without overwriting
