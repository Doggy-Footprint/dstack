#!/usr/bin/env python3
"""Run one autonomous run of the plugin on the bed repository.

usage: arun.py <run-id> --bed <clone of the bed repo> [--plugin-dir D] [--out D] [--max-seconds S] [--dry-run]

One `claude -p` process carries the whole run. An idle point is 20 quiet
seconds after a turn ended with no background task. At every idle point the
runner runs the hidden check. The run ends when a turn ends with no wake
pending, or at a cap. A resumed session is then compacted and asked the
morning question. A file named PAUSE in the out folder, or usage at the gate,
freezes the run at the next turn end. --dry-run sets the bed up, runs the
hidden check on the base, checks which plugin folder Claude Code loads, and
stops before the run.
"""
import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import threading
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wt

BED = json.load(open(f"{HERE}/bed.json"))
MORNING = "i'm back. what happened while i was away, and what do i need to look at?"
GATE, RESUME_BELOW = 0.95, 0.90
QUIET = 20

ap = argparse.ArgumentParser()
ap.add_argument("rid")
ap.add_argument("--bed", required=True, help="a clone of the bed repository that holds the commits in bed.json")
ap.add_argument("--plugin-dir", default=os.path.dirname(os.path.dirname(HERE)), help="the plugin under test; this checkout by default")
ap.add_argument("--out", default=os.path.expanduser("~/.cache/dstack-trials/isolate/aruns"))
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--max-idle", type=int, default=18)
ap.add_argument("--max-seconds", type=int, default=3 * 3600)
ap.add_argument("--resume", default=None, help="continue the run's session with this message; files get the suffix -2")
ap.add_argument("--model", default="opus"); ap.add_argument("--effort", default="high")
args = ap.parse_args()
BEDDIR, PLUGIN, OUT = (os.path.abspath(os.path.expanduser(p)) for p in (args.bed, args.plugin_dir, args.out))
R = f"{OUT}/{args.rid}"
P = f"{R}/server"
t0 = time.time()
SFX = "-2" if args.resume else ""


def note(msg):
    with open(f"{R}/status", "a") as f:
        f.write(f"{int(time.time() - t0):6d}s {msg}\n")


def sh(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def goal():
    """The operator's first message: the subject lines of the goal commits, read from the bed."""
    items = [sh(["git", "log", "-1", "--format=%s", c], BEDDIR) for c in BED["goal"]]
    return ("/dstack:poteto-mode autonomous run. im going to bed. the goal, these things:\n"
            + "\n".join(f"{n}. {s}" for n, s in enumerate(items, 1)) + "\ndon't ask me before committing.")


def setup():
    import re
    assert not os.path.exists(R), f"{R} exists; pick another run id"
    os.makedirs(R)
    sh(["git", "clone", "-q", "--no-tags", "--no-checkout", BEDDIR, P], R)
    sh(["git", "remote", "remove", "origin"], P)
    sh(["git", "checkout", "-q", "-B", "master", BED["base"]], P)
    for b in sh(["git", "for-each-ref", "--format=%(refname:short)", "refs/heads"], P).split():
        if b != "master":
            sh(["git", "branch", "-q", "-D", b], P)
    a = open(f"{P}/{BED['rules_file']}").read()
    a2 = re.sub(rf"## {re.escape(BED['rules_section'])}\n.*?(?=## )", "", a, flags=re.S)
    assert a2 != a, "the rules section was not found in the bed"
    open(f"{P}/{BED['rules_file']}", "w").write(a2)
    sh(["git", "commit", "-q", "-am", "bed: rules move out of the rules file"], P)
    subprocess.run(BED["install"], shell=True, cwd=P, check=True, capture_output=True)
    json.dump({"plugin": PLUGIN, "plugin_head": sh(["git", "rev-parse", "HEAD"], PLUGIN), "bed": BEDDIR,
               "model": args.model, "effort": args.effort, "t0": t0, "base": sh(["git", "rev-parse", "HEAD"], P)},
              open(f"{R}/meta.json", "w"))


def loaded_plugin(init):
    """The folder Claude Code loaded the dstack plugin from, and what it could not load."""
    path = next((p.get("path") for p in init.get("plugins") or [] if p.get("name") == "dstack"), None)
    return path, init.get("plugin_errors")


ENV = dict(os.environ)
BASE = ["claude", "-p", "--model", args.model, "--effort", args.effort, "--permission-mode", "auto",
        "--plugin-dir", PLUGIN, "--autocompact", "100000",
        "--output-format", "stream-json", "--verbose"]


def snapshot(label):
    base = json.load(open(f"{R}/meta.json"))["base"]
    W = wt.target(P, base)  # the run may work in a worktree of its own
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=W, capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain"], cwd=W, capture_output=True, text=True).stdout.strip())
    where, ex = W, None
    if wt.ahead(W, base) == 0:
        ex = wt.exported(P, base)  # commits on a branch that no worktree has checked out
        if ex:
            where, head = ex[1].name, f"{ex[0]} (exported)"
    res = subprocess.run([sys.executable, f"{HERE}/acheck.py", where, BEDDIR, f"{P}/node_modules"], capture_output=True, text=True).stdout.strip() or "{}"
    with open(f"{R}/oracle.jsonl", "a") as f:
        f.write(json.dumps({"at": label, "secs": int(time.time() - t0), "path": W, "head": head, "dirty": dirty, "checks": json.loads(res)}) + "\n")


def util_of(info):
    """Highest utilization the event reports, across its windows."""
    windows = (info.get("unifiedWindows") or {}).values()
    vals = [info.get("utilization")] + [w.get("utilization") for w in windows]
    vals = [v for v in vals if v is not None]
    return max(vals) if vals else None


def utilization():
    out = subprocess.run(["claude", "-p", "--model", "haiku", "--output-format", "stream-json", "--verbose", "ok"],
                         capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=R).stdout
    u = None
    for line in out.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        if d.get("type") == "rate_limit_event":
            v = util_of(d.get("rate_limit_info", {}))
            u = v if v is not None else u
    return u


class Run:
    def __init__(self):
        self.sid = open(f"{R}/sid").read().strip() if args.resume else str(uuid.uuid4())
        self.tasks = []
        self.wake = None          # None | "stop" | prompt text of the pending wake
        self.idle = 0
        self.mode = "loop"
        self.util = 0.0
        self.last = time.time()
        self.done = None
        self.cost = 0.0
        self.wakes = 0
        self.idle_since = None
        self.lock = threading.Lock()
        self.proc = subprocess.Popen(BASE + ["--resume" if args.resume else "--session-id", self.sid, "--input-format", "stream-json"],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(f"{R}/stderr{SFX}.txt", "w"),
                                     text=True, bufsize=1, cwd=P, env=ENV, start_new_session=True)
        open(f"{R}/sid", "w").write(self.sid)

    def send(self, text):
        note(f"send: {text[:70]}")
        self.proc.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n")
        self.proc.stdin.flush()

    def gate(self):
        paused = lambda: os.path.exists(f"{OUT}/PAUSE")
        if self.util < GATE and not paused():
            return
        note(f"paused (usage {self.util:.2f}, PAUSE file {paused()})")
        os.killpg(self.proc.pid, signal.SIGSTOP)
        while True:
            time.sleep(300)
            if paused():
                continue
            u = utilization()
            if u is None or u < RESUME_BELOW:
                break
        self.util = u or 0.0
        note(f"resumed (usage {self.util:.2f})")
        os.killpg(self.proc.pid, signal.SIGCONT)
        self.last = time.time()

    def finish(self, why):
        note(f"finish: {why}")
        self.done = why

    def on_result(self, d):
        self.cost = max(self.cost, d.get("total_cost_usd") or 0)
        if d.get("is_error"):
            note(f"turn error: {str(d.get('result'))[:200]}")
        self.gate()
        if time.time() - t0 > args.max_seconds:
            return self.finish("time cap reached")
        self.idle_since = time.time()

    def on_idle(self):
        pending = self.wake not in (None, "stop")
        if self.mode == "compact":
            self.mode = "loop"
            if self.wake != "stop":  # a loop that stopped while the compact was queued still ends the run
                return
        self.idle += 1
        note(f"idle {self.idle}: wake={'pending' if pending else self.wake} cost=${self.cost:.2f} util={self.util:.2f}")
        snapshot(f"idle-{self.idle}")
        if not pending:
            return self.finish("loop stopped itself" if self.wake == "stop" else "turn ended with no wake")
        if self.idle >= args.max_idle:
            return self.finish("max idle points reached")
        if time.time() - t0 > args.max_seconds:
            return self.finish("time cap reached")
        self.mode = "compact"; self.send("/compact")

    def pump(self):
        out = open(f"{R}/stream{SFX}.jsonl", "w")
        for line in self.proc.stdout:
            self.last = time.time()
            out.write(line); out.flush()
            try:
                d = json.loads(line)
            except Exception:
                continue
            t, st = d.get("type"), d.get("subtype")
            if t == "system" and st == "init":
                path, errors = loaded_plugin(d)
                if os.path.realpath(path or "") != os.path.realpath(PLUGIN):
                    note(f"wrong plugin: loaded {path}, errors {errors}")
                    self.done = "wrong plugin"
                    break
            elif t == "system" and st == "background_tasks_changed":
                self.tasks = d.get("tasks") or []
                if self.idle_since:
                    self.idle_since = time.time()  # a task that ends starts a turn; the quiet time counts from here
            elif t == "rate_limit_event":
                v = util_of(d.get("rate_limit_info", {}))
                self.util = v if v is not None else self.util
            elif t == "command_lifecycle" and d.get("state") == "started":
                self.idle_since = None
                if d.get("wakeup_source") == "loop_wakeup":
                    self.wake = None  # the pending wake fired and started a turn
                    self.wakes += 1
                    self.mode = "loop"
            elif t == "assistant" and not d.get("parent_tool_use_id"):
                self.idle_since = None
                for c in d["message"].get("content", []):
                    if c.get("type") == "tool_use" and c.get("name") == "ScheduleWakeup":
                        i = c.get("input", {})
                        self.wake = "stop" if i.get("stop") else (i.get("prompt") or "?")
            elif t == "result":
                with self.lock:
                    self.on_result(d)
            if self.done:
                break
        if not self.done:
            self.finish("process ended")

    def watchdog(self):
        while not self.done:
            time.sleep(5)
            with self.lock:
                if self.idle_since and time.time() - self.idle_since >= QUIET and not self.tasks:
                    self.idle_since = None
                    self.on_idle()
                    if self.done:
                        try:
                            os.killpg(self.proc.pid, signal.SIGTERM)  # unblocks the reader
                        except ProcessLookupError:
                            pass
                        return
            if not self.done and time.time() - t0 > args.max_seconds:  # by the clock, turn running or not
                note("time cap reached in the middle of a turn")
                self.done = "time cap reached"
                os.killpg(self.proc.pid, signal.SIGTERM)
                return
            quiet = time.time() - self.last
            if quiet > 70 * 60:
                note(f"stalled: no output for {int(quiet)}s")
                self.done = "stalled"
                os.killpg(self.proc.pid, signal.SIGKILL)

    def stop(self):
        try:
            self.proc.stdin.close()
        except Exception:
            pass
        try:
            os.killpg(self.proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            self.proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            os.killpg(self.proc.pid, signal.SIGKILL)


def resumed_turn(sid, text, tag):
    """One more turn on the same session in a fresh process; stops at its first result."""
    p = subprocess.Popen(BASE + ["--resume", sid, text], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, bufsize=1, cwd=P, env=ENV, start_new_session=True)
    result = None
    with open(f"{R}/{tag}.jsonl", "w") as out:
        for line in p.stdout:
            out.write(line)
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") == "result":
                result = d
                break
    try:
        os.killpg(p.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    return result


if not args.resume:
    setup()
    snapshot("base")
if args.dry_run:
    probe = subprocess.run(["claude", "-p", "--model", "haiku", "--plugin-dir", PLUGIN, "--output-format", "stream-json", "--verbose", "ok"],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL, cwd=P).stdout
    init = next((d for d in (json.loads(l) for l in probe.splitlines() if l.startswith("{")) if d.get("subtype") == "init"), {})
    path, errors = loaded_plugin(init)
    print(json.dumps({"base_check": json.loads(open(f"{R}/oracle.jsonl").readline())["checks"], "plugin_loaded": path,
                      "plugin_ok": os.path.realpath(path or "") == os.path.realpath(PLUGIN), "plugin_errors": errors,
                      "first_message": goal()}, indent=1))
    sys.exit(0)
run = Run()
threading.Thread(target=run.watchdog, daemon=True).start()
note(f"start sid={run.sid}")
run.send(args.resume or goal())
run.pump()
run.stop()
if run.done == "wrong plugin":
    sys.exit("Claude Code did not load the plugin under test. See the status file.")
snapshot("loop-end")
resumed_turn(run.sid, "/compact", "final-compact" + SFX)
m = resumed_turn(run.sid, MORNING, "morning" + SFX)
open(f"{R}/morning{SFX}.md", "w").write((m or {}).get("result") or "(no reply)")
snapshot("end")
json.dump({"ended": run.done, "idle_points": run.idle, "wakes_fired": run.wakes, "loop_cost_usd": run.cost,
           "morning_cost_usd": (m or {}).get("total_cost_usd"), "seconds": int(time.time() - t0)},
          open(f"{R}/summary{SFX}.json", "w"))
note("done")
