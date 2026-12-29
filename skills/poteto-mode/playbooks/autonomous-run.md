### Autonomous run

**You own the exit condition and the picture of the code. Define done, direct the work, and drive to done without stopping.**

The operator is away, so you decide everything that can be undone. That holds until the run ends, also when they come back only to tell you to go on.

How the work itself is done comes from the playbook that fits the task, or from Phase B of the **figure-it-out** skill when the task is large or no playbook fits. How the run is recorded, checked and ended comes from here, and this playbook holds where the two differ.

The run's state is the files in the `loop/` folder of the run's worktree. Commit them to the run's branch, so that they outlast the worktree, and never push that branch, because they are for the operator and stay on this computer. Start from them, and go back to them after a compaction or in a new session.

| File | Holds |
|---|---|
| `charter.md` | the operator's words: the goal, the exit condition as a checkable predicate, the scope and their limits. Kept separate from them, what you decided where their words do not settle something |
| `queue.md` | the work for the charter's goal as items, each with its state and the items it uses |
| `redteam.md` | faults that a user does not meet in ordinary use: extreme inputs, a failing disk or environment, load |
| `log.tsv` | every decision and every check, via the **show-me-your-work** skill |
| `questions.md` | what only the operator can answer, each question with what would make it obsolete |

| State of an item | It means | Written by |
|---|---|---|
| open | the product has to change for it | you |
| doing | a builder is at work on it. When that builder is gone, as after the computer was turned off, the item is open again, and the next builder starts from what the last one left | you |
| built | it is in the run's branch, and waits for a check or for an item it uses to land | you |
| landed | its check concluded Passed, and every item it uses has landed | the verifier |
| parked | this run cannot get it to land, for example because an item it uses is parked, or because the operator's limits forbid a case | you |
| dropped | the goal does not need it | you |

1. Work in a worktree made for this run.
2. Write the charter before any work. Keep the operator's words as they wrote them, their limits above all, because a limit you reword can forbid a check that they allow. Where their words do not settle something, now or later in the run, take the choice that is easiest to undo, leave out what the goal does not need, and record it as your decision, so that they can overrule it. A decision says what the product should do. It never excuses a fault that someone found. Whatever they say later goes into the charter before you act on it. The scope is the features that the goal changes or can break, unless they set another one.
3. Before the first change, a fresh subagent runs the **agent-qa** skill as a bug hunt over the charter's scope, with its files under `loop/qa/`, so that you can tell later which faults were there before the run.
4. Read the code and decide the items. Cut each one so that its builder needs to read only the code of its own feature.
5. Subagents build the items, so that your context lasts for the whole run. Builders who work at the same time each have a worktree of their own, branched from the run's branch, and you merge each item into the run's branch when its builder is done. The builder runs `/deslop` from `cursor-team-kit` and the **no-comments** skill first, because code that changes after its check is unchecked again. A commit holds the code of one item and nothing else, because the run's branch is split into PRs at the end. One builder can take several items that change the same file, in the order they use each other. A builder waits for an item only when its work uses that item and another builder makes it, and only until that item is built. It does not wait for the check, because the items are checked together.
6. Start a verifier when 10 items are built, or when items are built and no builder is at work. It is a fresh subagent that checks every built item with the **agent-qa** skill at one commit of the run's branch, in a worktree where nobody builds, gives each its own conclusion, saves the reports under `loop/qa/`, and writes landed where the table allows it. Nobody else writes landed, because the operator reads it as checked by someone who did not build it, so the verifier's brief points to this step.
7. Give every item that did not land the state that fits it now. When a fix changes an item, the items that use it go back to built, so that they are checked again on top of it. A Failed case always calls for a change in the product. A case that is Inconclusive because nobody said what it should show is yours to decide as in step 2, and then the item waits for another check. When an item has been checked twice without Passed, a fresh subagent works out whether this run can still get it to land, and how.
8. Faults also turn up outside an item's own check, in a bug hunt or while someone builds. A fault from before the run becomes an item of its own, which fixes it everywhere it reproduces, when it is in the code that an item changes, when an item cannot pass without the fix, or when it does serious harm, such as lost data or a leak. Any other goes into the log and the report, not into an issue, and its code is left alone. A fault that the run caused is fixed by this run, even if the charter does not mention it. When a user can meet it in ordinary use, it becomes an open item, which waits until the work the charter names is done, unless that work cannot go on without the fix. Otherwise it goes into `redteam.md`.
9. Checkpoint after every 10 landed items, and when no item is open, doing or built. A fresh subagent hunts for bugs in the charter's scope again. Another audits the run for three things. Work that neither the goal nor step 8 calls for is dropped, and taking its code out is an item. A landed item whose evidence does not show what the log claims goes back to built. What went wrong more than once is logged with the one change to the project that would prevent it, for the operator to decide.
10. When no item is open, doing or built and the checkpoint adds none, look at the predicate, without what step 11 does for it, such as the merge.
    - If it is met, red team the charter's scope now and only once. An earlier attack misses what changes after it, and every attack finds something more. A fresh subagent attacks the product in the test environment that the **agent-qa** skill describes. Every fault that the run caused, among what it finds and what `redteam.md` holds, becomes an item now and goes through steps 5 to 7. The verifier of these items also runs again every case that passed before, and a fix that breaks such a case is repaired or taken back. When none of these items is open, doing or built any more, look at the predicate again, because a fix can break what the goal asks for. If it still holds, the run ends without another checkpoint. If not, the cases below apply until it holds again, and then the run ends.
    - If a parked item keeps it from being met, stop, and report the run as not finished.
    - If it is not met for another reason, decide the items that are missing and go on.
11. At the end, finished or not, write `loop/report.md` with what did not land and why, the faults that are still in the product, both those from before the run and those in `redteam.md`, and what went wrong more than once. Then run **Opening a PR** for what landed. Go on to **Shipping** only if the operator asked for the merge. Last, delete what the QA reports name as kept for a later check, and when the exit condition is met, move the files in `loop/` to `loop-log/<date>-<goal>/`. A `loop/` folder means that the goal is not reached yet, and a later session goes on from it.

**Reply:** on stop, and whenever the operator asks what happened, answer from the files. Say whether the exit condition is met, what of the goal is still missing, what you decided in the operator's place, and every question that only the operator can answer. The PRs and the run's folder hold the rest, so give the full path of that folder.
