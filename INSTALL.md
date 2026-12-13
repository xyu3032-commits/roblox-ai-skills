# How to Import This Skill Library into Your AI

516 Roblox development skills, organized in 25 categories. Each skill is a folder containing a `SKILL.md` file (plus optional references). Pick the skills you need — you do not need all of them.

Repository: https://github.com/xyu3032-commits/roblox-ai-skills

## Claude (Claude Code / Claude.ai)

### Claude Code (recommended)

Clone the repo and copy the skill folders you want into your skills directory:

```bash
git clone https://github.com/xyu3032-commits/roblox-ai-skills.git

# Personal skills (available in every project)
mkdir -p ~/.claude/skills
cp -r roblox-ai-skills/external/categories/vfx/* ~/.claude/skills/
cp -r roblox-ai-skills/own/skills/* ~/.claude/skills/

# Or project skills (only inside one project)
mkdir -p .claude/skills
cp -r roblox-ai-skills/external/categories/gameplay/* .claude/skills/
```

Restart Claude Code. Claude reads each `SKILL.md` description and loads the full skill automatically when your request matches. You can also invoke one directly, e.g. "use the roblox-hit-feedback-vfx skill".

### Claude.ai (web / desktop)

1. Open **Settings → Capabilities → Skills** (requires a plan with Skills enabled).
2. Click **Upload skill** and upload the skill folder (zipped) or its `SKILL.md`.
3. Enable the skill, then start a chat — Claude applies it when relevant.

If Skills are not available on your plan, use the copy-paste method below.

## ChatGPT

ChatGPT does not load `SKILL.md` folders natively. Use one of these:

### Custom GPT (Plus / Team / Enterprise)

1. Create or edit a GPT → **Configure → Knowledge → Upload files**.
2. Upload the `SKILL.md` files you want (rename them so each file name matches its skill, e.g. `roblox-hit-feedback-vfx.md`).
3. In **Instructions**, add: "When a request matches a skill in your knowledge files, follow that skill's steps, platform pitfalls, and verification method."

### Project / chat attachment

Start a Project or chat, attach the `SKILL.md` files for the task, and say: "Follow the attached skills." Best for a small set (1–5 skills) per task.

### Copy-paste (any AI, free)

Open the skill in this repo, copy the full `SKILL.md` text, and paste it at the start of your prompt:

```text
Follow this skill exactly:

<paste SKILL.md here>

My task: <your task>
```

## Codex / Cursor / Windsurf / other coding agents

Most coding agents read instruction files from your project:

```bash
git clone https://github.com/xyu3032-commits/roblox-ai-skills.git
```

- **Codex**: copy skill folders into `~/.codex/skills/` (personal) or `.codex/skills/` (project).
- **Cursor**: put skill contents into `.cursor/rules/` as `.mdc` files, or reference them from your rules.
- **Windsurf**: put skill contents into `.windsurf/rules/`.
- **Generic `AGENTS.md` agents**: append the skills you use to `AGENTS.md`, or link the folders and tell the agent to read the relevant `SKILL.md` before starting.

## Any other AI (Gemini, DeepSeek, Grok, Poe, ...)

Use the copy-paste method above, or attach/upload the `SKILL.md` file if the AI supports file uploads. One skill per task works best; stacking many skills in one prompt dilutes them.

## Which skills should I pick?

- Browse the [category index](README.md) and take the categories matching your current work.
- A solid starter set: Architecture & Code, Luau Language, Gameplay Systems, UI & Interface, Data & Saving, Performance, Security & Anti-Cheat.
- Add ✨ VFX, 🎵 Audio & Animation, and 🧊 Art & Modeling when polishing.
- Skills marked **Original** in the Source column were written for this library; others keep their original authors' licenses (see `external/vendor/<author>/LICENSE`).

## Updating

```bash
cd roblox-ai-skills && git pull
```

Then re-copy the folders you use. Skills are plain Markdown — no build step, no dependencies.
