---
name: backlink-intelligence
description: |
  AI/Tools directory backlink intelligence collection and evaluation. Used when seeking backlink opportunities for projects, including:
  (1) Search free AI tool directories, SaaS directories, startup directories
  (2) Batch evaluate target sites' pricing/login/review requirements
  (3) Record backlink submission results into memory file
  (4) Generate pending submission lists
  Trigger scenarios: User requests "submit backlinks", "find directories", "increase exposure", "backlink intelligence", etc.
---

> Translated from the original Chinese (MIT, kennyzir).

# Backlink Intelligence

## Overview

Automatically collect and evaluate backlink opportunities in AI tool directories, SaaS directories, etc., improving backlink submission efficiency.

## Workflow

### Step 1: Determine Target Project Information

Collect website information to be submitted:
- Website URL
- One-line description
- Detailed description (optional)
- Category tags
- Contact email

> If not provided by the user, use project default information or ask the user

### Step 2: Search Directories

Search using the following keywords (select based on target type):

**AI/Agent Related**:
- `AI tools directory submit free 2026`
- `AI agent marketplace directory submit`
- `submit your AI tool free`
- `LLM agent tools directory`

**General SaaS/Startup**:
- `SaaS tools directory submit free`
- `free startup directories submit`
- `submit your startup free`

**Gaming/Tools**:
- `gaming tools directory submit free`
- `Roblox tools directory submit`
- `developer tools directory free`

**Chinese Directories**:
- `AI tools directory submission` (originally a Chinese-language query)
- `tools directory listing` (originally a Chinese-language query)

### Step 3: Evaluate Targets

Use browser to visit submit pages and evaluate the following conditions:

| Condition | Evaluation Criteria |
|------|----------|
| Paid? | Check pricing page, $0=free, others=paid |
| Login? | Registration/login required=account needed |
| Review? | Review period exists=record duration |
| Form? | Complex form=low efficiency |

**Judgment Criteria**:
- ✅ Submissible: Free, no login required, simple form
- ⚠️ Pending: Account/verification required
- ❌ Abandon: Paid, complex login required, image upload required

### Step 4: Record Results

Write results into `memory/[ProjectName]-BacklinkRecord.md`, format:

```markdown
# [ProjectName] Backlink Submission Record

## Website Information
- **Website**: [URL]
- **Description**: [Description]
- **Category**: [Category]

## ✅ Successfully Submitted
| Directory | URL | Status | Notes |
|------|-----|------|------|

## ❌ Failed/Abandoned
| Directory | Reason | Date |
|------|------|------|

## 📊 Statistics
- **Successful**: X
- **Failed**: X

## 🔄 Pending Items
- [Todo items]
```

### Step 5: Output Checklist

Report to the user:
- Number of successfully submitted directories
- Failed/abandoned directories and reasons
- Pending items (accounts needing user cooperation, etc.)

## Common Directory Reference

### Known Free/Simple
| Directory | URL | Notes |
|------|-----|------|
| AI Tool Hunt | https://aitoolshunt.com | Free, email required |
| StartupInspire | https://www.startupinspire.com | Has free option, registration required |

### Known Paid
| Directory | Pricing | Notes |
|------|------|------|
| Futurepedia | $247+ | Expensive |
| Toolify | $99 | Medium |
| TAAFT | $49-347 | Medium |
| Aitoolnet | $9.9 | Cheap |

### Known Login Required
- BetaList (X login)
- 600.tools (Google/GitHub)
- SaaSHub (Domain email verification)

## Tips

1. **Batch Testing**: Test 5-10 directories first to quickly gauge success probability
2. **Prioritize Free**: Most AI directories charge fees in 2026; free ones are rare
3. **Chinese Directories**: Less competition, potentially easier to pass review
4. **GitHub Lists**: awesome-xxx series allow submitting PRs
5. **Community Posting**: Reddit indiehackers, r/aiagents, etc.
