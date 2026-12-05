---
name: build-fast
description: build-fast ships a working base product against a clock. Defines done as "runs end to end", estimates in agent minutes (not human hours), timeboxes base, iterate and polish phases, and re-plans at checkpoints. Use to build an MVP or a working first version quickly, under a deadline or timebox, or to stop over-engineering and analysis paralysis. Not for throwaway design experiments (use prototype), writing a spec (use spec-interview) or demo polish and pitch (use demo-pitch).
---

# Build fast

Get a base product running end to end, then improve it. This skill owns the phase order and the clock. For how much code to write, follow `ponytail` or `lean-build` if installed.

## 1. Done and non-goals

Spend a few minutes, not more.

- Timebox: if the user gave none, ask how long there is. Use AskUserQuestion (in Codex, ask in chat and wait). Put it in the same question batch as anything unclear about done. If nobody can answer, state an assumed timebox and mark it assumed.
- If a rules file has a `hack-kit deadline:` line, the timebox must end before it. Read the time left (exit 1 means no deadline line, so skip this) with `python3 "${CLAUDE_SKILL_DIR}/../submit-pack/scripts/time_left.py" CLAUDE.md AGENTS.md .claude/rules/hack-kit.md`. `${CLAUDE_SKILL_DIR}` is this skill's folder. In Codex and other hosts, use the folder that holds this SKILL.md instead.
- Done: one sentence that names the one flow that runs end to end, and the command or action that proves it.
- Non-goals: a short list of what will not be built in this timebox.
- If a spec exists under the docs home, take both from it. If the idea is too vague to write the done sentence, use `spec-interview`.

## 2. Estimate in agent minutes

Read [references/estimate.md](references/estimate.md) and follow it. In short:

- Run `date` first and write down the start time.
- Never reason from how long a developer would take. Count tool calls and add the fixed costs (install, build, test, deploy).
- Give a low to high range and plan with the high end. List human time (answers, approvals, review) on its own line.
- Say what will not fit before you start.

Default split of the timebox (a guess, change it if the task calls for it):

| Phase | Share | Ends when |
|---|---|---|
| Base | 45% | the done flow runs end to end |
| Iterate | 20% | the highest value gaps are closed |
| Polish | 10% | the path the user sees is clean |
| Verify and report | 25% | checked from a clean start and reported |

Show the plan once: start time, done, non-goals, steps with ranges, phase end times as clock times, and what gets cut first. Then build, unless the user or the project rules require approval of the plan.

## 3. Base: walking skeleton first

- First build the thinnest path through every layer the done flow touches, with stubs and hard-coded data where needed.
- Do the unknown parts early: setup, external APIs, deploy.
- Run the flow after each step. Commit each working step with explicit files, unless the user or the project says not to commit. Never push unasked.
- List every stub and fake as you add it. The final report names the ones that remain.

## 4. Checkpoints

At the end of each step and each phase:

1. Run `date`. Never state elapsed time from memory.
2. Print one line: elapsed / timebox, planned / actual for the step, what is next.
3. After the first step, apply the actual to planned ratio to the remaining estimates.
4. Re-plan when a step passes 2 times its estimate, the same failure appears 3 times, or half the timebox is gone with less than half the steps done.

Re-planning means cutting scope, faking a part or taking a simpler route. Never extend the timebox silently. If the done flow itself cannot fit, say so and ask.

## 5. No analysis paralysis

- Stack: use what the repo, spec or rules file already uses. Otherwise take the most familiar, boring option with the least setup.
- A reversible choice gets at most 5 minutes. Note it in one line, move on.
- No option surveys, rewrites or tool swaps in the middle of a build.
- For how little code to write, follow `ponytail` or `lean-build` when installed.
- A part that resists past its cap gets stubbed or cut, not researched further.
- The cap never applies to anything hard to undo: deleting data, spending money, publishing, deploying to shared systems, security choices. Ask for those.

## 6. Iterate

Only after the base runs. Rank the gaps by value to the done flow. Take one at a time, keep the flow running, commit each. Errors that lose data or expose it are not polish: fix them in the base.

## 7. Polish and stop

- Polish last, and only the path the user will see. If a demo or pitch is coming, hand over to `demo-pitch`.
- When the verify share begins, stop adding features. Run the done flow from a clean start.
- Stop when the timebox ends, or earlier when done. Do not pad.
- Report: the done flow and how to run it, planned and actual minutes, what was cut, stubs left, what was not verified. More work needs a new timebox from the user.

## Codex

The same phases apply. Ask in chat instead of AskUserQuestion, read the clock with `date`, and keep separate timings for Codex: its speed per step differs.
