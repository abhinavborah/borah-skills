# Herdr mechanics

Facts about the installed herdr come from `herdr agent` and `herdr pane` (running a group prints its help). Never run bare `herdr`: it opens the terminal UI.

## What `spawn` does

1. Checks every name and brief before it touches anything, and that each packet is in the ledger of `--plan` (required with `--packet`). Names are `[a-z][a-z0-9_-]`, at most 32, unique among live agents. `docs` and `swarm` are refused, since `<repo>.docs` and `<repo>.swarm` already mean something else.
2. Works out the worker's port from the ledger. If something listens on it, `spawn` stops with exit 16. After a respawn that is often a server the lost worker left running.
3. Makes `<main repo>.<packet>` on branch `<packet>` from `--base`. From a linked worktree the path still uses the main repository's name.
4. Runs the packet's `setup` command in the new worktree with `PORT` set and no input. If it fails, `spawn` prints the last 20 lines and stops with exit 16: the worktree stays, no pane opens and later names are not started. The same `spawn` runs setup again. A respawn in the same run skips a setup that passed, unless the command changed or the worktree is new. Setups run one after another, and `spawn` sets no time limit, so give the shell call enough time.
5. Splits a pane with `PORT` set: your pane once to the right, then the first worker to the right (two columns), then downward. Splits run one at a time, because concurrent splits race.
6. Records the pane and the port in `state.json`.
7. Waits 3 s, then starts the agent, retrying up to 20 times on `agent_pane_busy`.
8. Checks readiness before any prompt: polls `herdr agent get <name>` every 1 s, at most 30 times, and reads the visible screen on every poll, whatever the status, because herdr can misread a dialog. The worker is ready when the status is `idle` or `done` and the screen shows no dialog. For Claude, a screen is a dialog when it has a choice pointer, a dialog footer or an approval question, and no input prompt box (a `❯` line between the last two horizontal rules). Codex screens get only the trust text and status checks. A screen with `Closes in <n>s` (also when wrapped in a narrow pane) is a notice that closes by itself: `spawn` waits up to 60 extra polls and answers nothing. If `herdr agent start` fails with `agent_not_ready` or `blocked during startup`, `spawn` treats the worker as at a startup dialog and runs the same screen checks. A trust dialog (without `--accept-trust`), any other dialog, a `blocked` worker or an exited agent stops `spawn` with exit 15 and no prompt.
9. Sends the first prompt: the swarm teammate sentence, the leaf rule, "the plan is approved", the pre-approved write paths, the brief path and the port. The brief itself is never pasted into the prompt.

`spawn` requires `--model` (from the plan: `worker_model` or `review_model`) for every kind. Claude workers run with that model, permission mode `auto`, the run dir added as a writable directory, and these tools denied: `Agent`, `Workflow`, `herdr` commands, `git push`. Read-only workers also lose `Edit` and `NotebookEdit`. They are not read-only: `Write` (needed for the status file) and the shell can both write. `spawn` records `HEAD`, the branch and the stash count of the repo in `state.json`. `teardown` of that worker requires the same three values and an empty `git -C <repo> status --porcelain` (status files live outside the repo). Run `teardown --run <run-dir> <name>` as soon as `watch` exits 0, before you merge or commit anything. If it reports `read-only gate failed`, stop and report what changed. Your own commits in the repo while a read-only worker runs also fail its gate, so make them before its spawn or after its teardown.

## Arming the watcher

Arm the watcher right after the spawn. Never poll by hand or sleep in a loop in the main session.

Claude Code: use the Monitor tool with `timeout_ms` 1800000. Each output line is one event, and the monitor ends when `watch` exits. Command:

```shell
python3 -u "${CLAUDE_SKILL_DIR}/scripts/herdr_workers.py" watch --run <run-dir> --timeout 1750 --interval 30 <names> 2>&1; echo "watch exit code $?"
```

`-u` is required: without it the output is buffered and no events arrive. A Monitor lives at most 30 minutes, so `--timeout` stays just under it. Arm it again on exit 13 (timeout). Without the Monitor tool, run the same command with Bash `run_in_background`: you get one notification when `watch` exits. Read the exit code from the `watch exit code` line.

Codex: run the same command in a background shell if the host has one, else in the foreground. Tell the user which one you used.

omp: see the omp orchestrator section below.

`watch` prints `<name>: done` when a worker finishes, then one summary line when it exits.

## Talking to a worker

- Status files are the report channel. `SendMessage` does not reach herdr panes.
- Correct a worker by editing its brief, then `herdr agent prompt <name> "Brief updated, re-read it."`. A brief edit does not widen ownership unless the plan ledger changed too.
- Read a busy worker with `herdr agent read <name> --source visible`. A `--lines` read fails while the agent works.
- Text in a worker's input box can be an autosuggestion. It is not a user prompt and nobody typed it.
- `PROMPT UNCONFIRMED` from `spawn`: read the pane first. Resend only if the prompt is not there, or the worker runs it twice.
- A new worktree can raise a folder trust dialog. By default `spawn` stops: ask the user to answer it in the pane, then run the same `spawn` again, which continues that worker. With `--accept-trust` (opt-in, only when the user agreed) `spawn` selects "Yes, I trust this folder", checks the pointer is on it, and presses Enter. This grants folder trust without a human look. Accepting also enables the hooks, permissions and helpers the folder declares. These will apply without asking. The dialog starts on "No, exit", so never send a bare Enter by hand either. Claude can then ask a second question for `--add-dir` ("No, start without it" or "Yes, add it"). `--accept-trust` covers it with the same pointer check. The text matches are for Claude Code, not Codex or omp. For agy, `spawn` never answers a trust dialog.
- After a worker is unblocked, its `STALLED:` line must be removed from the status file, or `watch` reports it again.

## Teardown rules

After `/exit`, Claude can show "Background work is running". `teardown` presses Enter only when a fresh screen read shows the pointer on "1. Exit and stop tasks". This stops the worker's background tasks. It never moves the pointer. "worktree left" lines cover only the workers named in the call, or all workers when none is named.

A pane that is gone from this workspace is reported as left over (`maybe moved: <old id>`) and is not marked closed: look for it in other workspaces. `teardown` closes a pane only when `state.json` says this run created it, no other agent occupies it, and its directory still matches. It never closes your pane. A pane left by a respawn or a failed start is reported, and you close it by hand. Tear down finished workers before the next wave. A worker that is still working or blocked is kept unless you pass `--force`, and `--force` needs the user's yes.

## Resume

1. Re-read the run dir: `findings.md`, `state.json`, every status file. Re-read the plan.
2. `herdr pane list --workspace "$HERDR_WORKSPACE_ID"` and `herdr agent list`. Find your own pane again by title and status; the old id may be wrong.
3. Live and idle workers: nudge with `herdr agent prompt <name> "Write your report to your status file."`. Their context is intact.
4. Dead workers without `STATUS: DONE`: add to the brief that a partial report is at `status/<name>.prev.md` and work is on the branch, then spawn the same name again. The script reuses the worktree.
5. Compare the ledger with what is on disk (`git log`, `git worktree list`) and mark each packet recovered or lost.
6. After shutdown, confirm no leftover panes or agents with both list commands.

## Codex

- `--kind codex` runs the `codex` executable, so it must be on PATH. A wrapper with another name needs a `codex` shim.
- Codex workers start with the `workspace-write` sandbox and the run dir writable. Commits in a worktree write into the protected `.git` and ask for approval, so expect `blocked` and bring it to the user.
- Codex has no tool deny list. The leaf and no-push rules hold only through the brief, so check the branch and remote after the run.
- A herdr Codex session loads `AGENTS.md`, plugins and custom agents like any Codex session.

## omp workers

`--kind omp` runs the `omp` executable, so it must be on PATH. Flags were read from omp 19.4.4 help, docs and binary strings. Verified 2026-12-05: one live read-only omp worker ran through spawn, watch and teardown with exit 0 and a clean teardown.

An omp-orchestrated run passes `--kind omp` on every spawn, reviewer included: `spawn` defaults to `--kind claude`, so an omitted flag silently starts Claude workers, which is a dispatch bug, not a valid variant.

- Start: `--model` (required; a model id such as `anthropic/<id>`, or a role such as `@smol`; a bare name is a fuzzy match), `--approval-mode yolo`, `--config <run-dir>/omp-worker.yml` (or `omp-readonly.yml`), `--add-dir <run-dir>`. The first prompt is the same as for Claude.
- Enforced by the overlay: `tools.approval` denies `task` and `eval` (`eval` can reach a shell around the command rules). Read-only workers also lose `edit`, `ast_edit` and `write`, and their first prompt tells them to write the status file with the shell. omp 19.4.4 has no notebook tool. `bash.patterns` denies `herdr` and `git push`.
- Enforced only by the brief: the write paths, and no push or herdr through another form (a script, `sh -c`, a full path to the binary). MCP tools are not restricted. `bash` can still write in a read-only worker, so the `teardown` gate is the check. Check the branch and remote after the run.
- yolo has no classifier: every call that is not denied runs without a prompt.
- State: run `herdr integration install omp` once, then make sure omp loads the file, by adding `~/.omp/agent/extensions/herdr-omp-agent-state.ts` to `extensions:` in `~/.omp/agent/config.yml`. omp 19.4.4 does not discover that folder by itself. Verified 2026-12-05: with the file present and current but absent from the config, the pane stays `idle` and has no `agent_session`; with the entry, state and session arrive without any `-e` flag.
- Readiness: `idle` or `done` and no approval prompt or dialog footer on screen. omp has no known folder trust dialog, and `--accept-trust` answers nothing for it. Finish a first-run setup wizard by hand before spawning.
- `teardown` sends `/exit`. In omp 19.4.4 `/exit` shuts down without a prompt (read from the binary; `input.confirmExit` covers Ctrl+D only), so nothing is confirmed. If omp does not exit, the pane is kept and reported.

## agy workers

`--kind agy` runs the Antigravity CLI (`agy`), so it must be on PATH. Flags were read from agy 1.5.28 help, changelog and binary strings. Live probe 2026-12-10, with the earlier prompting flags: the trust dialog was detected (exit 15), then a plan mode worker stopped at a file permission prompt that herdr reported as `idle`. The current flags are not yet run live: only the self-test, which uses a fake herdr, has passed.

- Start, writer and read-only alike: `--model` (required; an id from `agy models`, such as `gemini-4-hydrogen-low`), `--mode accept-edits`, `--dangerously-skip-permissions`, `--sandbox`, `--settings <JSON>`, `--add-dir <run-dir>`. The first prompt is the same as for Claude.
- Trade-off (user decision 2026-12-10, like omp yolo): there are no permission prompts. The only limits are the sandbox, the deny rules for `herdr` and `git push` (if agy honors them), the brief, and the gates. Not verified: how much `--sandbox` still holds under `--dangerously-skip-permissions`.
- Read-only workers get no `--mode plan`, which asked before writing the status file. They can write to the repo; the `teardown` gate is the check.
- Subagents, the write paths and other forms of the denied commands are held only by the brief. Check the branch and remote after the run.
- `watch` reads the screen of an `idle` agy worker and exits 11 (`BLOCKED`) if it shows a "Yes, allow ... / No, deny ..." prompt. Nothing answers it.
- Readiness: `idle` or `done` and no trust question, approval choice or dialog footer on screen. A new worktree can raise "Do you trust the contents of this project?": `spawn` exits 15, also with `--accept-trust`. The user answers in the pane, then run the same `spawn` again.
- State: herdr's `antigravity-cli` integration must be installed (`herdr integration status`).
- `teardown` sends `/exit` and answers nothing. If agy does not exit, the pane is kept and reported.

## omp orchestrator

Facts checked against omp 19.4.4 source and docs and herdr 0.9.5 on 2026-12-05. Not yet run live. Updated 2026-12-05: one live read-only spawn ran under this orchestrator.

- Workers are omp: pass `--kind omp` on every `spawn`, reviewer included. `spawn` defaults to `--kind claude`, so an omitted flag starts Claude workers under an omp orchestrator. That is a dispatch bug: the orchestrator's host and every worker share one agent kind.
- Waiting: `bash` takes `async: true` (returns a job id at once) and `notify: "<regex>"`. Each matching output line reaches the session as a notice while the command runs, and the job result arrives when it ends. Both need `async.enabled`. Run `watch` with `async: true`, `notify: "."`, `timeout: 3600` (the cap) and `--timeout 3500`, then end your turn or call `wait`. Arm it again on exit 13. Notices are batched (200 ms, at most 50 lines, 400 characters per line, then rate limited), which is enough for `watch` output.
- Approval: `ask` takes one argument, `html`, with one `<form>`. Radio and checkbox groups get an "Other" answer automatically, and `required` is enforced. Example:

```html
<form><p>Plan: 3 packets, herdr path, review_model X.</p><fieldset><legend>Approve?</legend><label><input type="radio" name="approve" value="yes" required> Approve</label><label><input type="radio" name="approve" value="no"> Do not approve</label></fieldset><label>parallel workers <input type="number" name="workers" value="3" min="1" max="5"> recommended 3: every packet can start now</label><label>worker_model <input type="text" name="worker_model" required></label></form>
```

- Never preselect the approval. Only a `User answers:` result with `approve: yes` counts. A timeout (when the user set `ask.timeout`, it submits the preselected values), a cancel or an interrupt is not approval. Without an interactive UI, stop and ask in your final answer. Do not use `/plan` mode for this gate.
- `ask` is a discoverable tool, so it may not be in the first tool list. Load it if it is missing.
- Worker environment: new panes do not inherit the orchestrator's `OMPCODE` or `CLAUDECODE`. herdr removes them from every new pane and sets the pane's own `HERDR_*` values, so the omp integration in workers stays on once it is registered in `config.yml` (see omp workers). Never start a worker as a child of your own `bash` (running `omp` directly): it inherits `OMPCODE=1` and reports no state.
