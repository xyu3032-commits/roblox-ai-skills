---
name: roblox-security-qa
description: Enforces Roblox server-authoritative anti-exploit validation and runs the local QA pipeline (StyLua, Selene, Lune tests, and Rojo build).
---

# Roblox Security & QA

## When to Use
Use this skill when reviewing or finalizing Remote handlers, economy/combat/progression logic, or verifying builds before delivery.

## 1. Server-Authoritative Anti-Exploit Checklist
- Never trust client-sent prices, damage, currency amounts, cooldowns, or reward values; compute everything authoritatively on the server from config tables.
- Validate every remote argument: check `typeof(arg)`, enforce finite numbers (`arg == arg` and `math.abs(arg) < math.huge` to block `NaN`/`inf`), validate ranges, ownership, and alive/distance sanity.
- Enforce per-player server cooldowns / rate limits on all client-callable remotes; silently ignore or reject bursts without throwing server errors.
- Never use `RemoteFunction:InvokeClient` (exploiting clients can yield forever); use `RemoteEvent` instead.
- Keep secrets, admin lists, and reward logic strictly in `ServerScriptService` / `ServerStorage`.

## 2. Headless Unit Tests (Lune)
- Test pure `src/shared/` modules (math, drop tables, inventory, XP curves) with `lune run tests/<suite>.spec.luau`.

## 3. Local Verification Gate
Run from project root and require zero errors:
1. `python3 scripts/audit_security.py <project-dir>` (checks secrets, `InvokeClient`, `loadstring`, server-only services on client, and `typeof()` validation on `OnServerEvent`)
2. `stylua --check src/` (format with `stylua src/` if needed)
3. `selene src/` (with `std = "roblox"` in `selene.toml`)
4. `lune run` tests (when `tests/` exists)
5. `rojo build -o build.rbxl`
