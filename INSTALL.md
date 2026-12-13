# How to Import and Use This Skill Library

528 Roblox development skills in 25 categories. Each skill is a folder containing a `SKILL.md` file (some also have reference files). You pick the skills you need — you do **not** need all of them, and you should not install all of them (see [How skills load](#how-skills-load)).

Repository: https://github.com/xyu3032-commits/roblox-ai-skills

- [How skills load](#how-skills-load)
- [How to use a skill well](#how-to-use-a-skill-well)
- [Claude Code](#claude-code)
- [Claude.ai (web / desktop)](#claudeai-web--desktop)
- [ChatGPT](#chatgpt)
- [Codex](#codex)
- [Cursor](#cursor)
- [Windsurf](#windsurf)
- [Gemini / DeepSeek / Grok / Poe / any other AI](#gemini--deepseek--grok--poe--any-other-ai)
- [Example conversation](#example-conversation)
- [Troubleshooting](#troubleshooting)
- [Which skills should I pick?](#which-skills-should-i-pick)
- [Updating](#updating)

## How skills load

A skill is plain Markdown with a small header (frontmatter):

```markdown
---
name: roblox-hit-feedback-vfx
description: Hit feedback and impact VFX for Roblox combat. Use when adding hit markers, damage numbers, knockback feel, or screen effects to attacks.
---
...the full instructions...
```

Two loading styles exist, depending on the AI:

1. **Description-triggered loading (Claude Code, Codex, and other skill-aware agents).** The agent only sees each skill's `name` + `description` at startup — that costs almost no context. When your request matches a description, the agent loads the full `SKILL.md` into context and follows it. This is why descriptions say "Use when...": they are the trigger.
2. **Manual loading (ChatGPT, Gemini, DeepSeek, Grok, Poe, paste method).** Nothing loads automatically. You attach or paste the skill text yourself, and it stays in context for that chat.

**Explicit invocation always works.** Even with auto-loading agents, you can name the skill: "Use the `roblox-particle-budget` skill for this." If a skill did not trigger on its own, naming it forces the load.

**Context cost is real.** A full skill is typically 2,000–8,000 tokens. Installing all 528 skills is pointless and harmful:

- Auto-loading agents still have to scan 528 descriptions and will trigger the wrong ones.
- Overlapping skills (this library deliberately collects several authors' takes on the same topic) will contradict each other if loaded together.
- Paste-method AIs would drown: one pasted skill already fills a large part of a small context window.

Install per project, per phase: a handful of categories while building systems, swap in VFX/audio/art skills while polishing.

## How to use a skill well

1. **State the goal, the constraints, and the current state.** Skills give the method; you supply the specifics.
   - Weak: "Make combat feel good."
   - Strong: "Use roblox-hit-feedback-vfx. Melee sword game, R15, mobile-first. Hits currently have no feedback at all. Server validates damage; effects must be client-side. Target 60fps on low-end Android."
2. **Give context the skill cannot know**: your framework (Rojo? ModuleScripts? a gun framework like XSF?), where code lives, what already exists, what must not change. Paste the relevant existing script if there is one.
3. **One skill per task.** Ask for one outcome at a time. "Build the whole game with these 9 skills" produces mush; "add recoil using this skill, then we do ADS next" produces checkable steps.
4. **Combining skills: order matters.** Load them in dependency order and say so:
   - Architecture/design skill first (decides structure), then implementation skill (writes code), then VFX/audio skill (polish), then testing/verification skill (proves it).
   - Example: `roblox-architecture` → `roblox-combat-systems` → `roblox-hit-feedback-vfx` → `roblox-device-screenshot-verification`.
   - If two skills disagree, tell the AI which one wins: "Where they conflict, follow the first skill."
5. **Verify the output, don't trust it.** Most skills in this library end with a Verification section — make the AI run it: "Now verify per the skill's Verification section and show me the results." Then check in Studio / on a real phone yourself. A skill improves the odds; it does not replace playtesting.
6. **Iterate in the same chat.** Corrections ("recoil is too strong on mobile, halve it") work better than restarting, because the skill and your constraints are already in context.

## Claude Code

### 1. Clone the library

```bash
git clone https://github.com/xyu3032-commits/roblox-ai-skills.git
```

### 2. Copy the skills you want

Personal skills (available in every project):

```bash
mkdir -p ~/.claude/skills
cp -r roblox-ai-skills/external/categories/vfx/* ~/.claude/skills/
cp -r roblox-ai-skills/own/skills/roblox-hit-feedback-vfx ~/.claude/skills/
```

Project skills (only inside one project — recommended, keeps each game focused):

```bash
cd your-game-project
mkdir -p .claude/skills
cp -r /path/to/roblox-ai-skills/external/categories/gameplay/* .claude/skills/
cp -r /path/to/roblox-ai-skills/external/categories/data/* .claude/skills/
```

Windows (PowerShell):

```powershell
git clone https://github.com/xyu3032-commits/roblox-ai-skills.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills"
Copy-Item -Recurse roblox-ai-skills\external\categories\vfx\* "$env:USERPROFILE\.claude\skills\"
```

Each skill must end up as its own folder containing `SKILL.md`, e.g. `~/.claude/skills/roblox-hit-feedback-vfx/SKILL.md`. Do not copy the whole `categories/` tree as one folder, and do not copy `README.md` files from category folders.

### 3. Restart and use

Restart Claude Code so it rescans the skills directory. Then either let descriptions trigger automatically ("add hit feedback to my sword" → the VFX skill loads), or invoke by name: "Use the roblox-hit-feedback-vfx skill."

## Claude.ai (web / desktop)

1. Open **Settings → Capabilities → Skills** (Skills require a plan that includes them).
2. Click **Upload skill**. Upload a zipped skill folder, or the `SKILL.md` file itself if the folder has no extra references.
3. Enable the skill in the list.
4. Start a chat and describe your task; Claude loads the skill when the description matches, or name it explicitly.

Upload only the skills for your current project — the same "don't install everything" rule applies. If your plan has no Skills, use the [paste method](#gemini--deepseek--grok--poe--any-other-ai); it works in Claude.ai too.

## ChatGPT

ChatGPT does not load `SKILL.md` folders natively. Three ways, best first:

### Custom GPT (Plus / Team / Enterprise)

1. Create or edit a GPT → **Configure → Knowledge → Upload files**.
2. Upload the `SKILL.md` files you want. Rename each file to its skill name first (e.g. `roblox-hit-feedback-vfx.md`) so you can refer to it by name.
3. In **Instructions**, add:

   ```text
   You are a Roblox development assistant. Your knowledge files are skills.
   When a request matches a skill, follow that skill's workflow, platform
   pitfalls, and verification steps. If no skill matches, say so before
   improvising. Never invent Roblox API names.
   ```

4. Save and chat. Name the skill in your prompt when you want a specific one: "Follow roblox-particle-budget for this effect."

### Project / chat attachment

Create a Project (or open a chat), attach 1–5 `SKILL.md` files for the task, and say: "Follow the attached skills." Attachments are per-chat context, so re-attach in new chats. Best for one-off tasks.

### Paste

See the [paste method](#gemini--deepseek--grok--poe--any-other-ai) below — it works in the free tier too.

## Codex

```bash
git clone https://github.com/xyu3032-commits/roblox-ai-skills.git

# Personal skills
mkdir -p ~/.codex/skills
cp -r roblox-ai-skills/external/categories/vfx/* ~/.codex/skills/

# Or project skills
mkdir -p .codex/skills
cp -r roblox-ai-skills/external/categories/gameplay/* .codex/skills/
```

Restart Codex. Skills trigger by description, or invoke by name in your prompt.

## Cursor

Cursor reads project rules from `.cursor/rules/`:

1. Clone the library (see above).
2. For each skill you want, copy its `SKILL.md` into `.cursor/rules/` renamed to `<skill-name>.mdc`, or paste the skill body into a rule file.
3. Set the rule to apply when relevant (agent-requested / glob-scoped), or reference it in chat with `@<skill-name>`.

Keep the active rule set small — Cursor includes matching rules in context, and ten long rules crowd out your code.

## Windsurf

Same idea: put skill contents into `.windsurf/rules/` (one file per skill), keep the set small, and reference the skill by name in Cascade chat when you want it applied.

## Gemini / DeepSeek / Grok / Poe / any other AI

These have no native skill loading. Two options:

**Attach/upload** the `SKILL.md` file if the AI supports file uploads, then say "Follow the attached skill."

**Paste method** (works everywhere, including free tiers):

```text
Follow this skill exactly:

<paste the full SKILL.md here>

My task: <your task, constraints, and current state>
```

Tips for paste method:

- One skill per chat. Two pasted skills is the practical maximum; more dilutes both.
- If the skill references other files in its folder (e.g. `references/...`), paste those too, or pick a self-contained skill.
- Long skills may exceed free-tier message limits — trim the Tuning Checklist section first; keep Workflow, Pitfalls, and Verification.

## Example conversation

You installed the VFX category into Claude Code. A good session looks like:

> **You:** Use the roblox-hit-feedback-vfx skill. I'm adding hit feedback to a melee sword in my R15 game. Damage is validated on the server; all effects must be client-side. Mobile-first, target 60fps on low-end Android. Current state: hits do damage with zero feedback.
>
> **AI:** *(loads the skill, proposes hit marker + damage numbers + brief hit-stop, writes the client script)*
>
> **You:** Implement it, then verify per the skill's Verification section. Show me what to check in Studio.
>
> **AI:** *(implements, lists verification steps: swing at a dummy, check marker timing, check no server replication of effects, profile on mobile)*
>
> **You:** Damage numbers overlap when hitting crowds. Fix using the skill's stacking rules, keep everything else.

Note the pattern: name the skill, give constraints and current state, demand verification, iterate on one problem at a time.

## Troubleshooting

**The skill didn't trigger.**
- Name it explicitly: "Use the `<skill-name>` skill." This always works.
- Check the folder structure: it must be `<skills-dir>/<skill-name>/SKILL.md`, not nested one level deeper (`categories/vfx/<skill>/SKILL.md` copied as-is will not be found).
- Check the frontmatter survived the copy: the file must start with `---`, `name:`, `description:`, `---`.
- Restart the agent after copying; most scan skills only at startup.
- Your request may not match the description's trigger words. Rephrase with the skill's own vocabulary, or just name it.

**Two skills conflict.**
- This library collects multiple authors; overlaps are expected. Install only one skill per topic per project, or tell the AI which wins: "Where skills conflict, follow `<skill-name>`."
- Original skills (Source column: **Original**) reflect this library's own verified practice; prefer them on conflicts about platform pitfalls.

**I updated the library but nothing changed.**
- `git pull` updates the clone, not your copies. Re-copy the folders you use (see [Updating](#updating)), then restart the agent.
- Paste-method chats never update: start a new chat with the new text.

**Windows paths.**
- Personal Claude Code skills: `C:\Users\<you>\.claude\skills\`. Codex: `C:\Users\<you>\.codex\skills\`.
- Use PowerShell `Copy-Item -Recurse` as shown above; Explorer drag-and-drop also works — just keep one folder per skill.
- If `git` is missing, use GitHub's **Code → Download ZIP** button and unzip instead of cloning.

**The AI ignores parts of the skill.**
- Long skills get skimmed. Point at the section: "Follow the Platform Pitfalls section literally."
- Ask for the verification step explicitly; it forces the AI to re-read the skill.
- Split the task: one skill, one outcome, then iterate.

## Which skills should I pick?

- Browse the [category index](README.md) and take the categories matching your current work.
- Solid starter set: Architecture & Code, Luau Language, Gameplay Systems, UI & Interface, Data & Saving, Performance, Security & Anti-Cheat.
- Add ✨ VFX, 🎵 Audio & Animation, and 🧊 Art & Modeling when polishing.
- Skills marked **Original** in the Source column were written for this library; others keep their original authors' licenses (see `external/vendor/<author>/LICENSE`).

## Updating

```bash
cd roblox-ai-skills && git pull
```

Then re-copy the folders you use into your skills directory and restart your agent. Skills are plain Markdown — no build step, no dependencies.
