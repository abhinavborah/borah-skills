#!/usr/bin/env python3
"""Herdr mechanics for team-workflow: spawn workers in split panes, wait for them, tear them down.

Usage: herdr_workers.py spawn --run DIR --from-pane ID [--repo DIR] [--base REF]
                        (--packet NAME ... --plan PLAN.md | --readonly NAME ... [--plan PLAN.md])
                        --model M [--kind claude|codex|omp|agy] [--accept-trust]
       herdr_workers.py watch --run DIR [--timeout SEC] [--interval SEC] [--idle-polls N] [NAME ...]
       herdr_workers.py teardown --run DIR [--force] [NAME ...]
       herdr_workers.py --self-test

DIR (the run dir) holds briefs/NAME.md, status/NAME.md and state.json. Keep it outside the repo.
--packet makes a git worktree <main repo>.NAME on branch NAME and starts the worker there.
--readonly starts the worker in the repo itself (reviewer, research).
--plan names the plan with the `json ownership` ledger. A packet's optional "setup" command runs in its new
worktree before the pane opens. Each packet gets its own port: "base_port" (default 4100) plus 10 for each packet
before it in the ledger. Read-only workers start 500 above the base. The port is set as PORT in the pane.
Before the first prompt, spawn checks that the worker is ready and not at a dialog. --accept-trust lets it
answer Claude's folder trust dialog, which trusts that folder without a human look and enables the hooks,
permissions and helpers it declares, and Claude's add-directory dialog for the run dir. No other dialog is
answered. spawn has no default model. A notice that says "Closes in <n>s" is waited out.
spawn exit codes: 0 prompt sent (may print PROMPT UNCONFIRMED), 1 error, 15 a worker is not ready (trust or other dialog, blocked, or exited), not prompted,
16 the setup command failed or the worker's port is in use, no worker started.
Rerun spawn with the same name.
watch exit codes: 0 all done, 10 stalled, 11 blocked, 12 agent gone, 13 timeout, 14 idle without done,
1 or 2 script error (read stderr).
teardown exit codes: 0 clean, 1 something is left over, including a read-only worker after which the repo's
HEAD, branch, stash count or clean state differ from what spawn recorded.
Pane ids are always explicit, because the inherited current-pane variable can be stale.
"""
import argparse
import contextlib
import functools
import io
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script's folder out
from check_ownership import load_ledger

NAME = re.compile(r"[a-z][a-z0-9_-]{0,31}\Z")
RESERVED = {"docs", "swarm"}  # <repo>.docs is the docs home, <repo>.swarm holds run dirs
MAX_LIVE = 5
BASE_PORT, PORT_STEP = 4100, 10  # a step, because some dev servers move to the next free port when theirs is taken
READONLY_PORTS = 500  # above the base, so a packet added to the ledger later cannot get a read-only worker's port
DONE = re.compile(r"^STATUS: DONE\s*$", re.M)
STALLED = re.compile(r"^STALLED:.*$", re.M)
READY_POLLS = 30  # 1 s apart
TRUST = "Yes, I trust this folder"  # Claude Code 2.1.332; the dialog starts on "No, exit"
ADD_DIR = "Yes, add it"  # Claude Code 2.1.337, asked for --add-dir; starts on "No, start without it"
ADD_DIR_NO = "No, start without it"
CLOSING = re.compile(r"Closes\s+in\s+\d+\s*s\b")  # a startup notice that closes by itself; a narrow pane can wrap it
CLOSING_POLLS = 60
STOP_TASKS = "Exit and stop tasks"  # Claude's "Background work is running" dialog on /exit
# omp 19.4.4 approval prompt (Approve / Deny) and generic dialog footers; not checked against a live screen
OMP_ASKS = re.compile(r"^\s*(?:❯\s*)?Approve\b[\s\S]*?^\s*(?:❯\s*)?Deny\b|(?i:enter to (?:confirm|select|continue)|esc to (?:cancel|skip))", re.M)
# agy 1.5.28 permission prompt, seen live; matched on its numbered choices so quoted text in a transcript does not count
AGY_PERMISSION = re.compile(r"^[\s>❯│]*1\.\s*Yes, allow\b[\s\S]*?^[\s>❯│]*\d\.\s*No, deny\b", re.M)
# trust question (matched live) and other choices (strings in the binary, not seen live) and generic dialog footers
AGY_ASKS = re.compile(r"(?i:do you trust|yes, (?:i trust|proceed|approve|elevate|grant)|enter to (?:confirm|select|continue)|esc to (?:cancel|reject|skip))|" + AGY_PERMISSION.pattern, re.M)
CHOICE = re.compile(r"❯\s*(?:\d+\.\s*)?(?:Yes|No)\b")


def pointer_on(option):
    return re.compile(r"❯\s*(?:\d+\.\s*)?" + re.escape(option))


RULE = re.compile(r"\s*╭?───")
# a selection pointer on a choice, a dialog footer or an approval question; a bare "❯ text" can be a shell prompt
ASKS = re.compile(r"❯\s*(?:\d+\.|(?:Yes|No)\b)|enter to (?:confirm|select)|esc to (?:cancel|reject)|do you want|would you like", re.I)
SELECTS = re.compile(r"❯\s*(?:\d+\.|(?:Yes|No)\b)|enter to (?:confirm|select)|esc to (?:cancel|reject)", re.I)


def sh(argv):
    r = subprocess.run(argv, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


class Fail(Exception):
    code = 1


class NotReady(Fail):
    code = 15


class NotSetUp(Fail):
    code = 16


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


def worktree_path(run, repo, name):
    root = main_root(run, repo)
    return root.parent / f"{root.name}.{name}"


def worktree(run, repo, name, base):
    path = worktree_path(run, repo, name)
    if path.exists():  # resume or respawn: reuse only the worktree that is on this packet's branch
        rc, out, _ = run(["git", "-C", str(path), "rev-parse", "--abbrev-ref", "HEAD"])
        if rc or out.strip() != name:
            raise Fail(f"{path} exists and is not a worktree on branch {name}")
        return path
    must(run, ["git", "-C", str(repo), "worktree", "add", str(path), "-b", name, base])
    return path


def port_for(state, ledger, name):
    """A packet's port follows its place in the ledger, so the brief can state it before spawn."""
    base, packets = ledger.get("base_port", BASE_PORT), list(ledger["packets"])
    if name in packets:
        return base + PORT_STEP * packets.index(name)
    ports = state.setdefault("ports", {})
    return ports.setdefault(name, base + READONLY_PORTS + PORT_STEP * len(ports))


def port_in_use(port):
    for family, host in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        with contextlib.suppress(OSError), socket.socket(family, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            if s.connect_ex((host, port)) == 0:
                return True
    return False


def set_up(run, path, command, port):
    rc, out, err = run(["sh", "-c", 'cd "$1" && export PORT="$2" && eval "$3" </dev/null', "setup", str(path), str(port), command])
    if rc:
        tail = "\n".join((out + err).strip().splitlines()[-20:])
        raise NotSetUp(f"setup failed in {path} (exit {rc}): {command}\n{tail}")


def repo_state(run, repo):
    git = lambda *args: must(run, ["git", "-C", str(repo), *args]).strip()
    return {"HEAD": git("rev-parse", "HEAD"), "branch": git("rev-parse", "--abbrev-ref", "HEAD"), "stash count": len(git("stash", "list").splitlines())}


def repo_changes(run, repo, before):
    now = repo_state(run, repo)
    changed = [f"{key} was {before[key]}, now {now[key]}" for key in before if now[key] != before[key]]
    dirty = must(run, ["git", "-C", str(repo), "status", "--porcelain"]).strip()
    return changed + ([f"uncommitted: {', '.join(dirty.splitlines()[:5])}"] if dirty else [])


def omp_overlay(rundir, readonly):
    """Write the --config overlay that stands in for --disallowedTools. JSON is valid YAML."""
    # eval is denied because it can spawn a shell that bash.patterns never sees
    deny = ["task", "eval"] + (["edit", "ast_edit", "write"] if readonly else [])
    commands = ["herdr", "herdr *", "git push", "git push *", "git * push", "git * push *"]
    path = rundir / ("omp-readonly.yml" if readonly else "omp-worker.yml")
    path.write_text(json.dumps({"tools": {"approval": {t: "deny" for t in deny}},
                                "bash": {"patterns": [{"match": c, "approval": "deny"} for c in commands]}}, indent=2) + "\n")
    return path


def agent_args(kind, model, rundir, readonly):
    if kind == "agy":
        # no prompts for writer or read-only (plan mode asked before writing the status file); deny rules stay
        settings = {"permissions": {"deny": ["command(herdr)", "command(git push)"]}}
        return ["--model", model, "--mode", "accept-edits", "--dangerously-skip-permissions", "--sandbox", "--settings", json.dumps(settings), "--add-dir", str(rundir)]
    if kind == "omp":
        return ["--model", model, "--approval-mode", "yolo", "--config", str(omp_overlay(rundir, readonly)), "--add-dir", str(rundir)]
    if kind == "codex":
        return ["--sandbox", "workspace-write", "--add-dir", str(rundir), "--model", model]
    deny = ["Agent", "Workflow", "Bash(herdr:*)", "Bash(git push:*)"] + (["Edit", "NotebookEdit"] if readonly else [])
    return ["--model", model, "--permission-mode", "auto", "--disallowedTools", *deny, "--add-dir", str(rundir)]


def first_prompt(rundir, name, cwd, readonly, kind="claude", port=None):
    brief, status = rundir / "briefs" / f"{name}.md", rundir / "status" / f"{name}.md"
    writes = f"{status}" if readonly else f"files your brief lists under May write inside {cwd}, commits on your branch there, and {status}"
    return (
        # swarm.md section 4 requires the next two strings verbatim
        "You are a Depth 1 Teammate. You may spawn in-process subagents (Depth 2) but cannot spawn further teammates. "
        "Require plan approval before making changes. Report stalls and failures to the lead. "
        f"This run overrides that: you are a leaf (no subagents), and the user already approved the plan, so do not stop to ask before these writes: {writes}. "
        f"Read {brief} and execute it. Your name is {name}. Report only through {status} until it ends with STATUS: DONE."
        + (f" Your port is {port} (also in $PORT), up to {port + PORT_STEP - 1} if you need more. Use no other port." if port else "")
        + (" Your write tool is denied: write that file with bash." if readonly and kind == "omp" else "")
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
        if "agent_not_ready" in err + out or "blocked during startup" in err + out:
            return  # at a startup dialog: wait_ready reads the screen and handles it
        if "agent_pane_busy" not in err + out:
            break
        sleep(1)
    raise Fail(f"agent start {name} on {pane} failed: {(err or out).strip()}")


def screen(run, pane):
    return must(run, ["herdr", "pane", "read", pane, "--source", "visible"])  # plain text, not JSON


def accept_trust_dialog(run, sleep, name, pane, text, option=TRUST):
    """Move the pointer to the accepting option and press enter only once the screen shows it there."""
    for _ in range(3):
        if pointer_on(option).search(text):
            must(run, ["herdr", "agent", "send-keys", name, "enter"])
            return
        lines = text.splitlines()
        yes = next((i for i, line in enumerate(lines) if option in line), None)
        pointer = next((i for i, line in enumerate(lines) if CHOICE.search(line)), None)
        if yes is None or pointer is None:
            break
        must(run, ["herdr", "agent", "send-keys", name, "down" if pointer < yes else "up"])
        sleep(1)
        text = screen(run, pane)
    raise NotReady(f"could not select {option!r}: answer the dialog in pane {pane}")


def is_dialog(text):
    """True for a screen that asks something instead of showing Claude's input prompt.

    The input prompt is a line starting with the pointer between the last two horizontal rules, as in herdr's
    live_prompt_box rule. The line may hold placeholder text.
    """
    lines = text.splitlines()
    rules = [i for i, line in enumerate(lines) if RULE.match(line)]
    box = lines[rules[-2] + 1:rules[-1]] if len(rules) > 1 else []
    at_prompt = any(line.lstrip(" │").startswith("❯") for line in box) and not SELECTS.search("\n".join(box))
    return not at_prompt and bool(ASKS.search(text))


def head_of(text):
    return " | ".join([line.strip() for line in text.splitlines() if line.strip()][:5])


def wait_ready(run, sleep, name, pane, cwd, accept_trust, kind="claude"):
    """Return once the worker can take a prompt. herdr can misread a dialog, so read the screen on every poll."""
    accepted, blocked, status, dialog, text = set(), 0, None, False, ""
    polls, closing, noticed = 0, 0, False
    while polls < READY_POLLS:
        try:
            status = herdr_json(run, "agent", "get", name)["agent"]["agent_status"]
        except Fail:
            if any(a.get("name") == name for a in agents(run)):
                raise
            raise NotReady(f"{name} exited before its first prompt (for example \"No, exit\"): run the same spawn again to restart it")
        text = screen(run, pane)
        dialog = False
        if CLOSING.search(text) and closing < CLOSING_POLLS:  # never answered; does not use up READY_POLLS
            closing, noticed = closing + 1, True
            sleep(1)
            continue
        polls += 1
        option = None if kind == "agy" else TRUST if TRUST in text else ADD_DIR if kind == "claude" and ADD_DIR in text and ADD_DIR_NO in text else None
        if option:
            if not accept_trust:
                what = f"trust dialog for {cwd}" if option == TRUST else "add-directory trust dialog for the run dir"
                raise NotReady(f"{what}: rerun with --accept-trust or accept it in pane {pane}")
            if option not in accepted:
                accept_trust_dialog(run, sleep, name, pane, text, option)
                accepted.add(option)
                blocked = 0
        else:
            # codex draws its prompt differently
            asks = {"omp": OMP_ASKS, "agy": AGY_ASKS}.get(kind)
            dialog = is_dialog(text) if kind == "claude" else bool(asks and asks.search(text))
            if status == "blocked":
                blocked += 1
                if not (accepted or noticed) or blocked >= 3:  # right after a dialog closes, the status can lag the screen
                    raise NotReady(f"{name} is blocked before its first prompt: read pane {pane}. Screen: {head_of(text)}")
            elif status in ("idle", "done") and not dialog:
                return
        sleep(1)
    if dialog:  # only the two trust dialogs are ever answered here
        raise NotReady(f"{name} is at a startup dialog: answer it in pane {pane}, then rerun spawn. Screen: {head_of(text)}")
    raise NotReady(f"{name} not ready after {READY_POLLS} polls (status {status}): read pane {pane}")


def spawn(rundir, own, repo, names, readonly, kind="claude", model=None, base="HEAD", accept_trust=False, run=sh, sleep=time.sleep, ledger=None, in_use=port_in_use):
    if not model:
        raise Fail("no model: pass --model with the plan's worker_model (review_model for the reviewer); there is no default")
    for n in names:
        if not NAME.match(n) or n in RESERVED:
            raise Fail(f"bad name {n!r}: use [a-z][a-z0-9_-], at most 32, and not {sorted(RESERVED)}")
        if not (rundir / "briefs" / f"{n}.md").is_file():
            raise Fail(f"missing brief {rundir / 'briefs' / (n + '.md')}")
        if not readonly and n not in (ledger or {"packets": {}})["packets"]:
            raise Fail(f"{n} is not in the plan's ownership ledger: pass --plan, and add the packet there first")
    state = load(rundir)
    live = panes(run)
    if own not in live:
        raise Fail(f"pane {own} is not in this workspace")
    state["own_pane"] = own
    state["before"] = state["before"] or sorted(live)
    (rundir / "status").mkdir(parents=True, exist_ok=True)
    for name in names:
        listed = agents(run)
        running = {a.get("name") for a in listed}
        w = state["workers"].get(name)
        # a worker an earlier spawn started but never prompted is continued, not started again
        if w and w.get("prompted") is False and any(a.get("name") == name and a.get("pane_id") == w["pane"] for a in listed):
            pane, cwd, is_readonly = w["pane"], Path(w["cwd"]), w["readonly"]
        else:
            if name in running:
                raise Fail(f"an agent named {name} is already running")
            if sum(1 for n in state["workers"] if n in running) >= MAX_LIVE:
                raise Fail(f"{MAX_LIVE} workers are already running; tear down finished workers first")
            port = port_for(state, ledger or {"packets": {}}, name)
            if in_use(port):
                raise NotSetUp(f"port {port} for {name} is in use: stop what listens there, or change base_port in the plan")
            if readonly:
                cwd = Path(repo).resolve()
            else:
                command, passed = ledger["packets"][name].get("setup"), state.setdefault("setup", {})
                if not worktree_path(run, repo, name).exists():
                    passed.pop(name, None)
                cwd = worktree(run, repo, name, base)
                if command and passed.get(name) != command:
                    set_up(run, cwd, command, port)
                    passed[name] = command
                    save(rundir, state)
            is_readonly = readonly
            before = None
            if readonly:  # a worker that died ungated keeps its record, so a respawn cannot hide its changes
                before = (w if w and "repo_changes" not in w and "repo_before" in w else {}).get("repo_before") or repo_state(run, cwd)
            status = rundir / "status" / f"{name}.md"
            if status.exists():  # keep the partial report of an earlier attempt, but do not read it as current
                status.replace(status.with_suffix(".prev.md"))
            live = panes(run)
            target, direction = split_target(own, [p for p in state["panes"] if p in live])
            pane = herdr_json(run, "pane", "split", target, "--direction", direction, "--cwd", str(cwd), "--env", f"PORT={port}", "--no-focus")["pane"]["pane_id"]
            state["panes"].append(pane)
            w = state["workers"][name] = {"pane": pane, "cwd": str(cwd), "kind": kind, "readonly": readonly, "branch": None if readonly else name, "port": port, "prompted": False}
            if before:
                w["repo_before"] = before
            save(rundir, state)  # before the start, so a failed start still leaves a pane teardown knows about
            start_agent(run, sleep, name, kind, pane, agent_args(kind, model, rundir, readonly))
        wait_ready(run, sleep, name, pane, cwd, accept_trust, w["kind"])
        rc, out, err = run(["herdr", "agent", "prompt", name, first_prompt(rundir, name, cwd, is_readonly, w["kind"], w.get("port")), "--wait", "--until", "working", "--until", "blocked", "--timeout", "30000"])
        w["prompted"] = True  # also when unconfirmed: a resend could run the work twice
        save(rundir, state)
        note = "prompted" if not rc else f"PROMPT UNCONFIRMED, read the pane before resending: {(err or out).strip()}"
        print(f"{name} pane={pane} cwd={cwd} {note}")


def watch(rundir, names=None, timeout=2700, interval=30, idle_polls=6, run=sh, sleep=time.sleep, clock=time.monotonic):
    state = load(rundir)
    names = names or [n for n, w in state["workers"].items() if not w.get("closed")]
    if not names:
        raise Fail("no workers to watch")
    end, idle, gone, done = clock() + timeout, {}, {}, set()
    while True:
        texts = {n: (p.read_text() if (p := rundir / "status" / f"{n}.md").exists() else "") for n in names}
        for n in names:
            if n not in done and DONE.search(texts[n]):
                done.add(n)
                print(f"{n}: done", flush=True)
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
            for n in pending:  # herdr reports agy's permission prompt as idle
                w = state["workers"].get(n, {})
                if w.get("kind") == "agy" and seen.get(n) in ("idle", "done"):
                    rc, text, _ = run(["herdr", "pane", "read", w["pane"], "--source", "visible"])
                    if not rc and AGY_PERMISSION.search(text):
                        seen[n] = "blocked"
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

    def gate(name, w):
        """Check once, after the agent is gone, that a read-only worker left the repo as it found it."""
        if "repo_before" in w and "repo_changes" not in w:
            w["repo_changes"] = repo_changes(run, w["cwd"], w["repo_before"])
            save(rundir, state)
        if w.get("repo_changes"):
            left.append(f"{name}: read-only gate failed, stop and report: {'; '.join(w['repo_changes'])} (all worktrees share one stash stack)")

    for name in chosen:
        w = state["workers"][name]
        if w.get("closed"):
            gate(name, w)  # reports the stored result again
            continue
        pane = w["pane"]
        listed = agents(run)
        if pane not in panes(run):  # a moved pane gets a new id, so it may still be open elsewhere
            if any(a.get("name") == name for a in listed):
                left.append(f"{name}: pane {pane} is not in this workspace but the agent still runs, not closed")
            else:
                gate(name, w)
                left.append(f"{name}: left over, maybe moved: {pane}")
            continue
        agent = next((a for a in listed if a.get("pane_id") == pane), None)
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
            confirmed = False
            for _ in range(15):
                sleep(1)
                if not any(a.get("name") == name for a in agents(run)):
                    break
                if w["kind"] == "claude" and not confirmed:
                    rc, text, _ = run(["herdr", "pane", "read", pane, "--source", "visible"])
                    if not rc and "Background work is running" in text and pointer_on(STOP_TASKS).search(text):
                        run(["herdr", "agent", "send-keys", name, "enter"])
                        confirmed = True
            else:
                if not force:
                    left.append(f"{name}: did not exit, pane {pane} kept")
                    continue
        gate(name, w)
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
    for name in chosen:
        w = state["workers"][name]
        if w["branch"] and Path(w["cwd"]).exists():
            print(f"worktree left: {w['cwd']} (branch {w['branch']}); remove it after the merge")
    print("\n".join(left) or "teardown clean")
    return 1 if left else 0


TRUST_ON_NO = "Accessing workspace:\n \u276f No, exit\n   Yes, I trust this folder\n Enter to confirm\n"
TRUST_ON_YES = "Accessing workspace:\n   No, exit\n \u276f Yes, I trust this folder\n Enter to confirm\n"
ADD_ON_NO = "Adding a new directory\n \u276f No, start without it\n   Yes, add it\n Enter to confirm\n"
ADD_ON_YES = "Adding a new directory\n   No, start without it\n \u276f Yes, add it\n Enter to confirm\n"
# the live autocompact notice (the "..." stands for text that was cut from the report)
NOTICE = "Autocompact now defaults to 400k tokens ...\n \u276f Apply (all models)\n   Apply (Sonnet 5.5 only)\n   Keep 1M\n Enter to confirm \u00b7 Esc to close \u00b7 Closes in 17s\n"
EXIT_DIALOG = "Background work is running\n \u276f 1. Exit and stop tasks\n   2. Stay\n"
OMP_APPROVAL = "Allow tool: bash\n Approve\n Deny\n"


MCP_DIALOG = "New MCP server found in .mcp.json: db\n \u276f 1. Use this MCP server\n   2. Continue without it\n Enter to confirm \u00b7 Esc to cancel\n"
PROMPT_BOX = "\u276f claude\n" + "\u2500" * 20 + "\n\u276f Try \"how do I log an error?\"\n" + "\u2500" * 20 + "\n  ? for shortcuts\n"
# built from the binary's strings, not captured from a live screen
AGY_TRUST = "Do you trust the contents of this project?\n > Yes, I trust this folder\n   No, exit\n"
# the live permission prompt
AGY_PROMPT = "Allow creation of this file?\n > 1. Yes, allow creation\n   2. No, deny creation\n"


class FakeHerdr:
    """Stands in for herdr in the self-test; git commands run for real."""

    def __init__(self, cwd):
        self.panes = {"w1:p1": {"pane_id": "w1:p1", "cwd": cwd}}
        self.agents, self.calls, self.busy, self.n = {}, [], 0, 1
        self.startup, self.screens = None, {}  # startup: None, "trust", "adddir", "both", "blocked", "mcp", "notice", "omp", "agy" or "exited"
        self.not_ready, self.notice_reads = False, 0
        self.exit_screen = None  # shown on /exit instead of exiting
        self.status = "idle"  # what herdr reports for a started agent that is not blocked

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
        if verb == ("pane", "read"):
            if self.screens.get(argv[3]) == NOTICE:
                self.notice_reads -= 1
                if self.notice_reads < 0:
                    self.screens[argv[3]] = PROMPT_BOX
                    for a in self.agents.values():
                        if a["pane_id"] == argv[3]:
                            a["agent_status"] = "idle"
            return 0, self.screens.get(argv[3], "> \n"), ""
        if verb == ("agent", "get"):
            if argv[3] not in self.agents:
                return 1, "", '{"error":{"code":"agent_not_found"}}'
            return ok({"agent": self.agents[argv[3]]})
        if verb == ("agent", "send-keys"):
            agent, key = self.agents[argv[3]], argv[4]
            text = self.screens[agent["pane_id"]]
            if text == EXIT_DIALOG and key == "enter":
                del self.agents[argv[3]]
                return ok({})
            if key == "down":
                self.screens[agent["pane_id"]] = ADD_ON_YES if text == ADD_ON_NO else TRUST_ON_YES
            elif key == "enter" and text == TRUST_ON_YES and agent.pop("then_add", False):
                self.screens[agent["pane_id"]] = ADD_ON_NO
            elif key == "enter" and text in (TRUST_ON_YES, ADD_ON_YES):
                self.screens[agent["pane_id"]], agent["agent_status"] = "> \n", "idle"
            elif key == "enter":
                del self.agents[argv[3]]  # "No, exit"
            return ok({})
        if verb == ("agent", "list"):
            return ok({"agents": list(self.agents.values())})
        if verb == ("agent", "start"):
            if self.busy:
                self.busy -= 1
                return 1, "", '{"error":{"code":"agent_pane_busy"}}'
            pane = argv[argv.index("--pane") + 1]
            if self.startup == "exited":
                return ok({})
            self.agents[argv[3]] = {"name": argv[3], "pane_id": pane, "agent_status": "blocked" if self.startup in ("blocked", "notice") or self.not_ready else self.status, "then_add": self.startup == "both"}
            # herdr has no rule for the trust dialog, so it can read as idle
            self.screens[pane] = {"trust": TRUST_ON_NO, "blocked": "Do you want to proceed?\n", "mcp": MCP_DIALOG, "adddir": ADD_ON_NO, "both": TRUST_ON_NO, "notice": NOTICE, "omp": OMP_APPROVAL, "agy": AGY_TRUST, None: PROMPT_BOX}[self.startup]
            if self.not_ready:
                return 1, "", '{"error":{"code":"agent_not_ready","message":"blocked during startup"}}'
            return ok({})
        if verb == ("agent", "prompt"):
            if argv[4] == "/exit" and self.exit_screen:
                self.screens[self.agents[argv[3]]["pane_id"]] = self.exit_screen
            elif argv[4] == "/exit":
                del self.agents[argv[3]]
            return ok({})
        return 2, "", "unknown"


# self-test: spawn with a model, a ledger and free ports
spawn_m = functools.partial(lambda *a, **kw: spawn(*a, **kw), model="m", ledger={"packets": {"api": {}, "web": {}, "agy": {}}}, in_use=lambda port: False)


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
                spawn_m(rundir, "w1:p1", repo, [bad], False, run=fake, sleep=nosleep)
                raise AssertionError(bad)
            except Fail:
                pass
        try:
            spawn(rundir, "w1:p1", repo, ["api"], False, run=fake, sleep=nosleep)
            raise AssertionError("no model")
        except Fail as e:
            assert "--model" in str(e) and not fake.calls
        fake.busy = 2
        spawn_m(rundir, "w1:p1", repo, ["api", "web"], False, model="sonnet", run=fake, sleep=nosleep)
        spawn_m(rundir, "w1:p1", repo, ["review"], True, model="opus", run=fake, sleep=nosleep)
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
        events, late = io.StringIO(), rundir / "status" / "web.md"
        late.write_text("working\n")
        with contextlib.redirect_stdout(events):
            assert watch(rundir, names, run=fake, sleep=lambda s: late.write_text("STATUS: DONE\n"), clock=lambda: 0) == (0, "ALL DONE 3/3")
        assert events.getvalue().splitlines() == ["api: done", "review: done", "web: done"], events.getvalue()
        assert teardown(rundir, run=fake, sleep=nosleep) == 0
        assert set(fake.panes) == {"w1:p1"} and not fake.agents

        # a respawn reuses the worktree and keeps the old report aside
        spawn_m(rundir, "w1:p1", repo, ["api"], False, run=fake, sleep=nosleep)
        assert (rundir / "status" / "api.prev.md").exists() and not (rundir / "status" / "api.md").exists()

        # the wave cap counts live agents, and teardown frees a slot
        wave = ["w2", "w3", "w4", "w5", "w6"]
        for n in wave:
            (rundir / "briefs" / f"{n}.md").write_text("x\n")
        spawn_m(rundir, "w1:p1", repo, wave[:4], True, run=fake, sleep=nosleep)
        try:
            spawn_m(rundir, "w1:p1", repo, ["w6"], True, run=fake, sleep=nosleep)
            raise AssertionError("cap")
        except Fail:
            pass
        (rundir / "status" / "w2.md").write_text("STATUS: DONE\n")
        assert teardown(rundir, ["w2"], run=fake, sleep=nosleep) == 0
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            teardown(rundir, ["w2"], run=fake, sleep=nosleep)
        assert "worktree left" not in out.getvalue(), out.getvalue()
        with contextlib.redirect_stdout(out):
            teardown(rundir, ["api"], run=fake, sleep=nosleep, force=True)
        assert "repo.api" in out.getvalue() and "repo.web" not in out.getvalue(), out.getvalue()
        spawn_m(rundir, "w1:p1", repo, ["w6"], True, run=fake, sleep=nosleep)

        # a respawn after a dead agent leaves a pane that teardown reports
        old = load(rundir)["workers"]["w6"]["pane"]
        del fake.agents["w6"]
        spawn_m(rundir, "w1:p1", repo, ["w6"], True, run=fake, sleep=nosleep)
        assert teardown(rundir, force=True, run=fake, sleep=nosleep) == 1
        assert set(fake.panes) == {"w1:p1", old}, fake.panes
        setup_test(repo, Path(t).resolve() / "repo.swarm4", nosleep)
        startup_test(repo, Path(t).resolve() / "repo.swarm3", nosleep)
        readiness_test(repo, Path(t).resolve() / "repo.swarm2", nosleep)
    print("self-test ok")


def setup_test(repo, rundir, nosleep):
    """Setup command and ports: pass, fail, rerun, skip on respawn, busy port, packet not in the plan."""
    (rundir / "briefs").mkdir(parents=True)
    for n in ("one", "two", "bare", "ghost", "look", "look2"):
        (rundir / "briefs" / f"{n}.md").write_text("x\n")
    fake = FakeHerdr(str(repo))
    count = 'echo "$PORT" >> setup.log'
    plan = rundir / "plan.md"
    plan.write_text("```json ownership\n" + json.dumps({"base_port": 5000, "packets": {
        "one": {"may_write": [], "setup": count}, "two": {"may_write": [], "setup": "echo broken lockfile >&2; exit 3"}, "bare": {"may_write": []}}}) + "\n```\n")
    ledger = load_ledger(plan)

    def go(name, readonly=False, **kw):
        fake.agents.clear()
        spawn_m(rundir, "w1:p1", repo, [name], readonly, run=fake, sleep=nosleep, **{"ledger": ledger, **kw})

    def refused(name, kind, needle, **kw):
        before = len(fake.panes)
        try:
            go(name, **kw)
            raise AssertionError(name)
        except Fail as e:
            assert type(e) is kind and needle in str(e), e
        assert len(fake.panes) == before and not fake.agents, "no pane and no worker"

    def pane_port(name):
        cwd = load(rundir)["workers"][name]["cwd"]
        return [c[c.index("--env") + 1] for c in fake.calls if c[1:3] == ["pane", "split"] and c[c.index("--cwd") + 1] == cwd][-1]

    log = repo.parent / "repo.one" / "setup.log"
    go("one")
    assert log.read_text() == "5000\n" and pane_port("one") == "PORT=5000"
    prompt = [c for c in fake.calls if c[1:4] == ["agent", "prompt", "one"]][0][4]
    assert "Your port is 5000 (also in $PORT), up to 5009" in prompt, prompt
    go("one")
    assert log.read_text() == "5000\n", "a respawn skips setup that passed"
    must(sh, ["git", "-C", str(repo), "worktree", "remove", "--force", str(log.parent)])
    must(sh, ["git", "-C", str(repo), "branch", "-D", "one"])
    go("one")
    assert log.read_text() == "5000\n", "a new worktree is set up again"

    refused("two", NotSetUp, "(exit 3)")
    refused("two", NotSetUp, "broken lockfile")  # a rerun tries again
    ledger["packets"]["two"]["setup"] = count
    go("two")
    assert (repo.parent / "repo.two" / "setup.log").read_text() == "5010\n"

    refused("bare", NotSetUp, "port 5020 for bare is in use", in_use=lambda port: port == 5020)
    go("bare")
    assert pane_port("bare") == "PORT=5020" and not (repo.parent / "repo.bare" / "setup.log").exists()
    refused("ghost", Fail, "not in the plan's ownership ledger")
    refused("one", Fail, "pass --plan", ledger=None)

    for name, port in (("look", 5500), ("look2", 5510), ("look", 5500)):
        go(name, readonly=True)
        assert load(rundir)["workers"][name]["port"] == port and pane_port(name) == f"PORT={port}", name
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.listen()
        port = s.getsockname()[1]
        assert port_in_use(port)
    assert not port_in_use(port)


def startup_test(repo, rundir, nosleep):
    """omp and agy kinds, add-directory dialog, self-closing notice and a start that herdr reports as not ready."""
    (rundir / "briefs").mkdir(parents=True)
    names = ("add", "both", "note", "stays", "late", "omp", "ompro", "ompask", "agy", "agyro", "agyask")
    for n in names:
        (rundir / "briefs" / f"{n}.md").write_text("x\n")
    fake = FakeHerdr(str(repo))

    def go(name, **kw):
        fake.agents.clear()  # free wave slots
        spawn_m(rundir, "w1:p1", repo, [name], True, run=fake, sleep=nosleep, **kw)

    def sent(verb, name):
        return [c for c in fake.calls if c[1:4] == ["agent", verb, name]]

    def refused(name, needle, **kw):
        try:
            go(name, **kw)
            raise AssertionError(name)
        except NotReady as e:
            assert needle in str(e), e
        assert not sent("prompt", name) and not sent("send-keys", name)

    fake.startup = "adddir"
    refused("add", "add-directory trust dialog")
    spawn_m(rundir, "w1:p1", repo, ["add"], True, accept_trust=True, run=fake, sleep=nosleep)
    assert [c[4] for c in sent("send-keys", "add")] == ["down", "enter"] and sent("prompt", "add")
    fake.startup = "both"
    go("both", accept_trust=True)
    assert [c[4] for c in sent("send-keys", "both")] == ["down", "enter"] * 2 and sent("prompt", "both")

    fake.startup, fake.notice_reads = "notice", CLOSING_POLLS - 1
    go("note")
    assert sent("prompt", "note") and not sent("send-keys", "note")
    fake.notice_reads = 1000
    refused("stays", "is blocked before its first prompt")
    assert CLOSING.search("Esc to close \u00b7 Closes\n in 17s") and CLOSING.search("Closes in\n17s")

    fake.startup, fake.not_ready = "both", True
    go("late", accept_trust=True)
    assert sent("prompt", "late")
    fake.not_ready = False

    fake.startup = None
    go("omp", kind="omp")
    go("ompro", kind="omp", model="opus")
    for name, model in (("omp", "m"), ("ompro", "opus")):
        argv = sent("start", name)[0]
        assert argv[argv.index("--kind") + 1] == "omp" and argv[argv.index("--model") + 1] == model
        assert argv[argv.index("--approval-mode") + 1] == "yolo" and argv[argv.index("--add-dir") + 1] == str(rundir)
        assert "--disallowedTools" not in argv and sent("prompt", name)
        assert "write that file with bash" in sent("prompt", name)[0][4]
    ro, rw = (json.loads(omp_overlay(rundir, r).read_text()) for r in (True, False))
    assert ro["tools"]["approval"] == {t: "deny" for t in ("task", "eval", "edit", "ast_edit", "write")}
    assert rw["tools"]["approval"] == {t: "deny" for t in ("task", "eval")}
    matches = [p["match"] for p in rw["bash"]["patterns"]]
    assert "herdr *" in matches and "git push *" in matches
    assert OMP_ASKS.search(OMP_APPROVAL) and not OMP_ASKS.search("New: approve or deny tool calls\n> \n")
    fake.startup = "omp"
    refused("ompask", "startup dialog", kind="omp", accept_trust=True)

    fake.startup = None
    go("agyro", kind="agy")
    fake.agents.clear()
    spawn_m(rundir, "w1:p1", repo, ["agy"], False, kind="agy", run=fake, sleep=nosleep)
    for name in ("agyro", "agy"):
        argv = sent("start", name)[0]
        assert argv[argv.index("--kind") + 1] == "agy" and argv[argv.index("--model") + 1] == "m"
        assert argv[argv.index("--mode") + 1] == "accept-edits" and argv[argv.index("--add-dir") + 1] == str(rundir)
        assert "--sandbox" in argv and "--dangerously-skip-permissions" in argv and sent("prompt", name)
        settings = json.loads(argv[argv.index("--settings") + 1])
        assert settings == {"permissions": {"deny": ["command(herdr)", "command(git push)"]}}
    # herdr says idle at the permission prompt: watch must report blocked
    assert AGY_ASKS.search(AGY_PROMPT) and not AGY_PERMISSION.search('the screen said "1. Yes, allow creation / 2. No, deny creation"\n')
    fake.screens[fake.agents["agy"]["pane_id"]] = AGY_PROMPT
    assert watch(rundir, ["agy"], run=fake, sleep=nosleep) == (11, "BLOCKED agy")
    fake.startup = "agy"
    refused("agyask", "startup dialog", kind="agy", accept_trust=True)


def readiness_test(repo, rundir, nosleep):
    """Idle path, trust dialog with and without the flag, other blocked, and a moved pane."""
    (rundir / "briefs").mkdir(parents=True)
    for n in ("ok", "yes", "no", "stuck", "unk", "busy", "mcp", "quit"):
        (rundir / "briefs" / f"{n}.md").write_text("x\n")
    fake = FakeHerdr(str(repo))

    def go(name, **kw):
        spawn_m(rundir, "w1:p1", repo, [name], True, run=fake, sleep=nosleep, **kw)

    def calls(verb, name):
        return [c for c in fake.calls if c[1:4] == ["agent", verb, name]]

    def not_ready(name, needle, **kw):
        try:
            go(name, **kw)
            raise AssertionError(name)
        except NotReady as e:
            assert needle in str(e), e
        assert not calls("prompt", name) and not calls("send-keys", name)

    go("ok")
    assert calls("prompt", "ok") and not calls("send-keys", "ok")

    fake.startup = "trust"
    go("yes", accept_trust=True)
    assert [c[4] for c in calls("send-keys", "yes")] == ["down", "enter"] and calls("prompt", "yes")

    not_ready("no", "rerun with --accept-trust or accept it in pane")
    splits = len(fake.panes)
    go("no", accept_trust=True)  # the rerun continues the same pane
    assert len(fake.panes) == splits and len(calls("start", "no")) == 1 and calls("prompt", "no")
    assert load(rundir)["workers"]["no"]["prompted"]

    fake.startup = "blocked"
    not_ready("stuck", "is blocked before its first prompt")

    for n in ("yes", "no", "stuck"):  # free wave slots
        del fake.agents[n]

    # the screen is read whatever status herdr reports
    fake.startup, fake.status = "trust", "unknown"
    go("unk", accept_trust=True)
    assert [c[4] for c in calls("send-keys", "unk")] == ["down", "enter"] and calls("prompt", "unk")
    fake.status = "working"
    not_ready("busy", "rerun with --accept-trust")

    # any other dialog is not ready, and --accept-trust does not answer it
    fake.startup, fake.status = "mcp", "idle"
    not_ready("mcp", "New MCP server found")
    not_ready("mcp", "New MCP server found", accept_trust=True)
    assert not is_dialog(PROMPT_BOX) and not is_dialog("\u276f claude\n") and is_dialog(MCP_DIALOG)

    fake.startup = "exited"
    not_ready("quit", "exited before its first prompt")
    fake.startup = None

    pane = load(rundir)["workers"]["ok"]["pane"]
    del fake.panes[pane]
    fake.agents["ok"]["pane_id"] = "w2:p1"
    assert teardown(rundir, ["ok"], run=fake, sleep=nosleep) == 1
    assert "ok" in fake.agents and not load(rundir)["workers"]["ok"].get("closed")

    del fake.agents["ok"]  # moved, then the agent exited
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert teardown(rundir, ["ok"], run=fake, sleep=nosleep) == 1
    assert f"ok: left over, maybe moved: {pane}" in out.getvalue() and "ok: closed" not in out.getvalue()
    assert not load(rundir)["workers"]["ok"].get("closed")

    # /exit with background work: Enter only while the pointer is on "Exit and stop tasks"
    held = dict(fake.agents)
    for n, screen_text, code, keys in (("bg", EXIT_DIALOG, 0, ["enter"]), ("bgno", "Background work is running\n   1. Exit and stop tasks\n \u276f 2. Stay\n", 1, [])):
        (rundir / "briefs" / f"{n}.md").write_text("x\n")
        fake.agents.clear()
        go(n)
        fake.exit_screen = screen_text
        with contextlib.redirect_stdout(io.StringIO()):
            assert teardown(rundir, [n], run=fake, sleep=nosleep) == code, n
        assert [c[4] for c in calls("send-keys", n)] == keys, n
        fake.exit_screen = None
    fake.agents = held

    # read-only gate; keep this last, it moves the temp repo's HEAD and branch
    def down(name):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = teardown(rundir, [name], run=fake, sleep=nosleep)
        return code, out.getvalue()

    def git(*args):
        must(sh, ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args])

    assert down("yes")[0] == 0
    git("commit", "-q", "--allow-empty", "-m", "worker commit")
    git("switch", "-q", "-c", "elsewhere")
    (repo / "stray").write_text("x\n")
    git("stash", "push", "-q", "-u")
    (repo / "dirty").write_text("x\n")
    code, text = down("no")
    assert code == 1 and all(k in text for k in ("HEAD was", "branch was", "stash count was 0, now 1", "dirty")), text
    (repo / "dirty").unlink()
    assert down("no")[0] == 1, "the stored result is reported again"
    assert down("yes")[0] == 0, "a passed gate is not recomputed"
    go("yes")
    assert down("yes")[0] == 0, "a respawn after a gate records afresh"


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
    s.add_argument("--kind", choices=("claude", "codex", "omp", "agy"), default="claude")
    s.add_argument("--plan", help="required with --packet: the plan file with the json ownership ledger")
    s.add_argument("--model", help="required: worker_model or review_model from the plan")
    s.add_argument("--accept-trust", action="store_true", help="accept Claude's folder trust and add-directory dialogs without a human look; the folder's hooks, permissions and helpers then apply without asking")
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
        spawn(rundir, a.from_pane, a.repo, a.packet or a.readonly, bool(a.readonly), a.kind, a.model, a.base, a.accept_trust, ledger=load_ledger(a.plan) if a.plan else None)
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
        print(e, file=sys.stderr)
        sys.exit(e.code)
