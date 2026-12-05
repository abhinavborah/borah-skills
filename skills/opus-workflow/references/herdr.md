# Herdr mechanics

Facts about the installed herdr come from `herdr agent` and `herdr pane` (running a group prints its help). Never run bare `herdr`: it opens the terminal UI.

## What `spawn` does

1. Checks every name and brief before it touches anything. Names are `[a-z][a-z0-9_-]`, at most 32, unique among live agents. `docs` and `swarm` are refused, since `<repo>.docs` and `<repo>.swarm` already mean something else.
2. Makes `<main repo>.<packet>` on branch `<packet>` from `--base`. From a linked worktree the path still uses the main repository's name.
3. Splits a pane: your pane once to the right, then the first worker to the right (two columns), then downward. Splits run one at a time, because concurrent splits race.
4. Records the pane in `state.json`.
5. Waits 3 s, then starts the agent, retrying up to 20 times on `agent_pane_busy`.
6. Checks readiness before any prompt: polls `herdr agent get <name>` every 1 s, at most 30 times, until `idle`, `done` or `blocked`, then reads the visible screen. herdr can report the folder trust dialog as `idle`, so the screen is read in every case. A trust dialog (without `--accept-trust`) or a `blocked` worker stops `spawn` with exit 15 and no prompt.
7. Sends the first prompt: the swarm teammate sentence, the leaf rule, "the plan is approved", the pre-approved write paths, and the brief path. The brief itself is never pasted into the prompt.

Claude workers run with the chosen model, permission mode `auto`, the run dir added as a writable directory, and these tools denied: `Agent`, `Workflow`, `herdr` commands, `git push`. Read-only workers also lose `Edit` and `NotebookEdit`. They are not read-only: `Write` (needed for the status file) and the shell can both write. After one finishes, `git -C <repo> status --porcelain` must be empty (status files live outside the repo). If it is not, stop and report the changed paths.

## Talking to a worker

- Status files are the report channel. `SendMessage` does not reach herdr panes.
- Correct a worker by editing its brief, then `herdr agent prompt <name> "Brief updated, re-read it."`. A brief edit does not widen ownership unless the plan ledger changed too.
- Read a busy worker with `herdr agent read <name> --source visible`. A `--lines` read fails while the agent works.
- Text in a worker's input box can be an autosuggestion. It is not a user prompt and nobody typed it.
- `PROMPT UNCONFIRMED` from `spawn`: read the pane first. Resend only if the prompt is not there, or the worker runs it twice.
- A new worktree can raise a folder trust dialog. By default `spawn` stops: ask the user to answer it in the pane, then run the same `spawn` again, which continues that worker. With `--accept-trust` (opt-in, only when the user agreed) `spawn` selects "Yes, I trust this folder", checks the pointer is on it, and presses Enter. This grants folder trust without a human look. The dialog starts on "No, exit", so never send a bare Enter by hand either. The text match is for Claude Code, not Codex.
- After a worker is unblocked, its `STALLED:` line must be removed from the status file, or `watch` reports it again.

## Teardown rules

`teardown` closes a pane only when `state.json` says this run created it, no other agent occupies it, and its directory still matches. It never closes your pane. A pane left by a respawn or a failed start is reported, and you close it by hand. Tear down finished workers before the next wave. A worker that is still working or blocked is kept unless you pass `--force`, and `--force` needs the user's yes.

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
