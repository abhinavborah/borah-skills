# Proof for a pull request

A reviewer wants to see that the problem was real and that the change fixes it. Pick the proof by the kind of change.

| Change | Proof |
|---|---|
| Bug fix | test that fails on the base and passes on the head, plus the same steps run on both builds |
| User interface | screenshots before and after, same window size, light and dark if the app has both |
| Interaction or timing | a short recording, plus the steps in text |
| Performance | the same benchmark on both commits: command, machine, number of runs, median and spread |
| New feature | tests, one real run with its output, and a screenshot if it is visible |
| Docs only | the commands in the docs, run as written |
| Refactor | the existing tests, and a sentence that says behavior does not change |

## Failing test

1. Make a temporary worktree of the base commit.
2. Copy only the new test file into it. Run the new tests there and keep the real output.
3. Run the same tests on the head commit.
4. Say which tests fail on the base. A guard test that passes on both is useful, but call it that.
5. Remove the temporary worktree.

## Real run

- Build both commits and run the same steps on each.
- Use a throwaway folder, a test account and a local server if the project has one. Keep the user's own settings and data out of reach.
- Before you start something on the user's screen, ask. Give the exact clicks.
- Paste terminal output as text. Text can be searched and copied. A screenshot is an extra.

## Images and recordings

- Show only what proves the point. Crop the rest.
- Label which commit each image comes from.
- GitHub shows PNG, JPG, GIF, MP4 and MOV files in a pull request. It does not play asciinema recordings. Convert them to GIF, or paste the text.
- `asciinema upload` publishes the recording. Ask the user first.

## Mistakes to look for

- The output comes from an older commit, so the test count or line number is wrong.
- The command in the text is not the command that ran.
- The steps to reproduce were never run as written.
- "All tests pass" when only a filter ran. Give the passed, failed and skipped counts.
- A bug found by reading code is described as reproduced.
