# Body when the repo has no template

Remove each section that does not apply. A small change needs only "Problem", "Change" and "How I checked it".

````markdown
## Problem

What a user sees, and when. One or two sentences.

Closes #123

## Change

What the code does now. One bullet for each behavior a reviewer should know.

## Reproduce

1. Exact steps, starting from an empty folder or a fresh clone.

On `main` (`<base commit>`):

```
real output
```

With this change (`<head commit>`):

```
real output
```

## Same mistake elsewhere

For a bug fix. Searched for `<pattern>` at `<head commit>`:

- `path:line`: fixed here.
- `path:line`: not fixed, and why.

## How I checked it

- `<command>`: passed, failed and skipped counts.
- New tests: what each one protects. Which ones fail on `main`.
- Not run: what, and why.

## Limits

- What this does not fix or was not tested.
````

Keep a table only if it compares things. Keep the design history out: the reviewer needs the result and the reason, not each attempt.
