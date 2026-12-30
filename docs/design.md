# Skill system design

How the skills in this plugin are structured, and the evidence behind each rule. Research dated 2026-10-24.

## Loading model

Three tiers, each with a cost ([Anthropic engineering post](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), 2025-10-16):

| Tier | Content | Loaded | Limit |
|---|---|---|---|
| 1 | `name` + `description` (+ `when_to_use`) | always, for every installed skill | 1,536 characters combined ([skills docs](https://code.claude.com/docs/en/skills.md)) |
| 2 | `SKILL.md` body | when the skill triggers | under 500 lines ([authoring guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)) |
| 3 | `references/`, `scripts/`, `templates/` | on demand | none |

Rules that follow:

- The body is an index. Depth goes in `references/`, linked straight from `SKILL.md`, never from another reference.
- Deterministic work is a script, run and not read. Output costs tokens, source does not.
- Match freedom to fragility: prose for judgment calls, parameterized scripts for preferred patterns, exact commands for fragile steps.

## Selection

Selection reads only tier 1, and it degrades as the library grows. With 1,000 irrelevant skills installed, loaded-skill recall fell from 73.6% to 27.4%, while explicit selection from the same library held at 73.9% ([Lost in Implicit Routing, 2026-10](https://www.alphaxiv.org/abs/2610.18522)). Similar skills installed together also displace each other, and install location decides the winner ([One Skill Too Many, 2026-10](https://www.alphaxiv.org/abs/2610.11647)).

Rules that follow:

- Descriptions name concrete triggers and a boundary ("not for X, use Y"). Overlapping pairs get distinct verbs.
- Selection is made explicit in the project: a routing table in the project rules file, or in `.claude/rules/hack-kit.md` when the user declines `CLAUDE.md` and `AGENTS.md`. Rules files without path scopes load at the start of every session, and `.claude/` stays untracked. The table points at skills by name.
- The skill listing always keeps every name but drops descriptions when it exceeds its budget (1% of the context window by default), least-used skills first ([skills docs](https://code.claude.com/docs/en/skills.md), troubleshooting). In a test session with many skills installed, only one hack-kit description survived and the rest were matched by name. So names must say what the skill does, and the key use case goes first in every description. Users with large libraries can raise `skillListingBudgetFraction`.
- Only `scaffold` sets `disable-model-invocation: true`. That flag also blocks preloading into subagents, and a router table cannot call a skill the model may not load. Every other skill stays loadable.

## Composition

- One skill owns each contract. `okf-docs` owns the docs format and its validator. `scaffold` calls the validator through `${CLAUDE_SKILL_DIR}/../okf-docs/scripts/`. The other skills tell the agent to follow `okf-docs`, and do not restate the rules.
- Skills compose by instruction ("run the `okf-docs` skill"), not by copied text. Duplicated rules drift.
- Merge two skills when they share a core loop and produce the same kind of artifact. Split them when the procedure differs, even if the triggers sound alike. `spec-interview` covers drafting and stress-testing, and `demo-pitch` carries the UI polish pass and its motion notes as reference files.
- A skill whose job duplicates a skill the user may already have installed gets a distinct name, because the model chooses between similar skills by name and description alone.
- `orchestrate` plans and asks before it spawns. Subagents are leaves: they never spawn. Concurrent subagents are capped at 5.

## Quality gates

- Skills are written against failures, not imagined needs: observe the gap, write the minimum, test on a fresh session ([authoring guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Authoring Agent Skills, 2026-07](https://arxiv.org/html/2607.25032v1)).
- Over 99% of surveyed `SKILL.md` files carry at least one authoring smell ([From Anatomy to Smells, 2026-07](https://www.alphaxiv.org/abs/2607.01456)), so `scripts/lint.py` runs in CI on every push, next to every script's `--self-test`.
- Each skill ships `evals/evals.json` with two prompts that should trigger it and two near misses that should not. These files document intended triggers. They are not yet runnable: the native runner (`claude plugin eval`) expects `case.yaml` or `prompt.md` plus `graders/`, so converting them is future work.

## Ghost mode

Ghost mode removes agent traces from a project. It is a set of independent levels, chosen by the user at scaffold time, either all or a selected few:

| Level | Effect |
|---|---|
| `attribution` | blank commit and pull request attribution in project settings |
| `untracked` | agent folders and rule files excluded through `.git/info/exclude`, never `.gitignore` |
| `neutral-code` | README, source, comments, commit messages and PR text carry no agent wording |
| `neutral-docs` | docs prose carries none either; trust fields such as `generated` are omitted |
| `checker` | a commit-msg hook blocks agent trailers (bot co-author lines, "generated with" lines). With `neutral-code` it also blocks wording |

The script and the chosen levels live in the git common directory, so linked worktrees used by subagents share them and nothing new is tracked. Ghost mode applies per clone. Project settings such as `attribution` do not reach a worktree: in a test on 2026-10-24 a commit from a linked worktree still carried a co-author trailer although the main checkout's project settings blanked it, while a commit from the main checkout did not. The `checker` hook, whose script lives in the common dir, is therefore the real backstop in worktrees, and subagent briefs tell the agent to leave such lines out.

Addendum 2026-10-24: a rerun narrows that claim. With the user-level `attribution` already blank and a custom trailer set in project settings, 3 of 3 subagent commits carried the project trailer, including one made in a worktrunk worktree that had no `.claude/` folder. Subagents appear to inherit the parent session's settings. A session started inside a worktree (`claude -w`) lost the project settings in 1 of 1 run without a `.worktreeinclude` file, and received them in 1 of 1 run with one that lists `.claude/settings.json`. A subagent worktree also received the file when the include file was present. The earlier trailer may have come from the model and not from a missing setting, because a setting does not stop a trailer the model writes itself. The `checker` recommendation stands. `.worktreeinclude` is a manual option for `claude -w` users and is not written by ghost mode.

## Journal

`docs/journal/` records why things happened: decisions, findings, changes, rejected approaches and open questions, one file per entry. Git keeps what changed. Research dated 2026-10-24.

Model, from decision-record practice ([Fowler, 2026-03](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html), [Azure Well-Architected, 2026-04](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record), [AWS guidance](https://docs.aws.amazon.com/pdfs/prescriptive-guidance/latest/architectural-decision-records/architectural-decision-records.pdf), [MADR](https://adr.github.io/madr/)) and the progress-journal pattern ([Hexlet](https://mokevnin.github.io/agentic-coding-design-patterns/en/progress-file.html)):

- One decision per entry, with context, the reason, alternatives and consequences.
- Accepted entries are never edited. A new entry supersedes the old one, and both link to each other. In OKF terms, `draft` is proposed, `stable` is accepted and `deprecated` is superseded.
- Entries are named by timestamp, not by sequence number, so writers on different branches or machines cannot collide on the next number. Names use UTC, so they sort the same everywhere.
- Findings carry an evidence strength and a scope, because agents can carry forward a conclusion that its evidence does not support ([From Experiments to Decisions, 2026-09](https://www.alphaxiv.org/abs/2609.13299)).
- Reading goes through a digest of active decisions, so superseded entries and old noise do not bloat context.

Trigger, from Anthropic's guidance ([memory docs](https://code.claude.com/docs/en/memory.md), [steering article, 2026-06](https://claude.com/resources/articles/steering-claude-code-skills-hooks-rules-subagents-and-more)): instructions and skills are context, and a model can skip them in a long session or under pressure. Anything that must happen at a fixed point belongs in a hook. But a hook cannot write the reason, which needs judgment. So the design layers two parts:

1. The `project-log` skill and a line in the project rules file make the model write entries when a decision, finding or rejection happens.
2. (Removed on 2026-10-25, see the addendum.) A plugin `PostToolUse` hook on `git commit` was the backstop. It adds a one-line reminder when a commit carries no entry and none was written in the last 20 minutes. It is silent in projects without `docs/journal/`, adds nothing to the repository, and stays silent for subagent events (plugin hooks do run inside subagents, but subagents never write the journal, so the orchestrator reads their Reports and journals for them).

The hook only nudges. It never writes content itself, because an auto-written reason would be unsourced text stored as memory. A field report on file-based agent memory ([claude-code#68546](https://github.com/anthropics/claude-code/issues/68546)) found the same failure.

Observed on 2026-10-24 in headless sessions with the plugin loaded (five runs, so a signal and not a measurement). The prompt asked the model to record a decision:

| Setup | Result |
|---|---|
| No rules file, first description | Saved to the model's private memory. The journal was not touched. |
| Rules file with a journal line | Wrote a valid journal entry and stated that the claim had no evidence beyond the user's word. |
| No rules file, reworded description, "Record this." | Wrote a journal entry. |
| No rules file, reworded description, "make sure we remember why" | Saved to private memory again. |
| Rules in `.claude/rules/hack-kit.md` only, same "remember why" wording | Wrote a valid journal entry. |

The model's own memory feature competes with the skill for any request phrased as "remember". The rules file line is therefore required for dependable logging, and it names that phrasing directly. The commit hook stays as a second layer.

## Parallel work

Findings from an adversarial review on 2026-10-24, checked against the Claude Code docs:

- A subagent worktree branches from the default branch on the remote, not from local commits, unless `worktree.baseRef` is `"head"` ([worktrees docs](https://code.claude.com/docs/en/worktrees.md)). Once a project has a remote, subagents would miss the committed plan, their briefs and all unpushed work. `orchestrate` runs `preflight.py`, which checks this and a clean tree, and can set `baseRef` after the user agrees.
- A subagent can spawn subagents of its own by default, up to three layers deep ([subagents docs](https://code.claude.com/docs/en/sub-agents.md)). A prompt rule is not a limit, so writing packets use the shipped `packet-worker` agent, which sets `disallowedTools: Agent` and `isolation: worktree`.
- The merge gate diffs commits. It therefore fails a packet with no commits, fails a dirty worktree, and treats a rename as a delete plus an add, so moving a file out of another packet's area is caught.
- Ghost mode keeps a history baseline. Commits made before it was applied are not held against the project.

## Versioning

`plugin.json` carries no `version`. When a manifest pins one, users stay on the cached copy until the string changes ([plugin loading docs](https://code.claude.com/docs/en/plugins/loading.md)). Without it, every commit is a new version for installers. The cost is that `claude plugin validate --strict` warns about the missing field, so strict validation is not used on the manifest.

## Addendum 2026-10-25: changes from the Orchestrate hackathon review

An independent review of the HackerRank Orchestrate October 2026 project (51 commits, 39 transcripts, about $98 of lead-context spend) found these failures. Each change below maps to one.

- Docs home. `okf-docs` now defines a docs home that defaults to `../<repo>.docs/`, outside git. Skills ask before the first write into a tracked tree. Cause: handoffs and journal files were committed to the repo and later removed at the user's request.
- `orchestrate` rebuilt. Adds a shared-tree mode (`packet-worker-shared`, `check_ownership.py --shared`), a rule to commit the skeleton before dispatch, one on-disk ownership ledger with no scope changes by message, reports written to files with a 5 line final message, notification-based waits, dispatch only in a turn after approval, a read of `~/.claude/swarm.md`, and worktree cleanup. Cause: the skill was proposed and dropped, and 39 agents were briefed by hand.
- `reviewer` agent. Read-only, adversarial, writes findings to a file. Cause: the most valuable agent in the project was a hand-briefed reviewer.
- New skills: `contract-check` (organizer rules, found late by hand), `eval-harness` (a 100 percent claim was overturned for lack of a holdout), `submit-pack` (archive rebuilt three times, traces split across folders, deadline never shown).
- Removed: `ste`, `test-first`, `spike` (never triggered, overlap skills the user already has), `better-ui` (merged into `demo-pitch`), and the journal nudge hook (it reported on HEAD, not on what the command did).
- Not done: merging `okf-docs` with the user's own `okf` skill, which lives outside this repo, and shrinking `scaffold` to its ghost mode core.

## Addendum 2026-12-04: orchestrate is now opus-workflow

- `orchestrate` is renamed to `opus-workflow`. Earlier text that names `orchestrate` refers to this skill.
- Primary dispatch is herdr: the main session (Opus) orchestrates `claude` workers on Sonnet in split panes. Without herdr, or with teams off, it says so and uses the in-process path with the `packet-worker` agents.
- Code writers get a plain `git worktree` each (`<repo>.<packet>`), merged one at a time. Not worktrunk.
- Herdr workers report through status files. `SendMessage` does not reach herdr panes.
- Herdr workers have no agent definition, so the leaf rule is enforced with `--disallowedTools` on Claude workers. Codex workers have only the brief. The agent-definition rule under "Parallel work" applies to the fallback.
- The reviewer is one more herdr worker, read-only, on Opus.
- `herdr_workers.py` encodes failures seen in a real run: the inherited pane id can be stale, so pane ids are always explicit; a fresh pane can answer `agent_pane_busy`, so the start is retried; a busy agent cannot be read by line count, so progress comes from status files.

## Addendum 2026-12-05: build-fast

`build-fast` owns the phase order (base, iterate, polish, verify) and the clock for a timeboxed build. It does not own code size (`ponytail` or `lean-build`, if installed), throwaway design experiments (`prototype`), scope interviews (`spec-interview`) or demo polish (`demo-pitch`). Estimates are in agent minutes, counted by steps and checked against `date`, because model forecasts of run time are poor ([AgentTime](https://arxiv.org/html/2610.09944v1), 2026-10). The per-call time, per-step ranges, 2x re-plan trigger, 25% verify reserve and phase split are unmeasured guesses. A checkpoint script was not added: reading the clock is enough.

## Addendum 2026-12-05: opus-workflow review fixes

`spawn` checks that a worker is ready before the first prompt. It stops with exit 15 at a folder trust dialog or a blocked worker. `--accept-trust` (opt-in) accepts Claude's trust dialog without a human look. Read-only workers can still write (the `Write` tool and the shell), so the orchestrator requires an empty `git status --porcelain` after them. The gate does not see commits a read-only worker made.

## Addendum 2026-12-05: opus-workflow second review round

`spawn` reads the screen on every poll, whatever the status, and stops with exit 15 at a folder trust dialog, any other startup dialog (for example MCP server approval), a blocked worker or an agent that exited. Only Claude's trust dialog may be accepted, and only with `--accept-trust`, which also enables hooks and permissions the folder declares. For read-only workers `spawn` records HEAD, branch and stash count, and `teardown` requires them unchanged plus an empty `git status --porcelain`. The orchestrator arms `watch` with the Monitor tool (`python3 -u`, timeout just under the 30 minute Monitor limit, re-arm on exit 13) or a background shell, never by hand polling.

## Addendum 2026-12-05: opus-workflow omp workers and startup dialogs

- `herdr_workers.py spawn --kind omp` starts omp workers. In place of `--disallowedTools` they get a `--config` overlay written to the run dir: `tools.approval` denies `task` and `eval` (plus `edit` and `ast_edit` when read-only), and `bash.patterns` denies `herdr` and `git push`. Codex workers still have only the brief. No live omp worker has run yet.
- `--accept-trust` also covers Claude's add-directory dialog, with the same pointer check.
- A startup notice that says `Closes in <n>s` is waited out and never answered.
- `herdr agent start` failing with `agent_not_ready` is handled as a worker at a startup dialog.

## Addendum 2026-12-05: opus-workflow is renamed team-workflow

opus-workflow is renamed team-workflow. Older addenda keep the old name.

- Model tiers are host-agnostic. The orchestrator is the main session, on the strongest reasoning model the host has. `worker_model` (cost-effective) is chosen by the user at plan approval and `review_model` defaults to the orchestrator's tier. Both are written in the plan.
- `spawn` requires `--model` for every kind and has no default. It is a flag only, not copied into `state.json`: the plan stays the single source, so the two cannot drift.
- Read-only omp workers also lose `write`; they write their status file with the shell.
- `teardown` confirms Claude's "Background work is running" dialog only when the pointer is on "Exit and stop tasks". omp's `/exit` has no prompt.
- `teardown` lists "worktree left" only for the workers it was asked about.
- The startup notice wait tolerates wrapped text and lasts up to 60 polls.

## Addendum 2026-12-05: omp as team-workflow orchestrator

omp can orchestrate inside herdr. It waits with an async `bash` job (`async: true`, `notify`) in place of Claude's Monitor, asks for approval with its `ask` tool (an HTML form, never preselected), and needs no environment fix for workers, because herdr 0.9.5 removes `OMPCODE` and `CLAUDECODE` from new panes. Checked against omp 19.4.4 source and docs and herdr's `pane.rs`; not yet run live. No script change.

## Addendum 2026-12-11: plain-writing and draft-pr

- `plain-writing` replaces `ste`, which was removed on 2026-10-25 because it never triggered. Two changes address that. Its description names the words users say ("simple technical English", "sounds like AI"), and `draft-pr` calls it by name. In a test session with the `humanizer` plugin installed, the prompt "humanize it" chose `humanizer` (1 of 1 run), so the description does not claim that word. With "rewrite it in simple technical english" on a two-line README, no skill loaded (1 of 1 run). Treat automatic selection as unreliable: call it from another skill, from the routing table, or as `/hack-kit:plain-writing`. It joins the sentence rules of `ste` with a short list of AI tells. It does not claim ASD-STE100 compliance.
- `check_text.py` finds patterns a regex can find. Word lists go stale with each model release, so only dashes and private data are errors. The phrase list is a set of warnings, and its precision is unmeasured.
- `draft-pr` covers proof, text and the approval gate. It does not own commit rules or test gates. A project skill with that job wins.
- The rules in `draft-pr` come from one real contribution to an open source app on 2026-12-11. There, the draft showed test output from an older commit, a command differed from the one that ran, the steps to reproduce had not been run as written, two screenshots showed private details, and `origin` was the upstream repo.

## Addendum 2026-12-30: research checks each claim against its source

- `research` ranked how strong a source is, but never checked that the source says what the claim says. An audit of the citations in `cropsgg/skills` at `cb40db1` found that 104 of 239 claim rows hold as written, 62 are overstated and 21 are unsupported. The new section 5 has three checks and one verdict per claim.
- Its five "do not fail a claim by mistake" rules are the mistakes that our own first-pass checkers made. A second pass changed 21 of the 151 verdicts it re-checked.
- `lint.py` cannot judge a claim. It now checks the shape of each `evals/evals.json`, because nothing runs those cases yet and a broken file would go unnoticed.

## Addendum 2026-12-30: team-workflow sets up each worktree

- A plain `git worktree` has no dependencies and no build output. In one real worktree, `node_modules` was missing and the app build needed a link made by hand. The ledger now takes an optional `setup` command per packet, and `spawn` runs it before the worker starts. Exit 16 means that setup failed or the port is in use.
- Each worker has its own `PORT`. The steps are 10 apart, because some dev servers move to the next free port and would land on a neighbor's. The port comes from the packet's place in the ledger, so the brief can state it before `spawn` runs.
- `spawn --packet` now requires `--plan`. An optional flag would let a run skip setup without a word.
- `.env` and other secrets files are not copied without the user's yes, which the plan records. This is a written rule. No script enforces it.
- The in-process path never calls `spawn`, so there the brief carries the setup, port and secrets rules.
- Checked live on 2026-12-30 with herdr 0.9.5: a pane split with `--env PORT=4110` showed the value in its shell and in a child process (1 of 1). A full worker run with `setup` is not yet run live: only the self-test, which uses a fake herdr, has passed.

## Addendum 2026-12-30: look for the same bug elsewhere

- `reviewer` searches for the same pattern after a confirmed defect and reports each match as out-of-scope. It does not fix matches, and they do not change the verdict. The reviewer section of the `team-workflow` brief has the same rule, because herdr reviewers have no agent definition.
- `draft-pr` does the search for a bug fix and lists the matches in the body, fixed or not. An unfixed security hole is the exception: a public pull request would disclose it.
- Basis: the [variant analysis plugin](https://github.com/trailofbits/skills/tree/main/plugins/variant-analysis) from Trail of Bits, which goes from root cause to exact match, general pattern, triage and report (audit row C099, verified). The skills carry the rule and no citation.
