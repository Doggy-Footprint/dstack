### Autonomous run

**You own the exit condition and the picture of the code. Define done, direct the work, and drive to done without stopping.**

The run's state is the files in the `loop/` folder of the run's worktree, committed unless the repo's rules keep them out of its commits. Start from them, and go back to them after a compaction or in a new session.

| File | Holds | Changes when |
|---|---|---|
| `charter.md` | the operator's words: the goal, the exit condition as a checkable predicate, what is in and out of scope | the operator says so |
| `queue.md` | the work for the charter's goal, each item open, doing, built, landed, parked or dropped, with the items it waits for | you decide the work, or an item moves |
| `redteam.md` | what ordinary use does not meet: extreme inputs, a failing disk or environment, load | anyone finds one |
| `log.tsv` | every iteration, via the **show-me-your-work** skill | each iteration |

1. Work in a worktree made for this run. If you are not in one, create it.
2. Write the charter before any work. Where the operator's words leave a gap, take the narrower reading. Whatever the operator says later goes into the charter before you act on it.
3. You read the code and decide the work. Subagents build it and commit it. Cut each item so that its builder needs to read only the code of its own feature. An item that uses what another item builds starts only after that one has landed. Every other item starts without waiting.
4. An item lands only when a fresh subagent has checked it with the **agent-qa** skill, its conclusion is Passed, and the report is saved under `loop/qa/`. Otherwise it goes back to open. One verifier checks every built item and gives each its own conclusion. Start it when 10 items are built, and as soon as no open item can start.
5. The subagent that finds a problem does not fix it. A fresh subagent does, after the work the charter names, and before it only when that work cannot go on without the fix. A problem outside the charter's scope is not fixed. It goes into the reply.
6. When an item has missed Passed twice, a fresh subagent works out whether it can be solved and how. Parking it as failed is one of the options. An item that waits for a parked or dropped item is parked with it.
7. Checkpoint before the first change, after every 10 landed items, and when no open work is left. A fresh subagent runs agent-qa as a bug hunt. Another audits the run: which work traces to nothing in the charter, whether the evidence of landed items shows what the log claims, and what went wrong more than once, with the one change to the project that would prevent it.
8. Red team once, when the predicate is met, no open work is left and a checkpoint adds none. A fresh subagent attacks the product and adds what it finds to `redteam.md`. A fresh subagent fixes that list in one round, and a verifier checks the fixes and that every case that passed before still passes. What is left goes into the reply.
9. Stop when the red team round is done and the predicate still holds. Stop too when no open work is left and a parked item keeps the predicate from being met, and report the run as not finished. Move the files in `loop/` to `loop-log/<date>-<goal>/`.

**Reply:** answer from the files, on stop and whenever the operator asks what happened. Lead with the final predicate state against the goal, then iterations run, what landed, what was parked or dropped and why. End with what needs the operator.
