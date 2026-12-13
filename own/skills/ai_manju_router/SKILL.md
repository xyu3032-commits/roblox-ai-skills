# AI Manga/Short Drama Skill Routing Index

32 AI manga/short drama skills are locally installed (in `~/workspace/custom-skills/`, each `skill.yaml` description contains the `[Drama · Stage]` tag). When a user requests tasks related to manga dramas, short dramas, novel adaptations, storyboards, or video prompts, first select the appropriate skill according to the intent table below, and then read its `SKILL.md` to execute. Do not guess the workflow from memory.

## Direct Routing by Intent

- When the user asks "Which skill should I install / what tools should I use to make a manga/short drama?", use `short_drama_skill_finder` (Entry & Selection, contains a list of 90+ external projects, can recommend ones not locally available).

- When the user wants to "start a manga/short drama project from scratch, continue a previous project, or check progress", use the master controls: `short_drama` (Zenstory pipeline, file-system project-based) or `short_drama_director` (Lao Li pipeline, asks the user six multiple-choice questions before starting: track, source material, model version, aspect ratio, delivery format, scene transitions).

- When the user provides "a novel/web novel to see if it can be adapted first", use `short_drama_novel_analyze` (Pre-production · Analysis & Development: chapter index, adaptation value assessment, episode candidates).

- When the user wants to "determine direction, story engine, episode map, or creative brief", use `short_drama_develop` (Pre-production · Analysis & Development).

- When the user wants to "benchmark a hit show or find reference intelligence", use `sd_recon_engine` (Pre-production · Analysis & Development: outputs a "Benchmarking Intelligence Card").

- When the user asks "What camera angle to use for this scene / how to shoot it" before reaching the storyboard draft stage, use `sd_decision_engine` (Pre-production · Analysis & Development: Director decision-making and selection).

- When the user wants to "adapt a novel into an outline, character sheet, payoff/climax list, or episode synopsis", use `novel_outline` (Outline & Character, Shuohao pipeline).

- When the user wants to "break down characters, character profiles, character design board layouts, or voice tones", use `novel_characters` (Outline & Character).

- When the user wants to "write a script, write an episode, or draft dialogue", select based on the pipeline: Shuohao pipeline uses `novel_script` (structured scenes + beat sheet, with automated duration checks), Zenstory pipeline uses `short_drama_write` (single-episode Markdown script), Lao Li pipeline uses `sd_script_engine` (6-stage screenwriting chain + roundtable review).

- When the user wants to "review drafts, find flaws, perform QC, or check continuity", use `short_drama_review` (Review & QC, reviews all project stages) or `sd_qc_engine` (finished film QC, cross-shot/cross-episode consistency ledger, audio design).

- When the user wants to "break down visual assets, character design / scene / prop settings", use `short_drama_assets` (Assets & Art) or Lao Li pipeline's `sd_asset_engine` (asset locking, three lists, material connection sheet).

- When the user wants to "generate art concept books for scenes and props", use `novel_art` (Assets & Art, Shuohao pipeline).

- When the user wants to "actually generate character reference images, three-view turnarounds, or anchor images", use `character_refs` (Assets & Art, the only skill that actually generates images; generates front full-body anchor first, then derives others).

- When the user wants "image prompts", use `short_drama_image_prompts` (Prompts); when they want "video prompts or background music prompts", use `short_drama_video_prompts` (Prompts).

- When the user wants "storyboards, storyboard panels, or keyframes", select based on the pipeline: Shuohao pipeline uses `novel_storyboard` (three-tier structure: paragraph -> storyboard -> storyboard panel), Zenstory pipeline uses `short_drama_storyboard` (freezing keyframes), Lao Li pipeline (narrative/dramatic scenes) uses `sd_storyboard_engine` (Storyboard & Staging).

- When the user wants to "arrange positioning, opening blocking, or staging", use `novel_staging` (Storyboard & Staging).

- When the user wants "action scenes, martial arts, or combat storyboards", use `sd_combat_engine` for general combat, `sd_xuanhuan_engine` for Xianxia/Xuanhuan spell combat, and `sd_real_engine` for live-action realistic fight/chase scenes (Action · Specialization).

- When the user wants to "convert storyboards into scripts ready for direct input into Seedance", use `sd_feed_engine` (Production & Delivery, the final checkpoint before delivery).

- When the user wants to "actually generate images/videos, dubbing, or production", use `short_drama_produce` (Production & Delivery; requires prior user confirmation, calls official APIs like OpenAI / Volcengine Ark / MiniMax, requires user's own API key).

- When the user wants "final editing, shot sequencing, subtitles, or delivery specifications", use `short_drama_edit` (Production & Delivery).

- When the user works on "overseas dramas, localized short dramas, or non-Chinese main text", use `sd_overseas_engine` (Genre · Specialization, layered on top of Lao Li's script pipeline); for "commentaries, historical biographies, or popular science narratives", use `sd_jieshuo_engine` (Genre · Specialization).

## Three Pipelines (Follow a single pipeline for end-to-end tasks; do not mix steps with the same name from different pipelines)

- Shuohao Pipeline (Best for novel adaptations): `novel_outline` → `novel_characters` → `novel_art` → `novel_script` → `novel_staging` → `novel_storyboard`; insert `character_refs` when actual character image generation is needed.

- Zenstory Pipeline (Most comprehensive project system): `short_drama` Master Control → `short_drama_novel_analyze` → `short_drama_develop` → `short_drama_write` → `short_drama_review` → `short_drama_assets` → `short_drama_image_prompts` → `short_drama_storyboard` → `short_drama_video_prompts` → `short_drama_produce` → `short_drama_edit`.

- Lao Li Pipeline (Industrialized feeding into Seedance): `short_drama_director` Master Control → `sd_recon_engine` → `sd_script_engine` → `sd_decision_engine` → `sd_asset_engine` → `sd_storyboard_engine` (switch to specialized skills like `sd_combat_engine` for action scenes) → `sd_feed_engine` → `sd_qc_engine`.

## Usage Guidelines

- Load only the skill required for the current stage at a time; do not load all 32 skills at once.

- `SOURCE.md` in each skill folder records upstream repositories, versions, and licenses. Scripts are bundled from upstream; read them before running, and confirm with the user before invoking external APIs.

- If this index falls out of sync with upstream updates, the main body of each skill's `SKILL.md` takes precedence, and this table should be updated accordingly.

## Upstream · Web Novel Generation Pipeline (Create novel first, then adapt into drama)

- A separate suite of 33 "Web Novel Workshop" skills is locally installed (tagged with `[Web Novel · Stage]`, category: `Writing`). They are responsible for generating novels from scratch. Produce the novel first before handing it over to the drama pipelines above for adaptation; do not attempt to force-write full novel texts using drama skills.

- When the user says "I want to write a novel / I don't know where to start", use the Web Novel pipeline entry point `start` for navigation (four entries: New / Continue / Optimize / Submit).

- When the user wants to "automatically generate a worldview, set up world settings, power systems, factions, and geography first", use `world` (Worldview Pre-construction: world rules / power systems / factions / geography / politics / economy / history + world state tracking + pre-chapter checklist); when designing cheats/systems for the protagonist, use `goldfinger`.

- Common Web Novel pipeline stages: Topic Selection `idea`/`trends`/`title` → Worldview `world` → Character Design `character`/`name` → Outline `outline` → Main Text `expand` (expand based on detailed outline) / `cowrite` (human-AI co-writing) / `spark` (one-click draft from inspiration) → Payoff/Climax `shuangdian`, Hook `hook`, Dialogue `dialogue`, Emotion `emotion` → Serialization Memory `memory`, Continuity Check `continuity` → Review `review`, De-AI Slop `deslop`/`human`, AI Slop Detection `aidetect` → Submission `submission`.

- Once the novel is written and ready for drama adaptation, return to the drama pipeline: hand over to `short_drama_novel_analyze` or `novel_outline`.
