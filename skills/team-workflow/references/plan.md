# Plan template

Use `type: Orchestration Plan`. Frontmatter rules come from the `okf-docs` skill.

````markdown
---
type: Orchestration Plan
title: "Invite flow: three packets"
description: "Boundary contract, ownership and checks for parallel work on the invite flow."
tags: [plan, orchestration]
generated: { by: human:handle, at: 2026-10-24T10:00:00Z }
---

# Invite flow: three packets

Dispatch: herdr (or in-process `worktree` / `shared`)

## Models
- worker_model: <chosen by the user at approval>
- review_model: <default: same tier as the orchestrator>
- parallel_workers: <chosen by the user at approval; recommended: the packets that can start now, capped at 5>

## Boundary contract
`POST /api/invites/redeem` returns `201 {userId, teamId}`, `409 {code: "invite_used"}`, or `422 {fieldErrors}`.

## Packets
| Packet | May write | Reads as authority | Waits for |
|---|---|---|---|
| api | `src/api/invites/**`, `tests/api/**` | contract above | nothing |
| form | `src/web/signup/**` | contract above | nothing |
| guide | `docs/guides/invites.md` | merged behavior | api, form |

## Shared files
`openapi.yaml` is owned by api. Others send change requests through their report. Packet names are lowercase, and `docs` and `swarm` are reserved.

## Checks
- api: `pnpm test api`
- form: `pnpm test web`

## Worktree setup
- api, form: `pnpm install --frozen-lockfile` before the worker starts. guide: none.
- Ports: base_port 4100, so api has 4100, form 4110 and guide 4120.

## Secrets
Not copied (default), or: `<file>` to `<packets>`, approved by <user> on <date>.

## Release boundary
The user decides on push, merge to main, and publish.

```json ownership
{"base_port": 4100, "packets": {
  "api":  {"may_write": ["src/api/invites/**", "tests/api/**"], "setup": "pnpm install --frozen-lockfile"},
  "form": {"may_write": ["src/web/signup/**"], "setup": "pnpm install --frozen-lockfile"},
  "guide": {"may_write": ["docs/guides/invites.md"]}
}}
```
````

## Setup, ports and secrets

- `setup` is optional: one shell command that makes a new worktree ready to build and test. `spawn` runs it there, with `PORT` set, before the worker starts. Use the lockfile form of the install command. A build link or a generated folder that git does not hold belongs here too.
- `setup` must leave `git status` clean, or the ownership gate fails the packet later. It runs outside the worker's sandbox and permission rules, so the user must see it in the plan.
- `base_port` is optional (default 4100). Each packet gets the base plus 10 for each packet before it in the ledger. Read-only workers start 500 above the base. Add new packets at the end, so that the ports of the others do not change. Give each run its own base if two runs can overlap.
- Never copy `.env` or another secrets file without the user's yes. Ask at approval and write the answer under "Secrets". After a yes, put the copy in the `setup` of the packets that need it, and only for a file that git ignores: `git check-ignore -q .env && cp <absolute repo path>/.env .env && pnpm install --frozen-lockfile`.
