#!/usr/bin/env python3
"""Find writing problems in a markdown or text file.

Usage: check_text.py <file> [--publish]
       check_text.py --self-test

ERROR  dashes used as punctuation. With --publish also: placeholders, personal
       paths, email addresses and tokens.
WARN   long sentences, semicolons, and words or phrases that often read as AI text.

Writing rules skip code blocks, inline code, link targets and HTML comments.
The --publish rules read everything, because private data also leaks from code.
Exit 1 when there is an ERROR, 2 on a usage error.
"""
import re
import sys

MAX_WORDS = 25
DASHES = re.compile("[\u2013\u2014]|(?<=\\s)--(?=\\s)")
PHRASES = re.compile(
    r"\b(not (?:just|only|merely)|it'?s not|here'?s the thing|let'?s dive|worth noting"
    r"|in order to|at its core|i hope this helps|additionally|furthermore|moreover"
    r"|crucial|pivotal|robust|seamless(?:ly)?|comprehensive|leverag(?:e|es|ing)"
    r"|delv(?:e|es|ing)|showcas(?:e|es|ing)|utiliz(?:e|es|ing)|enhanc(?:e|es|ing)"
    r"|streamlin(?:e|es|ing)|cutting-edge|effortless(?:ly)?)\b"
    r"|, (?:ensuring|highlighting|underscoring|showcasing|reflecting|enabling)\b",
    re.I,
)
PUBLISH = [
    ("placeholder", re.compile(r"\b(?:TODO|FIXME|TBD|XXX)\b|<<[^>\n]*>>|\[(?:IMAGE|ATTACH|SCREENSHOT)\b")),
    ("personal path", re.compile(r"/(?:Users|home)/(?!example\b|runner\b|you\b)[\w.-]+|[A-Z]:\\Users\\[\w.-]+")),
    ("email address", re.compile(r"\b[\w.+-]+@(?!example\.|users\.noreply\.)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b", re.I)),
    ("token", re.compile(r"\b(?:gh[pousr]_\w{16,}|github_pat_\w{16,}|sk-[\w-]{16,}|AKIA[A-Z0-9]{16}|xox[abpr]-[\w-]{10,})")),
]


def blank(match):
    """Replace a match with spaces, so line numbers stay correct."""
    return re.sub(r"[^\n]", " ", match.group())


def prose(text):
    text = re.sub(r"\A---\n.*?\n---\n", blank, text, flags=re.S)
    text = re.sub(r"^(`{3,}|~{3,}).*?^\1[^\n]*$", blank, text, flags=re.S | re.M)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    # One word in place of code, so that a sentence keeps its length.
    text = re.sub(r"`[^`\n]+`", "code", text)
    text = re.sub(r"\]\([^)\n]*\)", "]", text)
    return re.sub(r"https?://\S+", "link", text)


def blocks(text):
    """Yield (first line number, text) per paragraph, list item or heading."""
    start, lines = 0, []
    for number, line in enumerate(text.split("\n") + [""], 1):
        new = re.match(r"\s*(?:[-*+] |\d+[.)] |#+ |>|\|)", line)
        if lines and (not line.strip() or new):
            yield start, " ".join(lines)
            lines = []
        if line.strip() and not line.lstrip().startswith("|"):
            if not lines:
                start = number
            lines.append(line.strip())


def check(text, publish=False):
    found = []
    body = prose(text)
    for number, line in enumerate(body.split("\n"), 1):
        if DASHES.search(line):
            found.append((number, "ERROR", "dash used as punctuation"))
        if ";" in line:
            found.append((number, "WARN", "semicolon, write two sentences"))
        for match in PHRASES.finditer(line):
            found.append((number, "WARN", f"phrase: {match.group().strip(', ')}"))
    for number, block in blocks(body):
        for sentence in re.split(r"(?<=[.!?:])\s+", block):
            count = len(re.findall(r"[\w'/.-]*\w", sentence))
            if count > MAX_WORDS:
                found.append((number, "WARN", f"{count} words: {sentence[:60]}..."))
    if publish:
        for number, line in enumerate(text.split("\n"), 1):
            for name, pattern in PUBLISH:
                if pattern.search(line):
                    found.append((number, "ERROR", name))
    return sorted(found)


def self_test():
    dash = "\u2014"
    double = " " + "-" * 2 + " "
    long = "word " * 26
    cases = [
        ("Short and clear.", False, []),
        (f"One {dash} two.", False, ["dash used as punctuation"]),
        (f"Run `a{double}b` or `x; y`.\n\n```sh\nfoo{double}bar; baz\n```\n", False, []),
        (f"One{double}two.", False, ["dash used as punctuation"]),
        ("First; second.", False, ["semicolon, write two sentences"]),
        ("A robust fix.", False, ["phrase: robust"]),
        (f"{long}.", False, ["26 words"]),
        ("- short item\n- " + "word " * 20 + "\n- " + "word " * 20, False, []),
        ("| " + long + " |", False, []),
        ("Run at TODO.", False, []),
        ("Run at TODO.", True, ["placeholder"]),
        ("```\n/Users/someone/code\n```", True, ["personal path"]),
        ("~/code/example and /Users/example/code", True, []),
        ("me@corp.com, tester@example.com", True, ["email address"]),
        ("ghp_" + "a" * 20, True, ["token"]),
    ]
    for text, publish, expected in cases:
        got = [message for _, _, message in check(text, publish)]
        ok = len(got) == len(expected) and all(g.startswith(e) for g, e in zip(got, expected))
        assert ok, (text[:50], got, expected)
    assert check("ok\n\n```\nx\n```\n\nA; b.")[0][0] == 7
    print(f"self-test ok: {len(cases) + 1} cases")


def main(args):
    if args == ["--self-test"]:
        return self_test()
    files = [a for a in args if a != "--publish"]
    if len(files) != 1 or files[0].startswith("-"):
        print(__doc__, file=sys.stderr)
        return 2
    with open(files[0], encoding="utf-8") as handle:
        found = check(handle.read(), "--publish" in args)
    for number, level, message in found:
        print(f"{files[0]}:{number}: {level}: {message}")
    errors = sum(level == "ERROR" for _, level, _ in found)
    print(f"{errors} errors, {len(found) - errors} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
