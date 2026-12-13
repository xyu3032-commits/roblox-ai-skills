---
name: roblox-security
description: Defensively review and harden owned Roblox experiences at client, asset, HTTP, storage, and administration boundaries. Use for server validation, rate limits, permissions, and abuse prevention.
---

# Roblox security

Use for systems that accept client input, move value, invoke external services, or import third-party content. Use `roblox-networking` for transport choice and `roblox-data-stores` for durable concurrency. Keep work focused on defensive controls in the owned project.

1. Inventory every entry path to the mutation, including remotes, prompts, touch events, callbacks, cloud operations, and admin commands. Treat all client-provided facts as hints.
2. Apply a per-action server budget before expensive work, decode bounded inputs, identify context, and resolve IDs against server-owned data. Validate permission, time, reach, availability, and invariants appropriate to the action.
3. Commit through one owner. If a validation path yields, recheck relevant state at commit. Make rewards, purchases, and retries idempotent where the same logical request can recur.
4. Keep private services and assets in server-only containers. Validate asset and dependency provenance, remove unexpected scripts before enabling an import, and keep secret/log handling outside client-visible code.
5. Record what inputs must be rejected and what evidence would show that state stayed consistent. Favor graduated mitigation and reviewable evidence over punitive action based on one noisy signal.

Working validators and a token bucket live in [examples](../../../examples/README.md). For admin panels, start from the tested [command parser and rank rules](../../../examples/genres/Admin.luau). The server must read rank from a trusted source, never from the client. Open [defensive boundary patterns](references/defense.md) for controls by channel, an illustrative numeric guard, transaction rules, text and HTTPS handling, and review evidence.

Primary references checked 2026-11-29. [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) · [Security tactics](https://create.roblox.com/docs/scripting/security/security-tactics) · [Access control](https://create.roblox.com/docs/scripting/security/access-control)
