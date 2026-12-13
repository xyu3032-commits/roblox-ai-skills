---
name: lean-workflow
description: Minimizes token, context, and time overhead using a compact project map, targeted reads, minimal diffs, and quiet batched verification.
---

# Lean Workflow

## When to Use
Use this skill across multi-turn or multi-file work to keep context small, fast, and cost-efficient.

## 1. Maintain `docs/PROJECT_MAP.md` (<120 lines)
- Keep a compact map tracking: directory layout, 1-line module summaries, Remote contracts, and current milestone (templates in `locales/en.md` and `locales/tr.md`).
- Read `docs/PROJECT_MAP.md` first in new sessions instead of scanning the entire codebase; run `scripts/project_map.py <project-dir>` to inspect `.luau` file sizes quickly and update the map whenever modules, remotes, or milestones change.

## 2. Search First, Read Narrowly
- Use `rg -n` to locate symbols before reading files; read only the needed line ranges rather than whole large files.
- Never dump generated or binary files (`Packages/`, `*.rbxl`, lockfiles) into context.

## 3. Minimal Diffs & Small Modules
- Edit only the affected lines and avoid unrelated rewrites.
- Keep modules focused and under ~250 lines (`scripts/project_map.py <project-dir> --strict` flags oversized files) so future reads and edits remain cheap.

## 4. Batch & Quiet Commands
- Chain verification into a single shell command (e.g., `stylua --check src && selene src && rojo build -o build.rbxl`).
- Cap noisy output (`head -n 40`, `git status -s`, `git diff --stat`) and avoid re-running checks when code has not changed.

## 5. Concise Summaries
- Report changed files, verification outcomes, and next steps concisely without repeating written code.
