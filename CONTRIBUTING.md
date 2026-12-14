# Contributing

Thanks for adding to the Roblox AI Skills collection. This repo is a categorized
catalog of AI skills for Roblox game development. Contributions are welcome via
pull request.

## What belongs here

- A **skill**: a `SKILL.md` file an AI assistant (Claude, ChatGPT, Codex,
  Gemini, Cursor, Copilot, …) can load to do a Roblox development task better.
- Original skills you wrote, or external skills whose license allows vendoring.
- Links to useful tools, plugins, and free AI services go in the README's
  Useful Links / Studio Plugins / Free AI sections — links only, no copied
  content.

## Adding an original skill

1. Create `own/skills/<skill-name>/SKILL.md`. Use a lowercase, hyphenated,
   descriptive name (e.g. `roblox-tycoon-template`).
2. Start the file with frontmatter:

   ```markdown
   ---
   name: roblox-tycoon-template
   description: One sentence saying what the skill does and when to use it.
   ---
   ```

   `name` must match the folder name. `description` is what AI routers match
   on, so include the trigger situation ("Use when …").
3. Write the body in English. A good skill has:
   - **When to Use** — the situations that should trigger it
   - **Core principles / workflow** — concrete steps, not generalities
   - **Numbers and templates** — formulas, price anchors, checklists,
     prompt templates the AI can copy
   - **Pitfalls** — mistakes that actually happen on Roblox
   - **Acceptance checklist** — how to verify the result in Studio / on device
4. Add a row to the matching category table in `README.md`:
   `| [skill-name](own/skills/skill-name/SKILL.md) | Short purpose | Original |`
   and bump that category's count and the total in the header.
5. If you wrote it with an AI assistant, credit it in the Source column
   (e.g. `Original · GPT-6.3 Astra`). Don't claim a model wrote something it
   didn't.

## Adding an external skill

License rules are strict — this repo only vendors what it may legally copy:

- **MIT / Apache-2.0 / similarly permissive**: you may copy the full text.
  Put it under `external/vendor/<Author>/<skill-name>/`, include the original
  `LICENSE` file, keep the author's attribution, and add the category row
  pointing at the vendored copy with the author in the Source column.
- **No license, or a license that forbids redistribution**: do **not** copy
  the text. Add only a link row in the category table pointing at the
  original repository, with the author in the Source column.
- Never remove attribution, never relicense someone else's work, and never
  vendor code that contains backdoors, hidden admin scripts, or credential
  harvesting. Skills are text; do not add executables or install scripts that
  run unreviewed code.

## Choosing a category

Pick the single best-fitting category from the README navigation (Architecture,
Luau, Studio Tools, Gameplay, Combat, UI, Blender, Genre Specialties,
Monetization, Publishing & Growth, AI Skills, …). One skill, one category —
no duplicate rows. If nothing fits, propose a new category in your PR
description instead of forcing it in.

## Pull request checklist

- [ ] `SKILL.md` frontmatter present, `name` matches the folder
- [ ] English, concrete steps/numbers/checklists, no placeholder text
- [ ] README row added, category count and header total updated
- [ ] External work: license checked, `LICENSE` + attribution included, or
      link-only if unlicensed
- [ ] Links in your change actually resolve
- [ ] No secrets, API keys, personal data, or invite codes other than the
      maintainer's own Free AI entries

## Style

Short sentences. Concrete numbers over adjectives. If a claim depends on
Roblox policy that changes (DevEx rates, age ratings, fees), say "check the
official docs" next to it.
