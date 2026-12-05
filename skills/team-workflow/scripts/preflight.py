#!/usr/bin/env python3
"""Check that a repository is ready for parallel workers in worktrees.

Usage: preflight.py [--root DIR] [--fix] [--home DIR] [--host claude|codex]
       preflight.py --herdr [--own-pane ID] [--root DIR] [--home DIR]
       preflight.py --self-test

Checks:
  repo      a git repository with at least one commit
  clean     no uncommitted changes, so the skeleton (and an in-repo plan) is committed
  baseRef   worktree.baseRef is "head". By default a subagent worktree branches from the
            default branch on the remote, and would miss every unpushed commit.
--fix writes worktree.baseRef = "head" into <root>/.claude/settings.json (tool config, so ask first).
--host codex skips baseRef: Codex has no worktree isolation, the orchestrator creates
worktrees from local HEAD itself. --fix is refused with --host codex.
--herdr checks dispatch to herdr panes: HERDR_ENV is 1, herdr is on PATH, the team gate file
<home>/.claude/.team-active is not "off", --own-pane is a working pane of this workspace, and the
tree is clean. It skips baseRef, because worktrees are made from local HEAD.
Exit 1 when any check fails. Exit 3 with --herdr when herdr dispatch is not possible here
(no herdr, or teams are off): use the in-process path.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def base_ref(root, home):
    """Effective worktree.baseRef: local settings, then project, then user."""
    for p in (root / ".claude" / "settings.local.json", root / ".claude" / "settings.json", home / ".claude" / "settings.json"):
        if p.exists():
            try:
                v = json.loads(p.read_text()).get("worktree", {}).get("baseRef")
            except (ValueError, AttributeError):
                v = None
            if v:
                return v
    return None


def check(root, home, host="claude"):
    out = []
    if git(root, "rev-parse", "--verify", "-q", "HEAD")[0]:
        return ["repo: not a git repository with a commit"]
    dirty = git(root, "status", "--porcelain", "--", ".", ":(exclude).claude")[1]
    if dirty:
        out.append("clean: uncommitted changes; commit the skeleton (and the plan, if the docs home is in the repo) so worktrees contain them:\n  " + dirty.replace("\n", "\n  "))
    has_remote = bool(git(root, "remote")[1])
    if host == "claude" and base_ref(root, home) != "head" and has_remote:
        out.append('baseRef: worktree.baseRef is not "head"; subagent worktrees would branch from the remote default branch and miss unpushed work. Run with --fix.')
    return out


def herdr_panes(workspace):
    r = subprocess.run(["herdr", "pane", "list", "--workspace", workspace], capture_output=True, text=True)
    if r.returncode:
        return []
    return json.loads(r.stdout)["result"]["panes"]


def check_herdr(root, home, own, env=os.environ, which=shutil.which, panes=herdr_panes):
    """Returns (exit code, findings)."""
    if env.get("HERDR_ENV") != "1" or not which("herdr"):
        return 3, ["herdr: unavailable (HERDR_ENV is not 1, or herdr is not on PATH)"]
    flag = home / ".claude" / ".team-active"
    if flag.exists() and flag.read_text().strip() == "off":
        return 3, ["teams: off in ~/.claude/.team-active; do not spawn panes"]
    out = check(root, home, "codex")
    listed = panes(env.get("HERDR_WORKSPACE_ID", ""))
    mine = [p for p in listed if p.get("pane_id") == own]
    if not mine or mine[0].get("agent_status") != "working":
        rows = [f"  {p.get('pane_id')}  {p.get('terminal_title_stripped', '')}  {p.get('cwd', '')}" for p in listed if p.get("agent_status") == "working"]
        out.append("own-pane: pass --own-pane with the pane whose title is this session. The inherited pane variable can be stale. Working panes:\n" + "\n".join(rows))
    return (1 if out else 0), out


def fix(root):
    sp = root / ".claude" / "settings.json"
    sp.parent.mkdir(exist_ok=True)
    cfg = json.loads(sp.read_text()) if sp.exists() else {}
    cfg.setdefault("worktree", {})["baseRef"] = "head"
    sp.write_text(json.dumps(cfg, indent=2) + "\n")


def self_test():
    def run(*a, cwd):
        return subprocess.run(list(a), cwd=cwd, capture_output=True, text=True)

    with tempfile.TemporaryDirectory() as t:
        r, home = Path(t) / "r", Path(t) / "home"
        r.mkdir()
        home.mkdir()
        run("git", "init", "-q", cwd=r)
        assert check(r, home)[0].startswith("repo"), "no commit must fail"
        run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "i", cwd=r)
        assert check(r, home) == [], "no remote: local HEAD is used, so nothing to fix"
        run("git", "remote", "add", "origin", "https://example.invalid/x.git", cwd=r)
        assert "baseRef" in "".join(check(r, home)), check(r, home)
        assert check(r, home, "codex") == [], "codex host skips baseRef"
        fix(r)
        assert check(r, home) == [], check(r, home)
        (r / "plan.md").write_text("x\n")
        assert "clean" in "".join(check(r, home)), check(r, home)
        (home / ".claude").mkdir()
        (home / ".claude" / "settings.json").write_text('{"worktree":{"baseRef":"head"}}')
        (r / ".claude" / "settings.json").unlink()
        run("git", "add", "plan.md", cwd=r)
        run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "p", cwd=r)
        assert check(r, home) == [], "user-level setting counts"

        env = {"HERDR_ENV": "1", "HERDR_WORKSPACE_ID": "w1"}
        listed = lambda ws: [{"pane_id": "w1:p1", "agent_status": "working"}, {"pane_id": "w1:p2", "agent_status": "idle"}]
        kw = dict(env=env, which=lambda n: "/bin/herdr", panes=listed)
        assert check_herdr(r, home, "w1:p1", **kw) == (0, [])
        assert check_herdr(r, home, "w1:p2", **kw)[0] == 1, "an idle pane is not this session"
        assert "w1:p1" in check_herdr(r, home, None, **kw)[1][0]
        assert check_herdr(r, home, "w1:p1", env={}, which=kw["which"], panes=listed)[0] == 3
        assert check_herdr(r, home, "w1:p1", env=env, which=lambda n: None, panes=listed)[0] == 3
        (home / ".claude" / ".team-active").write_text("off\n")
        assert check_herdr(r, home, "w1:p1", **kw)[0] == 3
    print("self-test ok")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", default=".")
    p.add_argument("--home", default=str(Path.home()))
    p.add_argument("--fix", action="store_true")
    p.add_argument("--host", choices=("claude", "codex"), default="claude")
    p.add_argument("--herdr", action="store_true")
    p.add_argument("--own-pane")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        self_test()
        sys.exit(0)
    root = Path(a.root).resolve()
    if a.fix and a.host == "codex":
        p.error("--fix writes Claude Code settings; it does not apply with --host codex")
    if a.herdr:
        if a.fix:
            p.error("--fix does not apply with --herdr")
        code, res = check_herdr(root, Path(a.home), a.own_pane)
        print("\n".join(res) or "herdr preflight ok")
        sys.exit(code)
    if a.fix:
        fix(root)
    res = check(root, Path(a.home), a.host)
    print("\n".join(res) or "team-workflow preflight ok")
    sys.exit(1 if res else 0)
