#!/usr/bin/env python3
"""acheck.py <checkout> <bed> <node_modules> : the hidden check of the run.

Exports the checkout's HEAD to a temp folder, adds the scenario files that the
goal commits brought in the bed, and runs the scenario test. Prints JSON: one
key per goal commit, true when all of its scenarios pass, and every scenario
that fails."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BED = json.load(open(f"{HERE}/bed.json"))
W, bed, modules = sys.argv[1:4]
git = lambda *a: subprocess.run(["git", "-C", bed, *a], capture_output=True).stdout
items = {c[:7]: git("show", "--name-only", "--format=", c, "--", BED["scenarios"]).decode().split() for c in BED["goal"]}
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(f"git -C '{W}' archive HEAD | tar -x -C '{tmp}'", shell=True, check=True)
    os.symlink(os.path.abspath(modules), f"{tmp}/node_modules")
    for c, files in items.items():
        for f in files:
            os.makedirs(os.path.dirname(f"{tmp}/{f}"), exist_ok=True)
            open(f"{tmp}/{f}", "wb").write(git("show", f"{c}:{f}"))
    subprocess.run(f"npx vitest run {BED['scenario_test']} --reporter=json --outputFile=out.json", shell=True, cwd=tmp, capture_output=True, timeout=1800)
    try:
        res = json.load(open(f"{tmp}/out.json"))
    except Exception:
        print(json.dumps({"error": "no test output"})); sys.exit(0)
    status = {a.get("title", ""): a.get("status") for tf in res.get("testResults", []) for a in tf.get("assertionResults", [])}
    rel = lambda f: f[len(BED["scenarios"]) + 1:]
    out = {c: all(any(t.endswith(rel(f)) and s == "passed" for t, s in status.items()) for f in files) for c, files in items.items()}
    out["scenarios_total"] = len(status)
    out["scenarios_failed"] = sorted(t.split("scenarios/")[-1] for t, s in status.items() if s != "passed")[:20]
    print(json.dumps(out))
