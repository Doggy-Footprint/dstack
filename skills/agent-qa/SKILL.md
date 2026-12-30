---
name: agent-qa
description: QA for a project. Hunts for defects, or verifies one feature in a plan → implement → verify loop, where it can be called before the implementation and is called again after every implementation or fix. Writes a case document and evidence, and reports what is broken and what is still unverified.
disable-model-invocation: true
---

## Overview

QA produces "what is broken, and what is still unknown", not a pass count.

Ground rules:

- Put the files QA creates (case document, scripts, evidence, report) only where the caller specifies. If the caller names no place, use the project's `qa/` folder. Do not change any other project file.
- Do not fix the defects you find.
- Do not ask the user questions during the run. Collect them under open questions.

## Two uses

**Bug hunt**: one call, steps 1 to 6. Steps 3 and 4 repeat for one risk at a time.

**Feature verification**: a call before the implementation writes the cases, and a call after it and after every fix runs them. If the caller does not say which call this is, the history and the changed files show whether the planned change is already in.

Before the implementation, do steps 1 to 3 and save the case document as `<feature name>.md`, with the open questions and the risks you could not write a case for. Leave blank only the build under test, and what depends on an interface that does not exist yet.

Every call after an implementation or a fix goes in this order.

1. Compare the plan with the case document before you read what was implemented, so that the expected results come from the plan and not from the code. Write what is missing with steps 1 to 3, from the plan, as you would before the implementation. When there is no case document, everything is missing. Retire the cases for behavior that the plan has dropped.
2. Record the build or commit in the target and fill in the blank details. If the diff reveals an existing feature that is affected, add cases for it, marked "added after implementation".
3. Do steps 4 to 6 for every case that is not retired. A verdict holds only for the build it was given on, so none carries over from an earlier one.

## Step 1. Fix the target

Write down the scope, the execution environment, and the build or commit under test.

Scope is what users do, not folders. When the caller names code folders, every flow that passes through them is in scope from its first step to its last, whichever folder holds the code. If no scope is given, a bug hunt covers the whole project. Feature verification covers the feature being changed and the existing features that the change affects. Before implementation, estimate the affected features from the plan and the existing code.

## Step 2. List what to check

**Everyday use.** For each feature in scope, list what a user does with it in ordinary use, from entering it to leaving it. Take the list from the running product and the documentation, then from the code. Before implementation, take it from the plan. A step the code does not handle still belongs on the list.

**Risks.** Read the documentation and the code. For each feature in scope, write what could go wrong in each area below that applies. Sort the risks by damage: data loss or permission leak > feature unusable > wrong result > display problem.

- Irreversible operations: delete, overwrite, move
- External input and trust boundaries: corrupted or crafted files, data sent by other programs, unexpected user input
- Interruption and concurrency: cancel midway, failure midway, two operations running at once
- State restoration: restart, screen re-creation, return from background
- Environment differences: screen size, platform version, storage full or read-only, network loss
- Boundary values: empty, one, maximum, very long or very large input

## Step 3. Write a case for each everyday flow and each risk

One case is one failure hypothesis. Write it as one table row.

An everyday flow is one case. Its hypothesis is that a user cannot get through the flow. Write what is observed after each step, and in "If broken" what is observed instead when that step fails.

| Column | Content |
| --- | --- |
| ID | Once assigned, never changed and never reused |
| Risk | Which step 2 item it comes from |
| Precondition | Starting state and data |
| Steps | Concrete inputs and actions, so that a different executor performs the same operation |
| Expected result | Observable facts. Include what is read and by what means |
| Basis | See "Basis" below |
| If broken | How this observation differs when the defect is present |

If you cannot fill "If broken" concretely, the check passes even when the defect is present, so it is not a case.

No crash, no hang, and no data damage beyond what the expected result states are common conditions for every case. Breaking one is a Fail, even when the expected result is open. The expected result cell states what this case shows beyond them.

Bad example: "Change the sort order and check that it looks right."

Good example:

- Precondition: a folder with `a.txt` (1 KB), `b.txt` (3 KB), `c.txt` (2 KB)
- Steps: change the sort to size, descending
- Expected result: the file names in the list dump are in the order b, c, a
- If broken: the order stays a, b, c

### Basis

Take the expected result from the sources below. When sources disagree, follow the higher one.

1. Acceptance criteria in the plan (feature verification)
2. Project documentation
3. Intent visible in the code: names, comments, existing tests
4. Invariants: load after save returns the original, undo after delete restores the state, existing data is unchanged after a failed operation
5. Consistency within the product
6. Other products of the same kind. Use this only when you can name the product and describe its behavior concretely.

If there is no basis, or sources of the same rank disagree, do not invent an expected result. Write "open" as the expected result, use the common conditions as "If broken", add it to the open questions, and still run the case.

## Step 4. Run the cases

Actually run each case and keep evidence for it: the commands run and their output, screenshots, logs, file contents. Reading the code and judging "this will work" is not running. A case you cannot run stays in the list as Not run. Do not delete it.

- **Order**: run every everyday flow once before the first risk case, then the risks in damage order. In a bug hunt, run the cases for one risk before you write those for the next, because what you find changes what is worth trying.
- **Path**: run through the path a user uses (UI, CLI, API). Go to a lower layer only when that path cannot create the condition, and say so in the evidence. An existing test's result counts as evidence only when that test contains the case's steps and expected result as written.
- **Can the check fail?** A check that cannot fail also passes on a broken product. Skip the action or change the input so that the expected result does not hold, then see that the same check fails. Example: check the order without changing the sort. This is mandatory for cases under data loss or permission leak risks, and optional for the rest. If the check does not fail, fix the observation method. If you cannot fix it, the verdict is Inconclusive. When the call verifies a bug fix, also keep the failure on the pre-fix build as evidence. If an earlier report already holds it, point to that report.
- **No way to observe**: look for a lower layer where the result can be measured. Example: for audio pitch, analyze the frequency of the output audio data. If you find none, the case is Not run. Do not turn it into a checklist for a person to check instead.

### Test environment

A case may break or use up only what was made for the test. The user's data, their machine, and what they share with others or pay for stay as they were.

- Use a test-only place (emulator, temporary folder, test database) and data created for the test.
- When a case can use up something, such as disk, memory, CPU, processes, network or a paid quota, give it a small share of its own: a small disk image, a container with limits, `ulimit`, a local stand-in for the service. Check that the cap holds right before the run. Stop everything the case started before you remove the cap.
- A limit that the user set, such as "do not fill the disk", stops a case that would touch even a little of what the limit protects. A case that breaks or uses up only what was made for the test touches none of that, so it runs. When a limit is about testing itself, or you cannot tell what it protects, follow its words.
- When no environment meets these rules, the case is Not run.
- Delete what a case made as soon as its evidence is saved, because many small leftovers use up the disk too. Keep only what a later call for the same task would have to build again, such as the version from before the change, and name it in the report, so that whoever ends the task deletes it.

## Step 5. Assign verdicts

| Verdict | Condition |
| --- | --- |
| Pass | The case ran, the observation matches the expected result, and there is evidence |
| Fail | The case ran, and the observation differs from the expected result or a common condition was broken |
| Pre-existing | Feature verification only, in place of Fail. The same steps fail the same way on the build from before the plan's first change, and the plan does not ask to change that behavior |
| Inconclusive | The case ran, but pass and fail cannot be told apart |
| Not run | The steps could not be carried out, or nothing could observe them. Give the reason |

- **New behavior** is never Pre-existing, because the old build has no such steps. When a command that the plan adds fails because of old code behind it, it is a Fail. The user meets that failure for the first time in this change.
- **Intermittent**: when even one of several identical runs fails, the verdict is Fail. Note "intermittent".
- **Inconclusive** applies in three situations only. The steps ran, but the moment to observe was missed, such as two actions that never overlapped. The check turned out to be unable to fail. The expected result is open. For the first two, keep evidence of what blocked the check.
- **Changing a check**: do not change a check after a failure in order to make it pass. When you can show that the environment, the steps or the observation method kept the check from measuring what the expected result says, fix that. Then show again, as in step 4, that the fixed check can fail, take the verdict from the fixed check, and state the fix in the report. Change an expected result only when you find a higher-ranked basis, and report it together with the verdict from before the change.
- **Outside the cases**: if you see a defect outside the cases, add it as a case and run it. Record anything you inferred from reading code but could not reproduce by running as a **Suspicion**, separately.

## Step 6. Report

Write the report in this order.

1. Target, with what you changed in the case document or in a check, and what you kept for a later call
2. Conclusion (feature verification only)
3. Not verified: Inconclusive and Not run cases with their reasons, and risks you could not write a case for
4. Failed cases: the actual observation and the evidence
5. Suspicions
6. Pre-existing defects, with the same detail as failed cases. This change did not cause them, so the conclusion does not count them
7. Passed cases
8. Open questions

The conclusion tells the caller whether this change does what the plan asks and breaks nothing. It is the first of these that applies.

- **Failed**: a case is a Fail.
- **Passed**: passed cases show everything that the plan adds or changes, and nothing under "Not verified" or "Suspicions" can still be settled within the user's limits, by a decision or by a run somewhere. What cannot be settled, such as a power loss in the middle of a save, stays there for the caller to know.
- **Unconfirmed**: every other result. The caller decides whether to proceed.

Give counts only with all verdicts together. Do not use "done" or "no problems" beyond what the passed cases cover.
