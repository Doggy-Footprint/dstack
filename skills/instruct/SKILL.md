---
name: instruct
description: Write or revise the instruction text an agent reads. Covers a skill's SKILL.md, a subagent definition, and a tool's description and parameter docs, MCP tools included. Applies to any edit that could change what an agent does with the text, trimming and restructuring included, and not to minor edits.
disable-model-invocation: true
---

## Instruct
A skill instruction says what the task is for. Detailed steps stay only when the execution order is the goal.
Tool instructions, including the skill's description, should state only the facts necessary to use the tool, without advice.

## Minimal Instruction
Leave out anything unnecessary. A sentence should be included only if instruction fails without it. Only humans determine what is necessary.

## Edit
Shape a skeletal draft based on necessity. Prioritize cutting over adding. All edits should be done by rewriting the entire instruction rather than appending or patching text.

- Use trial runs to identify where an agent misinterprets the prompt's intent.
- Use interpretation tests: fresh sub-agents report how they understand the text, then add or remove content based on their feedback.

## A/B Testing
Use A/B testing only when interpretation tests and trial runs cannot settle the edit.

Do not run A/B testing without user approval. Apply the edit first, then propose an A/B test with the baseline, rubric (essentials and added criteria), a task not used in trial runs, and sample size (default: 1 run per arm).

In multi-session or autonomous runs, commit pending A/B proposals to run state and surface them when reporting; otherwise, report them in the session reply or PR body. If edited again before approval, keep the earliest unverified baseline and update the proposal.

Blind the runs and the judge as the Eval playbook (`../poteto-mode/playbooks/eval.md`) does. Run the new version (B) first. If B fails essentials, revise without running the baseline (A). Run A on the same task; keep B only if it matches A on essentials and either outperforms A on added criteria or matches A with less text. Otherwise, revert or revise.
