# Estimating agent time

Dated 2026-12-05. Coding models are poor at forecasting their own run time, and they tend to think in human hours.

## Evidence

- On 222 tasks, three agents had median run times of 6 to 13 minutes and typical forecast misses of a factor of 2.6 to 3.8 ([AgentTime](https://arxiv.org/html/2610.09944v1), 2026-10). Reading elapsed time with a clock tool was almost exact.
- Older models overshot real duration 4 to 7 times ([study](https://arxiv.org/abs/2604.00010), 2026-03).
- METR time horizons measure task difficulty in human expert time, not how long the agent runs ([METR](https://metr.org/time-horizons/), 2026-09). Do not read them as agent minutes.
- Runs on hard tasks can pass an hour, and run time depends on model, harness and effort level. There is no single "agent minutes per task" figure.

## Rules

The numbers below marked "guess" are not measured. Replace them with your own timings as soon as you have them.

1. Run `date` before reading or planning, and again at every checkpoint.
2. Keep two clocks apart: agent minutes, and human time (answers, permission prompts, review, manual checks). Human time is often the larger one.
3. Do not ask yourself how many minutes something takes. Count steps.
4. For each step, count the expected tool calls. Agent minutes = calls x seconds per call / 60. Use 20 seconds per call until measured (guess).
5. Add fixed costs as separate lines: dependency install, build, full test run, server start, deploy. Time each the first time and reuse that value.
6. Starting ranges per step (guess, replace after step 1):
   - one small edit with a check: 1 to 3 minutes
   - one feature across a few files with tests: 5 to 15 minutes
   - unfamiliar setup, new service or unclear bug: 15 to 20 minutes of calls, with a hard cap. A step over about 60 calls (20 minutes at rule 4's rate) must be split (rule 12). A step may run longer only when most of its time is a fixed cost such as install or build (rule 5).
7. Give a range and plan with the high end.
8. After step 1, compute actual / planned and apply it to the remaining steps. Repeat at each checkpoint.
9. Order steps by risk and value, so the timebox can end at any checkpoint with something that works.
10. Re-plan at 2 times a step's estimate (guess), at the third identical failure, or when half the time is gone with less than half the steps done.
11. The timebox is a cap, not a work order. Finishing early is fine.
12. A unit is too big if it needs more than about 60 tool calls (guess). Split it.
13. Keep about 25% of the timebox for the end to end check, fixes and the report (guess). Put the human's review time on top.
14. Say what will not fit before starting.
15. Log planned and actual minutes per step with model, harness and effort level. Use that history next time.

## Estimate block

Call counts and fixed-cost minutes in this example are guesses. Agent min = calls x 20 / 60.

```text
Start: 14:02 (clock)  Timebox: 45 min  Ends: 14:47
Done: <one flow and how to prove it>
Not building: <non-goals>
Phase    Step                          calls  agent min (low-high)  human min
Base     setup + run                   9-15   3-5                   0
Base     fixed: install, server start  -      3                     0
Base     walking skeleton              24-36  8-12                  0
Iterate  one gap                       18-27  6-9                   0
Polish   user-visible path             6-12   2-4                   0
Verify   verify + report               15-21  5-7                   10 (review)
Verify   fixed: full test, clean run   -      3                     0
Phase ends (from the shares): base 14:22, iterate 14:31, polish 14:36, verify 14:47
Will not fit: a second gap
Cut first if over: polish
```

Arithmetic at the high end:

- Base: 5 + 3 + 12 = 20 min, share 45% of 45 = 20.25.
- Iterate: 9 min, share 20% = 9.
- Polish: 4 min, share 10% = 4.5.
- Verify and report: 7 + 3 = 10 min, share 25% = 11.25.
- Total: 20 + 9 + 4 + 10 = 43 min, inside 45. Low end: 3 + 3 + 8 + 6 + 2 + 5 + 3 = 30 min.
- A second gap adds up to 9 min: 43 + 9 = 52, over 45. So it is cut before the start.
- The 10 min of human review is on the other clock, on top of the timebox (rules 2 and 13).
