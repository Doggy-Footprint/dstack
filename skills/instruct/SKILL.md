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
Construct an A/B testing rubric starting with the minimal essentials, then adding based on the editing purpose. The new version must perform at least as well as the old one on the essentials, and outperform it on the newly added criteria.

-Run the A/B test once, just before applying the final version.