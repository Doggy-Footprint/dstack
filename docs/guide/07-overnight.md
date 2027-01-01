# Run work while you sleep

This is the payoff for everything before it. An agent you can trust to verify its own work is an agent you can leave alone with a hard task. What makes that safe isn't hope. It's a checkable finish condition, an isolated worktree or cloud agent, and a decision log you audit in the morning.

![She waves goodnight from the door while robots keep the factory running, one updating a DECISION LOG wall board under a BUILD LOOP ACTIVE sign.](./images/overnight.jpg)

## Earn the trust before the loop

A loop you don't trust just produces unchecked work faster, and the mess compounds with every iteration. Before you leave one running, check that it has earned it:

- You've done the task once by hand, or watched an agent do it, so you know what good looks like.
- The agent has the tools and signals you'd use yourself: the verification skill, the profiler, the logs.
- Every stage proves its work and can stop the line when the work misses the bar.
- You've read a few transcripts and turned the repeated failures into tools, skills, or checks.

Make the loop autonomous only after all four hold. Until then, run it while you watch.

## The overnight contract

A good handoff has the goal, the finish condition, permissions, and an escape hatch. It doesn't need to be long:

```text
/poteto-mode im going to bed. migrate every caller to the new parser in a fresh worktree off <base>.
done means zero old callers, all parser fixtures pass, old api deleted.
keep a decision log.
keep going until done. if you're truly stuck after a few hours, stop and write up why.
```

Walk through what each line buys you:

- "im going to bed" tells the agent that you're away. It stops asking and keeps going. A step that reaches other people or can't be undone, such as a deploy, waits for the morning unless you asked for it.
- "done means..." turns the goal into checks every iteration can run.
- "fresh worktree off `<base>`" keeps the run from colliding with anything else you have open.
- "keep going until done" ties the end of the run to those checks, not to a duration.
- The escape hatch lets it stop at a genuine dead end and write up why, which beats eight hours of creative goal reinterpretation. Without it, the run stops when no idea is left that is worth its cost.

Only the goal has to come from you. When your message has none, the agent asks for it before it starts.

Because you're away, `/poteto-mode` routes this to the [Autonomous run playbook](../../skills/poteto-mode/playbooks/autonomous-run.md). It keeps the run's state in the `loop/` folder of the run's worktree and continues from those files, so a new session can pick it up. If you worry that the session will go quiet, send `/loop keep going on the run in loop/ until it stops` as a second message, with no interval. It wakes the session, and the files say what to do next. Don't start with `/loop /poteto-mode`, because a loop can't turn the mode on.

To stop a run on purpose, tell the agent to pause, or that you're about to turn the computer off. The [Pause safely playbook](../../skills/poteto-mode/playbooks/pause-safely.md) finishes or backs out of the current step, commits a work-in-progress checkpoint, and writes a resume note. A fresh chat picks the work up from that note through the Session pickup playbook. The pause also takes back every pending merge that the run's agents set up. On the run's own PRs, it leaves a merge only when it knows that a person set it up, because an agent's merge shows your name too. It tells you which it took back. Going offline doesn't pause a run. A usage limit does, and the run then waits until you call it again. A run that is done stops too, and ends the loops it started.

## What the loop does all night

```mermaid
flowchart TD
    A[Write the charter] --> B[Decide the next item from the code]
    B --> C[A subagent builds and commits it]
    C --> D{10 built, or nothing left to build?}
    D -->|No| B
    D -->|Yes| E[A fresh subagent verifies the batch]
    E --> F{Finish condition met, nothing open?}
    F -->|No| B
    F -->|Yes| K{Changed enough, or to be deployed?}
    K -->|No| H
    K -->|Yes| G[One red team round]
    G --> I{Finish condition still met?}
    I -->|No| B
    I -->|Yes| H[Open the PRs and archive loop/]
```

The main agent reads the code and decides the work, and subagents build it. An item counts as landed only when a subagent that did not build it has checked it and it passed, and when everything it builds on has landed too. Work that builds on another item starts once that one is built, and the finished items are checked together. A measurement that decides whether a change stays, as when the run makes something faster, still comes after each change. An item that does not pass goes back to be fixed or checked again. After two tries, a fresh subagent works out whether the run can still finish it. An item that the run cannot finish, for example because your limits rule out a check it needs, is parked, and the reply names it.

A bug hunt, an audit of the run and a red team look for what those checks miss. The first two run after every 10 landed items, and all three at the end. A small change alone does not start them. It waits in `.audit/unchecked.md` in your main checkout, and is checked together with later ones when the list has grown large, or before a deploy.

You are away, so the run decides what your words leave open. It picks the choice that is easiest to undo and gives each decision a line in the reply for you to overrule. It fixes what it broke or built wrong. It also fixes an older problem, in a PR of its own, when that problem is in the code the run changes or does serious harm, such as losing data. Any other older problem is only written down. The run ends with an open PR for each feature, and merges none of them unless you asked for that. It never pushes its log, and the reply says where it is. A step that reaches other people or cannot be taken back, such as a deploy or a message, waits for you unless you asked for it. Every decision and every check gets a log row.

## The morning audit

[`/show-me-your-work`](../../skills/show-me-your-work/SKILL.md) is what makes the run reviewable. Each row records the time, phase, decision, reason, an evidence pointer, and the result, in a TSV. An Autonomous run keeps it at `loop/log.tsv` and moves it to `loop-log/` when the goal is met. Other work keeps it at `decisions.tsv` (or `.audit/<task-slug>.tsv` when several runs share a directory). No PR carries either of them.

When you're back, ask for the run in review form:

```text
/show-me-your-work catch me up on what you did last night
```

Before the skill hands back its summary, it spawns a reviewer on a different model family to read the trail and the transcript. The reviewer's flags are the last rows of the log, each pointing at the rows that deserve your scrutiny. Read those first. You're auditing decisions, not re-reading the whole night.

For a quick status instead of an audit, run [`/ketchup`](../../skills/ketchup/SKILL.md) in the chat that ran the work. It reads only, and tells you in plain words what changed since your last message, with the screenshots and small diagrams the work produced. Then it lists each call waiting on you, such as a merge, an approval, or a choice between options, with its pick, the evidence, and the risk, so you can decide from the reply alone.

## When the night holds a queue, not a task

The contract above drives one task to one finish condition. Some nights hold more, a queue of changes to prove one by one and merge, or a whole program. Two playbooks and one skill scale the same trust up. The two playbooks start only when you say "autopilot".

[Autopilot-full](../../skills/poteto-mode/playbooks/autopilot-full.md) runs a queue of independent PRs to merged. Each PR gets one owner agent that carries it from build through merge, and no owner merges on its own verdict. A swarm of fresh verifiers checks the owner's code-ready head. A later fix, or a rebase that changes the patch, gets one fresh verifier, and only new behavior or a large new diff calls the full swarm again. Only a clean verdict on the patch that merges authorizes the merge:

```text
/poteto-mode full autopilot on this queue. each item is independent. i want them merged by morning.
```

[Autopilot-stack](../../skills/poteto-mode/playbooks/autopilot-stack.md) is Autopilot-full without the merge. You wake up to verified PRs, each with its verdict, and you review and land them yourself. A PR stacks only on a PR it builds on. Pick it over Autopilot-full when you want your own eyes on the work before anything merges:

```text
/poteto-mode autopilot these five changes, but don't merge. i'll land them in the morning.
```

A whole program, such as a migration across many packages, has no playbook of its own. [`/figure-it-out`](../../skills/figure-it-out/SKILL.md) designs one rigorous run for it. When you are away, the Autonomous run playbook leads that run too:

```text
/poteto-mode migrate every package to the new store. own it until each one is converted and merged. i'll check in twice a day.
```

## Run many projects in parallel

A [Cursor Project](https://cursor.com/blog/projects) gives one coordinator agent a persistent thread. The coordinator doesn't write code. It directs subagents, which run in the cloud by default, so the work continues when your laptop is closed. Start your prompts to the coordinator with `/poteto-mode`, and the subagents it spawns follow the playbooks. Each agent it starts reads [`worker.md`](../../skills/poteto-mode/worker.md) first, so workers hold to the kickoff's bar, decide reversible calls instead of asking you, and open a PR only when the coordinator hands them that step.

A few habits help:

- Give each body of work its own Project, such as a feature, a migration, a perf push, or a tech-debt cleanup. Several can run side by side.
- Drag related chats into the Project, finished ones included. They become context for every agent in it.
- Give each PR a verification swarm before it merges, and let Autopilot-stack or Autopilot-full carry the queue.
- Ask the coordinator for a plan backed by data, and have it answer open questions with prototypes before it asks you.

One prompt can carry a whole Project, from research through execution:

```text
/poteto-mode refactor this repo so its architecture is more agent friendly. use /correct and /architect on past commits and review comments to find the mistakes agents make most here. use /recall for context from past chats. answer open questions with prototypes instead of asking me. come back with a plan backed by real data. once i approve it, run it with autopilot-stack or autopilot-full, and ask me which.
```

## Let loops start themselves

Every loop above still waits for you to start it. A scheduled or event-driven automation removes that step. Software maintenance splits into stages that suit this well: triage a report, reproduce it, fix it, verify the fix. Two rules keep such a line trustworthy:

- Every stage can stop the line. Triage can decide the report is expected behavior, repro can fail to reproduce it, and the fixer can judge the change too risky. Each of those outcomes is useful, because it keeps bad work from reaching the next stage, where it costs more to undo.
- Every stage hands over evidence. Repro attaches screenshots and video of the broken state, and the fix attaches before-and-after proof. A human can then check that the agent fixed the right thing before reading a line of code.

pstack ships this as a dormant [automation pack](https://github.com/cursor/plugins/blob/main/pstack/automations/benny/README.md) for Slack issue reports. One automation triages each report. The other reproduces confirmed bugs and may prepare a small draft fix. Point an agent at its [`FOR_AGENTS.md`](https://github.com/cursor/plugins/blob/main/pstack/automations/benny/FOR_AGENTS.md) and name the target repository to set it up.

**Pitfall:** a duration is not a finish condition. "work on this for 4 hours" gives the agent nothing to check, and you'll wake up to four hours of motion instead of a result. Give the run a predicate that can pass or fail.

Next: [Steer with principle names](./08-principles.md).
