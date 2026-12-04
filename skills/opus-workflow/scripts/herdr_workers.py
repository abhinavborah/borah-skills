#!/usr/bin/env python3
"""Herdr mechanics for opus-workflow: spawn workers in split panes, wait for them, tear them down.

Usage: herdr_workers.py spawn --run DIR --from-pane ID [--repo DIR] [--base REF]
                        (--packet NAME ... | --readonly NAME ...) [--kind claude|codex] [--model M]
       herdr_workers.py watch --run DIR [--timeout SEC] [--interval SEC] [--idle-polls N] [NAME ...]
       herdr_workers.py teardown --run DIR [--force] [NAME ...]
       herdr_workers.py --self-test

DIR (the run dir) holds briefs/NAME.md, status/NAME.md and state.json. Keep it outside the repo.
--packet makes a git worktree <main repo>.NAME on branch NAME and starts the worker there.
--readonly starts the worker in the repo itself (reviewer, research).
watch exit codes: 0 all done, 10 stalled, 11 blocked, 12 agent gone, 13 timeout, 14 idle without done.
teardown exit codes: 0 clean, 1 something is left over.
Pane ids are always explicit, because the inherited current-pane variable can be stale.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

NAME = re.compile(r"[a-z][a-z0-9_-]{0,31}\Z")
RESERVED = {"docs", "swarm"}  # <repo>.docs is the docs home, <repo>.swarm holds run dirs
MAX_LIVE = 5
DONE = re.compile(r"^STATUS: DONE\s*$", re.M)
STALLED = re.compile(r"^STALLED:.*$", re.M)


def sh(argv):
    r = subprocess.run(argv, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


class Fail(Exception):
    pass


def must(run, argv):
    rc, out, err = run(argv)
    if rc:
        raise Fail(f"{' '.join(argv[:4])} failed: {(err or out).strip()}")
    return out


def herdr_json(run, *args):
    return json.loads(must(run, ["herdr", *args]))["result"]


def panes(run):
    ws = os.environ.get("HERDR_WORKSPACE_ID")
    return {p["pane_id"]: p for p in herdr_json(run, "pane", "list", *(["--workspace", ws] if ws else []))["panes"]}


def agents(run):
    return herdr_json(run, "agent", "list")["agents"]


def load(rundir):
    p = rundir / "state.json"
    return json.loads(p.read_text()) if p.exists() else {"own_pane": None, "before": [], "workers": {}, "panes": []}


def save(rundir, state):
    tmp = rundir / "state.json.tmp"
    tmp.write_text(json.dumps(state, indent=2) + "\n")
    tmp.replace(rundir / "state.json")


def main_root(run, repo):
    common = must(run, ["git", "-C", str(repo), "rev-parse", "--path-format=absolute", "--git-common-dir"]).strip()
    return Path(common).parent


def worktree(run, repo, name, base):
    root = main_root(run, repo)
    path = root.parent / f"{root.name}.{name}"
    if path.exists():  # resume or respawn: reuse only the worktree that is on this packet's branch
        rc, out, _ = run(["git", "-C", str(path), "rev-parse", "--abbrev-ref", "HEAD"])
        if rc or out.strip() != name:
            raise Fail(f"{path} exists and is not a worktree on branch {name}")
        return path
    must(run, ["git", "-C", str(repo), "worktree", "add", str(path), "-b", name, base])
    return path


def agent_args(kind, model, rundir, readonly):
    if kind == "codex":
        return ["--sandbox", "workspace-write", "--add-dir", str(rundir)] + (["--model", model] if model else [])
    deny = ["Agent", "Workflow", "Bash(herdr:*)", "Bash(git push:*)"] + (["Edit", "NotebookEdit"] if readonly else [])
    return ["--model", model or "sonnet", "--permission-mode", "auto", "--disallowedTools", *deny, "--add-dir", str(rundir)]


def first_prompt(rundir, name, cwd, readonly):
    brief, status = rundir / "briefs" / f"{name}.md", rundir / "status" / f"{name}.md"
    writes = f"{status}" if readonly else f"files your brief lists under May write inside {cwd}, commits on your branch there, and {status}"
    return (
        "You are a Depth 1 Teammate. You may spawn in-process subagents (Depth 2) but cannot spawn further teammates. "
        "Require plan approval before making changes. Report stalls and failures to the lead. "
        "This run is stricter: you are a leaf, so do not spawn subagents either. "
        f"NOTE: the plan is already approved by the user; these writes are pre-approved, do not stop to ask: {writes}. "
        f"Read {brief} and execute it. Your name is {name}. Report only through {status} until it ends with STATUS: DONE."
    )


def split_target(own, mine):
    """Own pane splits right once, the first worker splits right (2 columns), the rest split down."""
    if not mine:
        return own, "right"
    if len(mine) == 1:
        return mine[0], "right"
    return mine[len(mine) - 2], "down"


def start_agent(run, sleep, name, kind, pane, extra):
    argv = ["herdr", "agent", "start", name, "--kind", kind, "--pane", pane, "--timeout", "60000", "--", *extra]
    sleep(3)  # a fresh pane is not at its shell prompt yet
    out = err = ""
    for _ in range(20):
        rc, out, err = run(argv)
        if not rc:
            return
        if "agent_pane_busy" not in err + out:
            break
        sleep(1)
    raise Fail(f"agent start {name} on {pane} failed: {(err or out).strip()}")


def spawn(rundir, own, repo, names, readonly, kind="claude", model=None, base="HEAD", run=sh, sleep=time.sleep):
    for n in names:
        if not NAME.match(n) or n in RESERVED:
            raise Fail(f"bad name {n!r}: use [a-z][a-z0-9_-], at most 32, and not {sorted(RESERVED)}")
        if not (rundir / "briefs" / f"{n}.md").is_file():
            raise Fail(f"missing brief {rundir / 'briefs' / (n + '.md')}")
    state = load(rundir)
    live = panes(run)
    if own not in live:
        raise Fail(f"pane {own} is not in this workspace")
    state["own_pane"] = own
    state["before"] = state["before"] or sorted(live)
    (rundir / "status").mkdir(parents=True, exist_ok=True)
    for name in names:
        running = {a.get("name") for a in agents(run)}
        if name in running:
            raise Fail(f"an agent named {name} is already running")
        if sum(1 for w in state["workers"] if w in running) >= MAX_LIVE:
            raise Fail(f"{MAX_LIVE} workers are already running; tear down finished workers first")
        cwd = Path(repo).resolve() if readonly else worktree(run, repo, name, base)
        status = rundir / "status" / f"{name}.md"
        if status.exists():  # keep the partial report of an earlier attempt, but do not read it as current
            status.replace(status.with_suffix(".prev.md"))
        live = panes(run)
        target, direction = split_target(own, [p for p in state["panes"] if p in live])
        pane = herdr_json(run, "pane", "split", target, "--direction", direction, "--cwd", str(cwd), "--no-focus")["pane"]["pane_id"]
        state["panes"].append(pane)
        state["workers"][name] = {"pane": pane, "cwd": str(cwd), "kind": kind, "readonly": readonly, "branch": None if readonly else name}
        save(rundir, state)  # before the start, so a failed start still leaves a pane teardown knows about
        start_agent(run, sleep, name, kind, pane, agent_args(kind, model, rundir, readonly))
        rc, out, err = run(["herdr", "agent", "prompt", name, first_prompt(rundir, name, cwd, readonly), "--wait", "--until", "working", "--until", "blocked", "--timeout", "30000"])
        note = "prompted" if not rc else f"PROMPT UNCONFIRMED, read the pane before resending: {(err or out).strip()}"
        print(f"{name} pane={pane} cwd={cwd} {note}")


def watch(rundir, names=None, timeout=2700, interval=30, idle_polls=6, run=sh, sleep=time.sleep, clock=time.monotonic):
    state = load(rundir)
    names = names or [n for n, w in state["workers"].items() if not w.get("closed")]
    if not names:
        raise Fail("no workers to watch")
    end, idle, gone = clock() + timeout, {}, {}
    while True:
        texts = {n: (p.read_text() if (p := rundir / "status" / f"{n}.md").exists() else "") for n in names}
        stalled = [f"{n}: {m.group(0)}" for n, t in texts.items() if (m := STALLED.search(t))]
        if stalled:
            return 10, "STALLED " + "; ".join(stalled)
        pending = [n for n in names if not DONE.search(texts[n])]
        if not pending:
            return 0, f"ALL DONE {len(names)}/{len(names)}"
        try:
            seen = {a.get("name"): a.get("agent_status") for a in agents(run)}
        except (Fail, ValueError, KeyError):
            seen = None  # a failed poll proves nothing about the workers
        if seen is not None:
            blocked = [n for n in pending if seen.get(n) == "blocked"]
            if blocked:
                return 11, f"BLOCKED {' '.join(blocked)}"
            for n in pending:
                gone[n] = gone.get(n, 0) + 1 if n not in seen else 0
                idle[n] = idle.get(n, 0) + 1 if seen.get(n) in ("idle", "done") else 0
            lost = [n for n in pending if gone[n] >= 2]
            if lost:
                return 12, f"GONE {' '.join(lost)}"
            quiet = [n for n in pending if idle[n] >= idle_polls]
            if quiet:
                return 14, f"IDLE without STATUS: DONE {' '.join(quiet)}"
        if clock() >= end:
            return 13, f"TIMEOUT pending: {' '.join(pending)}"
        sleep(interval)


def same_dir(a, b):
    try:
        return os.path.samefile(a, b)
    except (OSError, TypeError):
        return a == b


def teardown(rundir, names=None, force=False, run=sh, sleep=time.sleep):
    state = load(rundir)
    chosen = names or list(state["workers"])
    unknown = [n for n in chosen if n not in state["workers"]]
    if unknown:
        raise Fail(f"not spawned by this run: {' '.join(unknown)}")
    left = []
    for name in chosen:
        w = state["workers"][name]
        if w.get("closed"):
            continue
        pane = w["pane"]
        agent = next((a for a in agents(run) if a.get("pane_id") == pane), None)
        if agent and agent.get("name") != name:
            left.append(f"{name}: pane {pane} now hosts another agent, not touched")
            continue
        if agent:
            status = rundir / "status" / f"{name}.md"
            finished = status.exists() and DONE.search(status.read_text())
            if agent.get("agent_status") in ("working", "blocked") and not finished and not force:
                left.append(f"{name}: still {agent['agent_status']}, not shut down (use --force)")
                continue
            run(["herdr", "agent", "prompt", name, "/exit"])
            for _ in range(15):
                sleep(1)
                if not any(a.get("name") == name for a in agents(run)):
                    break
            else:
                if not force:
                    left.append(f"{name}: did not exit, pane {pane} kept")
                    continue
        info = panes(run).get(pane)
        if info and pane != state["own_pane"]:
            if not same_dir(info.get("cwd"), w["cwd"]):
                left.append(f"{name}: pane {pane} is in {info.get('cwd')}, not {w['cwd']}, not closed")
                continue
            rc, out, err = run(["herdr", "pane", "close", pane])
            if rc:
                left.append(f"{name}: could not close pane {pane}: {(err or out).strip()}")
                continue
        w["closed"] = True
        save(rundir, state)
        print(f"{name}: closed")
    now = panes(run)
    current = {w["pane"] for w in state["workers"].values()}
    for pane in state["panes"]:  # left behind by a respawn or a failed start
        if pane in now and pane not in current:
            left.append(f"pane {pane}: created by this run, no worker uses it, close it by hand")
    missing = [p for p in state["before"] if p not in now]
    if missing:
        print(f"note: panes that existed before the run are gone: {' '.join(missing)}")
    for name, w in state["workers"].items():
        if w["branch"] and Path(w["cwd"]).exists():
            print(f"worktree left: {w['cwd']} (branch {w['branch']}); remove it after the merge")
    print("\n".join(left) or "teardown clean")
    return 1 if left else 0


class FakeHerdr:
    """Stands in for herdr in the self-test; git commands run for real."""

    def __init__(self, cwd):
        self.panes = {"w1:p1": {"pane_id": "w1:p1", "cwd": cwd}}
        self.agents, self.calls, self.busy, self.n = {}, [], 0, 1

    def __call__(self, argv):
        if argv[0] != "herdr":
            return sh(argv)
        self.calls.append(argv)
        ok = lambda result: (0, json.dumps({"result": result}), "")
        verb = tuple(argv[1:3])
        if verb == ("pane", "list"):
            return ok({"panes": list(self.panes.values())})
        if verb == ("pane", "split"):
            self.n += 1
            pane = f"w1:p{self.n}"
            self.panes[pane] = {"pane_id": pane, "cwd": argv[argv.index("--cwd") + 1]}
            return ok({"pane": self.panes[pane]})
        if verb == ("pane", "close"):
            del self.panes[argv[3]]
            return ok({})
        if verb == ("agent", "list"):
            return ok({"agents": list(self.agents.values())})
        if verb == ("agent", "start"):
            if self.busy:
                self.busy -= 1
                return 1, "", '{"error":{"code":"agent_pane_busy"}}'
            self.agents[argv[3]] = {"name": argv[3], "pane_id": argv[argv.index("--pane") + 1], "agent_status": "idle"}
            return ok({})
        if verb == ("agent", "prompt"):
            if argv[4] == "/exit":
                del self.agents[argv[3]]
            return ok({})
        return 2, "", "unknown"


def self_test():
    nosleep = lambda s: None
    assert split_target("o", []) == ("o", "right")
    assert split_target("o", ["a"]) == ("a", "right")
    assert split_target("o", ["a", "b"]) == ("a", "down")
    assert split_target("o", ["a", "b", "c"]) == ("b", "down")
    with tempfile.TemporaryDirectory() as t:
        repo, rundir = Path(t).resolve() / "repo", Path(t).resolve() / "repo.swarm"
        (rundir / "briefs").mkdir(parents=True)
        repo.mkdir()
        for argv in (["init", "-q"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "i"]):
            must(sh, ["git", "-C", str(repo), *argv])
        for n in ("api", "web", "review", "docs"):
            (rundir / "briefs" / f"{n}.md").write_text("x\n")
        fake = FakeHerdr(str(repo))
        for bad in ("Api", "docs", "nobrief"):
            try:
                spawn(rundir, "w1:p1", repo, [bad], False, run=fake, sleep=nosleep)
                raise AssertionError(bad)
            except Fail:
                pass
        fake.busy = 2
        spawn(rundir, "w1:p1", repo, ["api", "web"], False, run=fake, sleep=nosleep)
        spawn(rundir, "w1:p1", repo, ["review"], True, model="opus", run=fake, sleep=nosleep)
        state = load(rundir)
        assert [state["workers"][n]["pane"] for n in ("api", "web", "review")] == ["w1:p2", "w1:p3", "w1:p4"]
        assert (repo.parent / "repo.api" / ".git").exists() and state["workers"]["review"]["cwd"] == str(repo)
        starts = [c for c in fake.calls if c[1:3] == ["agent", "start"]]
        assert len(starts) == 5, "two busy retries"
        assert starts[0][starts[0].index("--model") + 1] == "sonnet" and "Agent" in starts[0] and "Edit" not in starts[0]
        assert "opus" in starts[-1] and "Edit" in starts[-1]
        assert not any("--current" in c for c in fake.calls)

        names = ["api", "web", "review"]
        ticks = iter(range(1000))
        kw = dict(names=names, run=fake, sleep=nosleep, clock=lambda: next(ticks))
        for a in fake.agents.values():
            a["agent_status"] = "working"
        assert watch(rundir, timeout=3, **kw)[0] == 13
        fake.agents["web"]["agent_status"] = "blocked"
        assert watch(rundir, **kw)[0] == 11
        fake.agents["web"]["agent_status"] = "idle"
        assert watch(rundir, idle_polls=2, **kw)[0] == 14
        held = fake.agents.pop("web")
        assert watch(rundir, **kw)[0] == 12
        fake.agents["web"] = held
        held["agent_status"] = "working"
        (rundir / "status" / "api.md").write_text("the rule says STALLED: reason\nSTALLED: tests fail\n")
        assert watch(rundir, **kw)[0] == 10

        for n in ("api", "review"):
            (rundir / "status" / f"{n}.md").write_text("report\nSTATUS: DONE\n")
        assert teardown(rundir, run=fake, sleep=nosleep) == 1, "web is still working"
        assert set(fake.panes) == {"w1:p1", "w1:p3"}, fake.panes
        (rundir / "status" / "web.md").write_text("STATUS: DONE\n")
        assert watch(rundir, run=fake, sleep=nosleep)[0] == 0
        assert teardown(rundir, run=fake, sleep=nosleep) == 0
        assert set(fake.panes) == {"w1:p1"} and not fake.agents

        # a respawn reuses the worktree and keeps the old report aside
        spawn(rundir, "w1:p1", repo, ["api"], False, run=fake, sleep=nosleep)
        assert (rundir / "status" / "api.prev.md").exists() and not (rundir / "status" / "api.md").exists()

        # the wave cap counts live agents, and teardown frees a slot
        wave = ["w2", "w3", "w4", "w5", "w6"]
        for n in wave:
            (rundir / "briefs" / f"{n}.md").write_text("x\n")
        spawn(rundir, "w1:p1", repo, wave[:4], True, run=fake, sleep=nosleep)
        try:
            spawn(rundir, "w1:p1", repo, ["w6"], True, run=fake, sleep=nosleep)
            raise AssertionError("cap")
        except Fail:
            pass
        (rundir / "status" / "w2.md").write_text("STATUS: DONE\n")
        assert teardown(rundir, ["w2"], run=fake, sleep=nosleep) == 0
        spawn(rundir, "w1:p1", repo, ["w6"], True, run=fake, sleep=nosleep)

        # a respawn after a dead agent leaves a pane that teardown reports
        old = load(rundir)["workers"]["w6"]["pane"]
        del fake.agents["w6"]
        spawn(rundir, "w1:p1", repo, ["w6"], True, run=fake, sleep=nosleep)
        assert teardown(rundir, force=True, run=fake, sleep=nosleep) == 1
        assert set(fake.panes) == {"w1:p1", old}, fake.panes
    print("self-test ok")


def cli(argv):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("spawn")
    s.add_argument("--run", required=True)
    s.add_argument("--from-pane", required=True)
    s.add_argument("--repo", default=".")
    s.add_argument("--base", default="HEAD")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--packet", nargs="+")
    g.add_argument("--readonly", nargs="+")
    s.add_argument("--kind", choices=("claude", "codex"), default="claude")
    s.add_argument("--model")
    w = sub.add_parser("watch")
    w.add_argument("--run", required=True)
    w.add_argument("--timeout", type=int, default=2700)
    w.add_argument("--interval", type=int, default=30)
    w.add_argument("--idle-polls", type=int, default=6)
    w.add_argument("names", nargs="*")
    d = sub.add_parser("teardown")
    d.add_argument("--run", required=True)
    d.add_argument("--force", action="store_true")
    d.add_argument("names", nargs="*")
    a = p.parse_args(argv)
    if os.environ.get("HERDR_ENV") != "1":
        raise Fail("HERDR_ENV is not 1: not inside a herdr pane")
    rundir = Path(a.run).resolve()
    if a.cmd == "spawn":
        spawn(rundir, a.from_pane, a.repo, a.packet or a.readonly, bool(a.readonly), a.kind, a.model, a.base)
        return 0
    if a.cmd == "watch":
        code, line = watch(rundir, a.names, a.timeout, a.interval, a.idle_polls)
        print(line)
        return code
    return teardown(rundir, a.names, a.force)


if __name__ == "__main__":
    if "--self-test" in sys.argv[1:]:
        self_test()
        sys.exit(0)
    try:
        sys.exit(cli(sys.argv[1:]))
    except Fail as e:
        sys.exit(str(e))
