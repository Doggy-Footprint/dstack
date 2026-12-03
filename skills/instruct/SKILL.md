---
name: instruct
description: Write or revise the instruction text an agent reads. Covers a skill's SKILL.md, a subagent definition, and a tool's description and parameter docs, MCP tools included. Applies to any edit that could change what an agent does with the text, which includes trimming, tightening, and restructuring it, and does not include a typo or a broken link. Skill text is written from intent, tool text from facts checked by calling the tool, a draft is revised from where small trial runs depart from the intent, and the change is kept only after it beats the version it replaces in an A/B test.
---

# Instruct

An instruction is all its author gets to say to an agent they will never watch, about situations they did not foresee. This skill exists because instruction text usually fails in one of three ways. Skill text is written as a procedure, so the agent carries out the steps in a situation they were not written for and never asks what they were for. Tool text is written as a pitch or a loose summary, so the agent calls the tool on a wrong belief about what it does. And both get "improved" by rewording until they read better to their author, with no evidence that any agent behaves differently.

What is wanted from you is text of the right kind for its reader, shaped by what agents actually did with it, and a change that has been shown to be better and not only different.

Start from the intent in the user's own words: why this skill or tool exists, what they want from a run, and what they expect to see when it has gone well. If you cannot say those three things, you cannot write the text yet. Read what exists, and ask the user about what only they know.

## Two kinds of text

**Skill text is read by an agent that is about to do the work.** That covers the body of a `SKILL.md`, a subagent definition, and a playbook. Write what the work is for. Say what kept going wrong before the skill existed, what its author wants out of a run, what a good result looks like and how it will be judged, where the judgment calls are and which way to lean, and what is out of bounds and why. An agent that knows these handles the case nobody listed. A procedure gives the agent something to comply with instead, and it will comply: it runs step 3 after step 3 has stopped making sense, and skips what matters because no step named it.

Keep a sequence only when the order is a fact about the world, such as a migration that must finish before the server starts, and say what breaks otherwise. Exact commands, paths, and formats are facts too, so state them plainly. Work that must happen the same way every time belongs in a script that the skill points to.

**Tool text is read by an agent in the middle of some other task, deciding whether and how to call.** That covers a tool's name, description, and parameter docs, the errors it returns, and also a skill's frontmatter `description`, which is read the same way, before the skill is opened. The author cannot know that other task, so advice does not travel. "Always use this first" is right in the situation the author pictured and wrong in the rest. Facts travel. State what a call does and does not do, what each parameter means with its format, unit, and default, what comes back and when it is cut short or empty, what it changes and whether that can be undone, what must be true before the call, what each failure means, and how it differs from the tool it is most likely to be confused with. The agent predicts the result of a call from this text, so each wrong or missing fact becomes a wrong call or a call that never happens.

Check every fact by calling the tool. Its source says what it was meant to do, and your memory says what tools like it usually do.

## How a draft gets better

You cannot judge an instruction by reading it, because you already know what it means. Its quality shows only in what an agent without your context does with it. So write a rough draft early and learn from runs.

Make the runs small and varied. Give the draft to a fresh agent with a small task that looks like an ordinary request, because an agent that knows it is being tested behaves differently. Choose the tasks to find where the draft breaks, not to confirm that it works, because a failure found here costs one small run and the same failure found later costs a whole comparison. Several different tasks teach more than one task repeated: a typical one, one at the edge of the scope, one where the literal text and the intent pull apart, and one where the instruction should stay out of the way. When a problem is stubborn, try a different framing of the draft, which is cheap, before you add weight to the current one.

Then read how the agent got to its result, and not only the result. Find the first place where the run departs from the intent: a sentence it took another way, something it assumed because the text was silent, a step it followed past the point of use, an example it copied as a template, two statements it had to choose between. A right result reached for the wrong reason fails on the next task. A wrong result can also have a cause outside the text, such as a tool that misbehaves, and that is fixed there.

Revise at the point of departure, and give the agent what it lacked there. Usually that is the purpose behind a sentence, or a fact. A rule added for the case you just watched fail fixes that case and says nothing about the next one. When runs misread the same thing under several framings, the intent itself is unclear, so go back to the user. Delete text that no run relied on. Before you add a fact, run without it, because the reader often knows it already or finds it unaided, and what surprised you while writing is not evidence that it will trip the reader.

This is the eval-driven loop of Anthropic's `skill-creator` skill: test prompts, runs with and without the skill, transcripts, and changes that generalize. When that skill is installed, use its runner and viewer and do not rebuild them. Two things differ here. The trace of a small run is the main evidence while you draft, and the comparison at the end is a gate.

## Finish with an A/B test

A revised instruction is different. It is not yet better. Before you call the work done, compare it with what it replaces, which is the previous version, or no instruction at all when it is new. Keep the change only if it wins.

- Write down what winning means before the runs, as things you can observe, taken from the intent. Criteria written afterward bend toward the new version.
- Use tasks the draft has not seen. Reusing the trial tasks measures how well you fitted the text to them. Include one task where the instruction should change nothing.
- Let only the instruction differ between the two arms. Use the same tasks, model, and tools, a fresh agent for each run, and more than one run per task, because single runs vary.
- Have the results judged by something that does not know which arm produced them.
- For tool text, judge the calls: made when they should be, not made when they should not, with the right arguments, and with the result read correctly.

The change passes when the new version meets the criteria more often across the tasks, is clearly worse on none, and costs no more than the gain is worth. When the two behave the same, the shorter text wins, so a trim passes on equal behavior and an addition does not. After a loss, go back to the runs and learn from the losing ones. Never make a failing test pass by changing the criteria or the tasks after the fact.

The test covers the exact text you keep. If you revise after a test, its tasks have become trial tasks, and the revised text needs a test of its own on tasks it has not seen.

The **Eval** playbook at `../poteto-mode/playbooks/eval.md` holds the rules for keeping the runs and the judge blind.

**Reply:** the intent as you understood it, what the trial runs showed and what you changed because of it, then the A/B result per task for both arms with its evidence, and whether it passed. When a step was skipped, say which and why.
