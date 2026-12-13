---
name: roblox-luau-standards
description: Enforces clean Roblox Rojo project layout, strict Luau typing, consistent naming, modular architecture, and StyLua/Selene formatting and linting.
---

# Roblox Luau Standards

## When to Use
Use this skill when scaffolding a Rojo project, writing new `.luau` modules, or refactoring existing code.

## 1. Standard Rojo Layout
- `src/server/` -> `ServerScriptService/Server` (`init.server.luau` + `Services/`)
- `src/client/` -> `StarterPlayer/StarterPlayerScripts/Client` (`init.client.luau` + `Controllers/`, `UI/`)
- `src/shared/` -> `ReplicatedStorage/Shared` (`Config/`, `Types/`, `Net/`, `Util/`)
- `tests/` -> Headless Lune unit tests (`*.spec.luau`) for pure logic in `src/shared/`
- Root starter configs are bundled in `templates/default.project.json`, `templates/selene.toml`, and `templates/stylua.toml` (also add `.gitignore` for `*.rbxl`, `*.rbxlx`, `Packages/`, `ServerPackages/`).

## 2. Strict Luau & Naming
- Start every `.luau` file with `--!strict`. Explicitly type parameters, return values, and exported types (`export type ...`).
- Use `.luau` extensions (`.server.luau`, `.client.luau`, `.luau`).
- Naming conventions:
  - `PascalCase`: Services, Controllers, Modules, Types, Instances
  - `camelCase`: locals and functions
  - `UPPER_SNAKE_CASE`: constants

## 3. Module Structure Order
1. `--!strict`
2. `game:GetService` calls
3. `require(...)` imports
4. Types
5. Constants
6. Private state / helpers
7. Public API (`Init`, `Start`, methods)
8. `return Module`

## 4. Clean Architecture
- Keep `init.server.luau` and `init.client.luau` thin using a two-phase lifecycle: non-yielding `Init()`, then `Start()`.
- Put pure math and game rules in `src/shared/` so they can be tested headlessly with Lune.
- Avoid `_G` and `shared` globals. Run `scripts/check_luau_style.py <path>` to enforce `.luau` extensions, `--!strict`, and no `_G`/`shared` globals.
