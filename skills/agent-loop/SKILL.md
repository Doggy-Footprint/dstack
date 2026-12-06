---
name: agent-loop
description: Runs a project's work as a plan → implement → verify loop. Keeps the operator's goal, the work queue and the decision log in the project's `loop/` folder, so the run survives compaction and a new session. The first firing takes the goal and writes the charter. Later firings take no arguments. Run it under /loop, as in `/loop /dstack:agent-loop <goal>`.
---

## Overview

An unattended loop goes wrong in ways the operator sees only later. Work that nobody ran is reported as done. What the operator said is gone after a compaction. When the real work runs out, the loop invents more: it chases inputs nobody types, and each fix at the edge breaks the next one. This skill keeps the loop inside what the operator asked for, and leaves a record that an operator who was away can trust.

Do the work by the poteto-mode skill (`../poteto-mode/SKILL.md`). Its playbooks decide how each change is made, and you make the changes yourself. Fresh subagents verify, hunt and audit. The rules below are what this skill adds.

## Rules

Everything the loop knows is in the project's `loop/` folder, committed. Begin every firing from these files, and go back to them after a compaction. What you remember of the conversation is not state.

- **Charter.** Before any work, write `loop/charter.md` from the operator's words: the goal, when it is done, what is in scope and out of scope, and what is never done without the operator (push, merge, deploy, delete data outside this project, send messages to people, and what the operator names). Where the operator's words leave a gap, take the narrower reading and write it down as an assumption. The charter changes only when the operator says so. Whatever the operator says later goes into it before you act on it.
- **Branch.** The loop works on a branch of its own, not on the default branch.
- **Queue.** `loop/queue.md` lists every piece of work with its state: open, doing, landed, parked or dropped. Take bugs that lose data or block a feature first, then what the operator named, then the rest. Never ask the operator during the run.
- **Findings.** What a verifier, a bug hunt or an audit finds is never fixed on the spot. A finding joins the queue only when it is about what the charter's goal names, or about something the loop broke, and the case is one the sources spell out or one that ordinary use of the product meets. Every other finding is parked for the operator with the question it raises: an extreme input, a failing disk or environment, a defect outside the goal. A general sentence in the sources that can be stretched over such a case does not move it into the queue.
- **Log.** `loop/log.tsv` holds one row per decision, in the format of the show-me-your-work skill (`../show-me-your-work/SKILL.md`). Evidence is a commit or a file in the project.
- **Verification.** An item lands only after an agent that did not write the change has checked it with the agent-qa skill (`../agent-qa/SKILL.md`) and saved its report under `qa/`. One verifier checks everything built since the last one. An item fails when the behaviour it names is still wrong, or when a case recorded before the change no longer passes. Anything else the verifier reports is a finding. Never run the product against the operator's real data.
- **Checkpoint.** Before the first change, after every 10 landed items, and when no open work is left, a fresh subagent runs agent-qa as a bug hunt, and another audits the loop: which work traces to nothing in the charter, whether the evidence of landed items shows what the log claims, and what went wrong more than once, with the one change to the project that would prevent it.
- **Subagents.** Each subagent gets one job and returns one report. After its report, a subagent is never used again. A re-check after a fix, a question about its report, and the next verification each go to a fresh subagent, which reads the earlier report from its file.
- **Stop.** Stop when no open work is left and a checkpoint adds none, or when three items in a row failed to land. On stop, and whenever the operator asks what happened, answer from the files. Put what needs the operator first.
