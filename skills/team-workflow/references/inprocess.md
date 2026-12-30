# In-process fallback

Use when the herdr preflight exits 3: no herdr, or teams are off. Say so to the user before dispatch. Gate, plan, approval, ledger, merge and close stay as in the skill.

## Modes

| Mode | Use when | Workers | Gate |
|---|---|---|---|
| `worktree` | The repo has a commit to branch from and packets are large | `hack-kit:packet-worker`, own worktree and branch, commits itself | `check_ownership.py --packet` on branches |
| `shared` | Early project, no stable base, or many small packets | `hack-kit:packet-worker-shared`, one tree, never runs git write commands | `check_ownership.py --shared` once after the wave, then you commit per packet |

Preflight, without `--herdr`:

```shell
python3 "${CLAUDE_SKILL_DIR}/scripts/preflight.py" --root .
```

A subagent worktree branches from your last commit only when `worktree.baseRef` is `head`. If the preflight reports `baseRef`, ask the user, then run it again with `--fix`. That writes the setting to `.claude/settings.json`. Shared mode needs only the clean tree.

The plan and briefs live in the docs home, outside git by default, and are passed by absolute path. If the user chose a docs home inside the repo, commit them too and add each brief to its packet's `may_write`.

## Dispatch

1. For each packet, write a brief with the `session-handoff` skill (subagent kind). Then run the preflight again. In worktree mode nothing runs `setup` or sets `PORT` for the worker, so write three things into the brief: the packet's `setup` command, to run first and to stop and report if it fails; its port from the ledger; and the rule that `.env` and other secrets files are not copied without the user's yes.
2. Start independent packets together with the Agent tool, one call each in a single message, with the plan's `worker_model` as the model (the reviewer gets `review_model`). Read-only packets run in place with `hack-kit:reviewer` or a plain agent.
3. Name each subagent after its packet. Record the returned agent ID and time in the brief. Continue or correct a subagent by message instead of starting a new one.
4. The dispatch prompt gives the brief's absolute path and the packet name only. The agent definition carries the rules.
5. Wait for task notifications. Do not poll.

## Collect

Each worker writes its Report into its brief file and ends with at most 5 lines. Read the Report file when you need it; do not paste reports into your own context. Run each packet's checks yourself, once, after the whole wave stops editing.

Shared mode: check the tree once with every packet name. It cannot say who wrote a file, so commit each packet with the explicit file list from its Report and treat a listed file outside that packet's globs as a violation.

```shell
python3 "${CLAUDE_SKILL_DIR}/scripts/check_ownership.py" --plan <plan-file> --shared <name> <name>
```

For a second opinion on a wave, dispatch `hack-kit:reviewer` on the diff. Remove the worktrees and branches you created after the merge.

## Codex without herdr

| Step | Do |
|---|---|
| Agents | Codex plugins cannot ship agents. Run `python3 <plugin root>/scripts/install_codex_agents.py` once (the plugin root is `<this skill's folder>/../..`). It installs `hack_kit_packet_worker`, `hack_kit_packet_worker_shared` and `hack_kit_reviewer` into `$CODEX_HOME/agents/` (default `~/.codex/agents/`). Run it before the session or restart Codex after. `--uninstall` removes them |
| Mode | Prefer `shared`: workers never run git, so the `workspace-write` sandbox needs no approvals. For worktree mode, create each one with `git worktree add ../<repo>.<packet> -b <packet> HEAD`, put its path in the brief, and run the preflight with `--host codex`. Every worktree commit asks for approval |
| Dispatch | Ask Codex to spawn one subagent per packet with the matching custom agent, with the brief path and packet name, and wait for all of them |
| Correcting | Inspect, steer or stop threads with `/subagents`. Correct a worker by starting a fresh one from its brief |
| Limits | At most 5 at once. Codex also limits threads per session (`agents.max_concurrent_threads_per_session`) |

Codex does not document whether in-process subagents load `AGENTS.md`, so put every rule a worker needs into its brief.
