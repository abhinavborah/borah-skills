---
name: draft-pr
description: Write a pull request that a maintainer can check, and open it as a draft after the user says yes. Follows the repo's template and tone, collects proof (failing then passing test, real before and after output, screenshots), checks each claim and scans for private data. Use when the user says create PR, draft PR, PR description or PR body, or contributes to someone else's repo. If the project has its own PR skill, use that one. Not for reviewing a pull request or fixing review comments.
---

# Draft PR

Paths below that start with `${CLAUDE_SKILL_DIR}` are in this skill's folder. In Codex and other hosts, use the folder that holds this SKILL.md.

Two rules have no exceptions:

- The pull request is always a draft. The author marks it ready with `gh pr ready <number>`.
- Do not fork, push, open or comment without a yes from the user in that moment. A yes to the text is not a yes to the push.

## 1. Learn the repo's rules

- Read the pull request template, `CONTRIBUTING.md` and the agent rules file (`AGENTS.md` or `CLAUDE.md`).
- Read three to five merged pull requests, at least one from an outside contributor. Note the length, the headings and the kind of proof.
- Search open and closed issues and pull requests for the same problem. Link what you find. Note open pull requests that edit the same files.
- Check if the project wants an issue first.

## 2. Collect proof

Read [references/proof.md](references/proof.md) and pick what fits the change. For a bug fix, the minimum is:

- The steps to reproduce, run exactly as written in the text.
- A test that fails on the base commit and passes on the head commit, with the real failure output.
- The checks that the project's CI runs.
- A search of the codebase for the same mistake that the fix corrects: first the exact form, then the general one. Read each match. List the real ones in the body, each as fixed or not fixed. If there are none, say what you searched for.

Do not list an unfixed security hole in a public pull request. Tell the user, and follow the repo's `SECURITY.md`.

Record the base and head commit with each result. If the head changes, the old results are stale: run them again.

## 3. Write the text

Fill the repo's own template. If there is none, use [references/body.md](references/body.md). Write with the `plain-writing` skill.

- Title: what changes, in the style of the repo's merged titles.
- Start with the problem as a user sees it. Then say what changed. Explain the cause only as far as a reviewer needs it.
- Put `Closes #<number>` on its own line in the body if an issue exists. In a commit message alone it does not link the pull request.
- List the limits: what you did not test, what still does not work, what you left out on purpose.
- Say "I ran" only for what was run. Mark the rest as not run, with the reason.

## 4. Check it

1. Go through the text sentence by sentence. Find the code line, the test or the output that supports each one. Fix or cut the rest.
2. Ask for an independent review of a change that is not trivial. A reviewer who did not write it finds stale output and claims that are too wide.
3. Run the checker from `plain-writing`. Fix every ERROR.

```shell
python3 "${CLAUDE_SKILL_DIR}/../plain-writing/scripts/check_text.py" --publish <body-file>
```

4. Look at each image. Names, email addresses, project ids, other windows and file paths must not show.
5. Check what the commits publish: `git log --format='%h %an <%ae> %s' <base>..HEAD`. If the author email is a personal one, ask the user if they want their GitHub noreply address. Follow the project's and the user's rules on attribution lines.

## 5. Ask, then open

Show the user the title, the body file, the commits, the changed files, the images and the target repo and branch. Ask for a yes to push and open the draft.

After the yes:

1. Fetch the base branch again. If it moved, rebase or merge as the project prefers, run the checks again and update the results in the text.
2. Check `git remote -v`. In a clone of someone else's repo, `origin` is their repo. Push to the user's fork by name, with an explicit branch. Never push to the default branch.
3. Open it: `gh pr create --draft --repo <owner/repo> --base <branch> --head <user>:<branch> --title "<title>" --body-file <body-file>`.
4. `gh` cannot upload images. Tell the user which file goes where, so that they can add it in the browser.
5. Read the pull request back and check that it is a draft and that CI started. Give the user the link.
