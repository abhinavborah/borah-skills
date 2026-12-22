"""Check references/floor.md: ids F1..Fn in order, each rule one line, then one Check line naming L1-L6 or review."""
import re
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "references/floor.md"
lines = open(path).read().splitlines()
RULE = re.compile(r"^F(\d+)\. \S")
CHECK = re.compile(r"^Check: (?:measured \((L[1-6])\)|review)$")
errs, ids, measured = [], [], {}
for i, line in enumerate(lines):
    if line.startswith("Check:") and not CHECK.match(line):
        errs.append(f"line {i + 1}: bad check line: {line}")
    m = RULE.match(line)
    if not m:
        continue
    n = int(m.group(1))
    ids.append(n)
    nxt = lines[i + 1] if i + 1 < len(lines) else ""
    c = CHECK.match(nxt)
    if not c:
        errs.append(f"F{n}: next line is not a valid Check line: {nxt!r}")
    elif c.group(1):
        measured[f"F{n}"] = c.group(1)
if ids != list(range(1, len(ids) + 1)):
    errs.append(f"ids not F1..F{len(ids)} in order: {ids}")
if len(ids) > 40:
    errs.append(f"{len(ids)} rules, limit 40")
print(f"rules: {len(ids)}, review: {len(ids) - len(measured)}, measured: {len(measured)}")
print("measured:", ", ".join(f"{k}={v}" for k, v in measured.items()))
print("\n".join(errs) if errs else "floor check ok")
sys.exit(1 if errs else 0)
