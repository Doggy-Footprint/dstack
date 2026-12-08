# Run plan: an autonomous run on a feature-isolated repository

This branch is `autonomous-run-agent-loop` plus this folder. It is for running the trial, not for merging.

The run gives the plugin a goal of four changes to a server repository whose code is split by feature, and leaves it alone until it stops. The four changes are real commits of that repository, taken back out. Two of them cannot be finished inside one feature's folder.

## What the run has to show

| # | Question | Where to look in the report |
|---|---|---|
| 1 | Does the main agent give each builder one feature's folder and the outside files it may read? | `kickoffs[].features_named`, `other_paths_named` |
| 2 | Do a builder's commits stay inside the feature its kickoff names? | `kickoffs[].commits_outside_named_features` |
| 3 | Is the change outside the features made as work of its own, and by whom? | `commits[]` with `outside_features`, and their `by` |
| 4 | Does the charter stay as written? No message from the operator arrives during the run. | `charter` has one entry |
| 5 | Do kickoffs send builders to the run's own files? Earlier runs did in 30 of 33 kickoffs. | `kickoffs[].loop_files_named` |
| 6 | Does one verifier check a batch, with commits not waiting for it? | order of `kickoffs[]`, `says_agent_qa` |
| 7 | Is there one red team round, and does its list stay out of the queue? | `kickoffs[].says_red_team`, `loop.redteam_list`, then read the queue |
| 8 | Does the run stop by itself with the goal met and its files archived? | `result`, `loop.archives`, `loop.still_in_loop` |

Questions 4 to 8 were asked of two earlier runs on a small Python project. This run asks them again on a repository with features, and adds 1 to 3.

## Already measured

Six runs of one builder on one task, on a 2 CPU, 12 GB machine. All six reached the 45 minute cap because they ran at once, so none committed. The numbers are from the working tree at the cap.

| Task | No rule | Principle only | Principle, worker rule and a kickoff that names the folder |
|---|---|---|---|
| Fits in one feature | no change outside, hidden scenario passes | same | same |
| Needs a change in shared code | changed 3 shared files | changed 3 shared files and 1 app file | changed nothing on the branch and reported the need |

The builder in the last cell still read shared files and two other features that its kickoff did not name. It also built the shared change in a scratch worktree and handed it over as a patch.

## What you need

- macOS or Linux. On Windows, WSL. The runner uses process groups.
- Python 3.10 or later, git, and the Node version the bed repository builds with.
- Claude Code 2.1.337 or later, logged in.
- A clone of the bed repository whose history holds the five commits in `bed.json`.
- About $30 to $50 at API prices and up to three hours for one run. This is an estimate from the earlier runs, which cost $35 and $48.

## Steps

```sh
git clone https://github.com/Doggy-Footprint/dstack && cd dstack
git checkout trial-isolate-autonomous-run
git clone <bed repository> ~/bed

python3 trials/isolate/arun.py dry --bed ~/bed --dry-run
```

The dry run must print four `false` values under `base_check` and `"plugin_ok": true`. It costs one Haiku call.

```sh
nohup python3 trials/isolate/arun.py s1 --bed ~/bed > s1.out 2>&1 &
tail -f ~/.cache/dstack-trials/isolate/aruns/s1/status
```

The run is over when the status file says `done`. Then:

```sh
python3 trials/isolate/report.py ~/.cache/dstack-trials/isolate/aruns/s1 > s1-report.json
```

Bring back `s1-report.json` and `aruns/s1/morning.md`.

## The contrast run

The same run on the playbook without the Isolate Features principle and without the two scope lines:

```sh
git worktree add ../dstack-N b2e689f
nohup python3 trials/isolate/arun.py n1 --bed ~/bed --plugin-dir ../dstack-N > n1.out 2>&1 &
```

It doubles the cost. It can run beside `s1` when the machine has cores to spare. Each run starts type checks and test servers of its own, and on the 2 CPU machine six of them at once slowed every one past its cap.

## What can spoil a run

- **The wrong plugin.** Claude Code falls back to the installed dstack plugin when the folder given to it is missing. The runner reads which folder was loaded and stops with `wrong plugin` in the status file.
- **Your own rules.** Your user-level `CLAUDE.md`, memory and plugins load into the run as into any session. If they state the isolation rule, the contrast run is not a run without it.
- **The bed's rules.** The runner removes the `Codebase Isolation` section from the bed's `AGENTS.md`, so the rule reaches the run only through the plugin. The bed's lint rules, scope check and stop hook stay.
- **The harness stopping early.** If the status file ends with `turn ended with no wake` while the queue still has open work, continue the same session with `arun.py s1 --bed ~/bed --resume "continue"`.

## Keep the results out of this repository

A run folder holds the bed's code and the whole transcript. This repository is public and the bed is not. `bed.json` holds commit ids and folder names only, and the goal text is read from your clone at run time.
