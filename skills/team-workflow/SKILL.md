---
name: team-workflow
description: team-workflow runs parallel work with the main session as orchestrator and cost-effective model workers in herdr split panes, one git worktree per packet with disjoint file ownership, a plan the user approves, an ownership gate and a read-only reviewer. Falls back to in-process subagents without herdr. Use when a task has two or more parts that can run in parallel and touch different files. Not for sequential work or a single change (do it directly).
---

# Team workflow

`${CLAUDE_SKILL_DIR}` is this skill's folder. In Codex and other hosts, use the folder that holds this SKILL.md instead.

Parallel workers cost coordination: contracts, briefs, a merge gate, and your own context. Use them only when the parts are independent. Otherwise do the work directly.

You are the orchestrator. You plan, dispatch, gate and merge. Workers write the code.

## Models

- The orchestrator is the main session. It should run on the strongest reasoning model the host has. If it does not, tell the user.
- `worker_model`: one cost-effective model for all workers of the run. The user chooses it at plan approval.
- `review_model`: the reviewer's model. Default: the same tier as the orchestrator.

Both are written into the plan and passed to `spawn` as `--model`. `spawn` has no default and refuses to start without it.

Paths below that start with `docs/` are under the docs home. See the `okf-docs` skill.

## Dispatch paths

| Path | Use when | Workers |
|---|---|---|
| herdr (primary) | the herdr preflight passes | worker processes in split panes, model `worker_model` |
| in-process (fallback) | herdr is unavailable or teams are off | subagents, see [references/inprocess.md](references/inprocess.md) |

If you fall back, tell the user first and say why.

Fixed rules on both paths:

- Workers are leaves: no subagents, no teammates.
- At most 5 workers at once. More packets run in waves. A finished herdr worker still counts until you tear it down.
- Code writers on the herdr path get one plain `git worktree` per packet, `<repo>.<packet>` on branch `<packet>`. Not worktrunk. You merge them one at a time.
- Push, publish and merge to the main branch stay with the user.

If `~/.claude/swarm.md` exists, read it first and obey its limits and approval gates. This skill changes two of its mechanics: status files replace `SendMessage` delivery (it does not reach herdr panes), and plain `git worktree` plus `git merge` replace `wt-switch-create`, `wt merge` and `wt remove`.

## 1. Gate

Proceed only if all hold:

- Two or more packets that can start without each other's output.
- Each packet has its own write set, with no file shared. Tests count: each packet owns the tests for its files, and shared helpers get one owner.
- The interface between packets can be written down before work starts.

If not, say so and work sequentially.

## 2. Plan

Write the plan to `docs/subagent-handoffs/plan_<timestamp>.md` with the template in [references/plan.md](references/plan.md), following the `okf-docs` skill. It decides `worker_model`, `review_model`, the boundary contract, the ownership table, shared files, checks, worktree setup, ports, secrets, dispatch path and release boundary.

The ownership table is also a fenced `json ownership` block. It is the ledger the gate and `spawn` read, and the only source of ownership. It also holds each packet's optional `setup` command and the run's `base_port`. A scope change goes through you: edit the ledger and commit it before the worker continues. Never widen a worker's scope by message.

## 3. Approve

Show the plan: packet count, path, `review_model`, and each `setup` command. If a packet needs `.env` or another secrets file, ask if it may be copied. Without a yes, it is not copied. Ask the user to approve it with AskUserQuestion (omp: `ask`, see the omp orchestrator section of [references/herdr.md](references/herdr.md); in Codex, or without such a tool, ask in chat and wait). In the same question, ask how many workers to run in parallel, and preselect your recommendation with its reason: the packets that can start without waiting, capped at 5, or fewer when the ownership table leaves little real parallelism. Also ask for `worker_model` with the host's options (Claude: `sonnet` or `haiku`; omp: a model id or a role such as `@smol`; Codex: a model id). Write the answers into the plan. Dispatch only in a turn after the approval arrives. Never ask and dispatch in the same turn.

Then commit the skeleton: the contract files and the empty module layout every packet builds on. Commit it before any worktree exists, and keep its commit id as the base for the gate.

## 4. Preflight

Find your own pane, then check:

```shell
herdr pane list --workspace "$HERDR_WORKSPACE_ID"
python3 "${CLAUDE_SKILL_DIR}/scripts/preflight.py" --root . --herdr --own-pane <pane-id>
```

Your pane is the one with this session's title and status `working` (run preflight outside an `ask` in omp: during one the pane shows `blocked`). Never use `--current`, and do not trust `$HERDR_PANE_ID`: in background sessions it can point at another session's pane. If two panes match, ask the user.

Exit 3 means herdr dispatch is not possible: take the fallback. Exit 1 means fix the finding first.

## 5. Dispatch

Read [references/herdr.md](references/herdr.md) before the first spawn.

1. Make the run dir `<repo>.swarm/run_<timestamp>/` next to the repo, outside git. It is the ledger: briefs, status files, `state.json`, your findings. Note the plan path and base commit in `findings.md` there.
2. Write `briefs/<packet>.md` per worker from [references/brief.md](references/brief.md).
3. Spawn. The script makes each worktree, runs the packet's `setup` in it, splits a pane with the worker's own `PORT`, starts the worker, retries a busy pane, checks that the worker is ready and sends the first prompt, one worker at a time:

```shell
python3 "${CLAUDE_SKILL_DIR}/scripts/herdr_workers.py" spawn --run <run-dir> --from-pane <pane-id> --base <base-commit> --plan <plan-file> --model <worker_model> --packet <name> <name>
```

Read-only work (research, audit) takes `--readonly <name>` in place of `--packet` and runs in the repo, without a worktree. Every spawn needs `--model`, also a respawn: take it from the plan. `--kind codex` starts Codex workers, `--kind omp` starts omp workers and `--kind agy` starts Antigravity CLI workers, not yet run live (see [references/herdr.md](references/herdr.md), "omp workers" and "agy workers"). The orchestrator's host sets the kind: an omp orchestrator starts every worker, reviewer included, with `--kind omp`, because `spawn` defaults to `--kind claude`. Never mix hosts in one run.

Exit 15 means a worker got no prompt: it is at a folder trust dialog or another startup dialog (such as MCP server approval), is blocked or not ready, or exited. Later names were not started. Read the pane and tell the user. After the dialog is answered, run the same `spawn` again: it continues that worker, or restarts one that exited. Drop names that were already prompted.

Exit 16 means the packet's `setup` failed or its port is in use. No worker was started for it, and later names were not started. Read the output, fix the cause, and run the same `spawn` again without the names that were already prompted. A changed `setup` command is a plan change: tell the user.

A notice that says `Closes in <n>s` is waited out. `--accept-trust` is opt-in: `spawn` accepts Claude's folder trust dialog and its add-directory dialog itself. This grants folder trust without a human look, so add it only when the user agreed. Accepting also enables the hooks, permissions and helpers the folder declares. These will apply without asking. No other dialog is ever answered.

A read-only worker can still write: a Claude worker keeps `Write` (for its status file) and the shell, and an omp worker keeps the shell. `spawn` records `HEAD`, the branch and the stash count of the repo in `state.json`. `teardown` of that worker requires the same three values and an empty `git -C <repo> status --porcelain` (status files live outside the repo). Run `teardown --run <run-dir> <name>` as soon as `watch` exits 0, before you merge or commit anything. If it reports `read-only gate failed`, stop and report what changed. Your own commits in the repo while a read-only worker runs also fail its gate, so make them before its spawn or after its teardown.

## 6. Wait

Arm the watcher right after the spawn. Never poll by hand or sleep in a loop in the main session.

Claude Code: use the Monitor tool with `timeout_ms` 1800000. Each output line is one event, and the monitor ends when `watch` exits. Command:

```shell
python3 -u "${CLAUDE_SKILL_DIR}/scripts/herdr_workers.py" watch --run <run-dir> --timeout 1750 --interval 30 <names> 2>&1; echo "watch exit code $?"
```

`-u` is required: without it the output is buffered and no events arrive. A Monitor lives at most 30 minutes, so `--timeout` stays just under it. Arm it again on exit 13 (timeout). Without the Monitor tool, run the same command with Bash `run_in_background`: you get one notification when `watch` exits. Read the exit code from the `watch exit code` line.

Codex: run the same command in a background shell if the host has one, else in the foreground. Tell the user which one you used.

omp: call `bash` with `async: true`, `notify: "."` and `timeout: 3600`, and the same command with `--timeout 3500`. Then end your turn, or call `wait` if you have nothing else to do. Each output line arrives as a notice and the job result starts your next turn. Arm it again on exit 13. If `bash` has no `async` field (`async.enabled` is off), run it in the foreground with `timeout: 3600` and tell the user.

`watch` prints `<name>: done` when a worker finishes, then one summary line when it exits.

| Exit | Meaning | Do |
|---|---|---|
| 0 | all `STATUS: DONE` | collect |
| 10 | a worker wrote `STALLED:` | read its status file, ask the user: stop, retry or reassign |
| 11 | a worker is `blocked` | read its visible screen, ask the user before answering a permission or trust dialog |
| 12 | a worker is gone | respawn it with the same name; the worktree and old report are kept |
| 13 | timeout | check each worker, then watch again |
| 14 | idle without done | nudge once; if it happens again, treat as stalled |
| 1/2 | script error | read stderr |

## 7. Collect and gate

Read each `status/<packet>.md`. Write what you take from it into `findings.md` before you act on it.

A report is a claim. Gate every writer, then run each packet's declared checks yourself:

```shell
python3 "${CLAUDE_SKILL_DIR}/scripts/check_ownership.py" --plan <plan-file> --base <base-commit> --packet <name>=<name> --worktree <name>=<repo>.<name>
```

Repeat `--packet` and `--worktree` for every writer in one call, so overlaps are caught. It fails when a packet wrote outside its files (a rename counts), when two packets touched one file, when a packet has no commits, or when its worktree is dirty.

## 8. Merge

Merge one packet at a time with `git merge --no-ff <packet>`, then re-run the checks before the next one. Do not push.

On a conflict, never take one side across a file. Compare both changes with the contract and tests. If the conflict is large or the packets made incompatible assumptions, run `git merge --abort` and bring the decision to the user.

| Failure | Do |
|---|---|
| Missing context | Fix the brief, then respawn |
| Wrong architecture | Return to the plan, do not patch around it |
| Repeated test failure | Escalate after two retries, with commands and logs |
| Wrote outside ownership | Keep in-scope changes only, tighten the brief |
| Stalled or lost | Respawn from the brief, the old report and the branch |

## 9. Review

After the merges, tear down the finished writers (`teardown --run <run-dir> <names>`) to free their slots. Then run one more worker as reviewer, read-only. Write `briefs/review.md` with the base commit, the plan path and the reviewer section of the brief template, then:

```shell
python3 "${CLAUDE_SKILL_DIR}/scripts/herdr_workers.py" spawn --run <run-dir> --from-pane <pane-id> --plan <plan-file> --readonly review --model <review_model>
```

Watch it the same way. For Claude its tool limits remove `Edit` and `NotebookEdit` only, so `Write` and the shell can both write. For omp they remove `edit`, `ast_edit` and `write`, so the shell can still write. When `watch` exits 0, run `teardown --run <run-dir> review` before any fix or commit. It runs the read-only gate from step 5: if it reports `read-only gate failed`, stop and report. Verify each finding before you fix it.

## 10. Teardown and close

```shell
python3 "${CLAUDE_SKILL_DIR}/scripts/herdr_workers.py" teardown --run <run-dir>
```

It sends `/exit`, confirms Claude's "Background work is running" dialog (option "Exit and stop tasks", only when the screen shows the pointer on it), confirms the agent is gone, and closes only panes this run created. Resolve everything it reports as left over. Then remove merged worktrees with `git worktree remove <repo>.<packet>` and `git branch -d <packet>`. Keep an unmerged one and tell the user.

Record key decisions and failure causes with the `project-log` skill if the user agreed to a journal. Workers never write the journal. Write a session handoff with the `session-handoff` skill, and report what merged, what failed and what is left.

## Resume after a crash or limit

Follow the resume section of [references/herdr.md](references/herdr.md). Never respawn finished work.

## Codex

Keep the gate, plan, approval, ledger, preflight, gate scripts and close. Ask for approval in chat. Inside herdr, Codex can be the orchestrator and start Codex workers with `--kind codex`: see the Codex section of [references/herdr.md](references/herdr.md). Without herdr, use the Codex part of [references/inprocess.md](references/inprocess.md).

## omp

omp can be the orchestrator inside herdr: approval with `ask`, waiting with an async `bash` job, and omp workers started with `--kind omp`, never Claude workers. See the omp orchestrator section of [references/herdr.md](references/herdr.md).
