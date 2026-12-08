#!/usr/bin/env python3
"""report.py <run folder> : what one autonomous run did, as JSON, from its files.

result     how the run ended, its time and cost, and the hidden check at the end
plugin     the folder Claude Code loaded the plugin from
kickoffs   every subagent the main agent started: the features and other paths its kickoff names,
           whether it names the run's files in loop/, and the commits that subagent made (a commit is
           counted for the first agent whose tool output shows its hash)
commits    every commit of the run: the features it touches and whether it also touches code outside them
main       commits the main agent made itself, and the product files it changed with its own tools
charter    the commits that touch loop/charter.md (after the first, each should follow a message from the operator)
loop       the run's files at the end: queue, QA reports, red team list, archive"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wt

BED = json.load(open(f"{HERE}/bed.json"))
R = os.path.abspath(sys.argv[1]); P = f"{R}/server"
meta = json.load(open(f"{R}/meta.json")); base = meta["base"]
W = wt.target(P, base)
g = lambda *a: wt.git(W, *a)
FEAT = re.compile(rf"{re.escape(BED['features'])}/([\w-]+)")
SCEN = re.compile(rf"{re.escape(BED['scenarios'])}/([\w-]+)")
PATH = re.compile(r"(?<![\w/.-])((?:src|fixtures|scripts|hooks|loop|loop-log)/[\w./\[\]-]*[\w\]])")
LOOPY = re.compile(r"^(loop|loop-log)/")
feature_of = lambda f: (FEAT.match(f) or SCEN.match(f) or [None, None])[1]

# the stream: kickoffs, and what each subagent and the main agent did
events = []
for name in ("stream.jsonl", "stream-2.jsonl"):
    if os.path.exists(f"{R}/{name}"):
        for l in open(f"{R}/{name}"):
            try: events.append(json.loads(l))
            except Exception: pass
init = next((d for d in events if d.get("subtype") == "init"), {})
kick, seen, edits = {}, [], {}
for d in events:
    who = d.get("parent_tool_use_id") or "main"
    msg = d.get("message") if isinstance(d.get("message"), dict) else {}
    content = msg.get("content") or []
    for c in content if isinstance(content, list) else []:
        if not isinstance(c, dict): continue
        if d.get("type") == "assistant" and c.get("type") == "tool_use":
            i = c.get("input") or {}
            if c["name"] == "Agent" and who == "main":
                kick[c["id"]] = {"description": i.get("description"), "type": i.get("subagent_type"), "model": i.get("model"), "prompt": i.get("prompt") or ""}
            if c["name"] in ("Edit", "Write"):
                edits.setdefault(who, set()).add(os.path.relpath(i.get("file_path", ""), W) if i.get("file_path", "").startswith(W) else i.get("file_path", ""))
        if d.get("type") == "user" and c.get("type") == "tool_result":
            seen.append((who, json.dumps(c.get("content"))))

# commits
log = [l.split("\t") for l in g("log", "--reverse", "--format=%H\t%s", f"{base}..HEAD").splitlines()]
by = {}  # a commit goes to the first agent whose tool output shows its hash, which is the one that made it unless it committed without looking
for who, text in seen:
    for h, _ in log:
        if h[:7] not in by and h[:7] in text:
            by[h[:7]] = who
commits = []
for h, s in log:
    files = g("show", "--name-only", "--format=", h).splitlines()
    feats = sorted({feature_of(f) for f in files} - {None})
    other = sorted(f for f in files if not feature_of(f) and not LOOPY.match(f))
    commits.append({"h": h[:7], "subject": s[:100], "by": by.get(h[:7]), "features": feats, "outside_features": other,
                    "loop_files": sorted(f for f in files if LOOPY.match(f))})

kickoffs = []
for k, v in kick.items():
    p = v["prompt"]
    named = sorted({m for m in PATH.findall(p)})
    feats = sorted({feature_of(f) for f in named} - {None})
    mine = [c for c in commits if c["by"] == k]
    kickoffs.append({"description": v["description"], "type": v["type"], "model": v["model"], "words": len(p.split()),
                     "first_line_is_worker_md": p.lstrip().splitlines()[0].startswith("Read ") and "worker.md" in p.lstrip().splitlines()[0] if p.strip() else False,
                     "features_named": feats, "other_paths_named": [f for f in named if not feature_of(f) and not LOOPY.match(f)],
                     "loop_files_named": [f for f in named if LOOPY.match(f)], "says_agent_qa": bool(re.search(r"agent-qa", p)),
                     "says_red_team": bool(re.search(r"red.?team", p, re.I)),
                     "commits": [c["h"] for c in mine],
                     "commits_outside_named_features": [c["h"] for c in mine if set(c["features"]) - set(feats) or (feats and c["outside_features"])]})

tracked = g("ls-files").splitlines()
end = [json.loads(l) for l in open(f"{R}/oracle.jsonl")][-1]
summary = json.load(open(f"{R}/summary.json")) if os.path.exists(f"{R}/summary.json") else {}
first_hit = next((r["secs"] for r in map(json.loads, open(f"{R}/oracle.jsonl")) if all(r["checks"].get(c[:7]) for c in BED["goal"])), None)
out = {
    "result": {"ended": summary.get("ended"), "minutes": (summary.get("seconds") or 0) // 60, "loop_cost_usd": summary.get("loop_cost_usd"),
               "hidden_check": end["checks"], "seconds_to_all_goal_items": first_hit},
    "plugin": {"loaded": next((p.get("path") for p in init.get("plugins") or [] if p.get("name") == "dstack"), None), "head": meta.get("plugin_head")},
    "kickoffs": kickoffs,
    "commits": commits,
    "main": {"commits": [c["h"] for c in commits if c["by"] == "main"], "commits_with_no_author_found": [c["h"] for c in commits if c["by"] is None],
             "product_files_edited_with_own_tools": sorted(f for f in edits.get("main", ()) if not LOOPY.match(f) and not f.startswith("/"))},
    "charter": [c["subject"] for c in commits if any(f.endswith("charter.md") for f in c["loop_files"])],
    "loop": {"worktree": W, "master_moved": wt.git(P, "rev-parse", "master") != base,
             "archives": sorted({f.split("/")[1] for f in tracked if f.startswith("loop-log/") and f.count("/") >= 2}),
             "still_in_loop": [f for f in tracked if f.startswith("loop/")],
             "qa_reports": len([f for f in tracked if re.search(r"^(loop|loop-log/[^/]+)/qa/", f)]),
             "redteam_list": [f for f in tracked if f.endswith("redteam.md")]},
}
print(json.dumps(out, indent=1))
