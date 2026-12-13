---
name: roblox-game-plan
description: Plans Roblox game architecture, core gameplay loop, MVP vertical slice, client/server boundaries, Remote contracts, and DataStore schema before writing code.
---

# Roblox Game Plan

## When to Use
Use this skill when starting a new Roblox game, adding a major gameplay system, or changing architecture.

## 1. Vertical Slice First (MVP Scope)
- Define the core gameplay loop in 3–5 steps (`Action -> Feedback -> Reward -> Progression`).
- Explicitly separate **In Scope (MVP)** vs **Deferred (Post-MVP)** to prevent scope creep and keep the first playable build focused.

## 2. Client/Server & Data Contracts
- **Client/Server Split**:
  - **Server owns**: authoritative game state, economy/currency, combat and hit validation, spawns, and DataStore persistence.
  - **Client owns**: player input, camera, HUD/UI, local VFX/SFX, and cosmetic prediction.
- **Remote Contract Table**: For every remote, document:
  - `Name` | `Type` (`RemoteEvent` / `UnreliableRemoteEvent` / `RemoteFunction`) | `Direction` (`C->S` / `S->C`) | `Payload Schema` | `Rate-limit & Validation Rule`
- **DataStore Schema**: Define a versioned player profile (`schemaVersion`, default fields, and migration notes).
- **Rojo Tree Mapping**: Map `src/server`, `src/client`, and `src/shared` in `default.project.json`.

## 3. Incremental Milestones
- Break implementation into small, testable milestones where every milestone builds cleanly with `rojo build` and passes `stylua` + `selene`.

## Output
Write or update a concise, table-driven `docs/GAME_PLAN.md` before writing gameplay code using `locales/en.md` or `locales/tr.md`.
