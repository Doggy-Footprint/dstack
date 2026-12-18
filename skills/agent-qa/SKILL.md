---
name: agent-qa
description: QA for a project. Hunts for defects, or verifies one feature in a plan → implement → verify loop, where it is called once before implementation and once after. Writes a case document and evidence, and reports what is broken and what is still unverified.
disable-model-invocation: true
---

## Overview

QA produces "what is broken, and what is still unknown", not a pass count.

Ground rules:

- Put the files QA creates (case document, scripts, evidence, report) only where the caller specifies. If the caller names no place, use the project's `qa/` folder. Do not change any other project file.
- Do not fix the defects you find.
- Do not ask the user questions during the run. Collect them under open questions.

## Two uses

**Bug hunt**: run steps 1 to 6 in one pass.

**Feature verification**: in a plan → implement → verify loop, this skill is called once before implementation and again after it. Follow the caller's instruction on which call this is. Without an instruction, decide by whether the planned change is already in the code.

- **Before implementation**: do steps 1 to 3 and save the case document as `<feature name>.md`. Write the open questions and the risks you could not write a case for into the same document. Leave blank any step or observation detail that depends on a screen or command that does not exist yet.
- **After implementation**: read the case document, record the build or commit in the target, fill in the blank details, then do steps 4 to 6. Do not change an expected result unless step 5 allows it. An expected result written after seeing the implementation carries the same misunderstanding as the implementation.
- **Called again after a fix**: rerun every case that is not retired on the new build. Do not carry over verdicts from the earlier build.
- **Adding cases after implementation** is allowed in two situations: the diff reveals an existing feature that is affected, or you see a defect outside the cases. Mark each added case "added after implementation" and save it in the case document.
- **When the plan changes**: before the next implementation, add cases or mark cases "retired".
- **Every call after implementation**: before reading the implementation's changes, compare the plan with the case document. If the document is missing or does not reflect the plan, create or update it with steps 1 to 3, and state in the report that you did so.

## Step 1. Fix the target

Write down the scope, the execution environment, and the build or commit under test. Verdicts are valid only for this target.

Scope is what users do, not folders. When the caller names code folders, every flow that passes through them is in scope from its first step to its last, whichever folder holds the code. If no scope is given, a bug hunt covers the whole project. Feature verification covers the feature being changed and the existing features that the change affects. Before implementation, estimate the affected features from the plan and the existing code.

## Step 2. List what to check

Make two lists.

**Everyday use.** For each feature in scope, list what a user does with it in ordinary use, from entering it to leaving it. Take the list from the running product and the documentation, then from the code. Before implementation, take it from the plan. A step the code does not handle still belongs on the list.

**Risks.** Read the documentation and the code. For each feature in scope, write what could go wrong in each area below that applies. Sort the risks by damage: data loss or permission leak > feature unusable > wrong result > display problem.

- Irreversible operations: delete, overwrite, move
- External input and trust boundaries: corrupted or crafted files, data sent by other programs, unexpected user input
- Interruption and concurrency: cancel midway, failure midway, two operations running at once
- State restoration: restart, screen re-creation, return from background
- Environment differences: screen size, platform version, storage full or read-only, network loss
- Boundary values: empty, one, maximum, very long or very large input

Run every everyday flow once before the first risk case. A defect there reaches every user, and the risk cases start from these flows. Then do steps 3 and 4 for the risks in damage order. In a bug hunt, write and run the cases for one risk before moving to the next risk.

## Step 3. Write a case for each risk

One case is one failure hypothesis. Write it as one table row.

An everyday flow is one case. Its hypothesis is that a user cannot get through the flow. Write what the user sees after each step, and in "If broken" what the screen shows when that step fails.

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

No crash, no hang, and no data damage beyond what the expected result states are common conditions for every case. Breaking one is a Fail. In the expected result cell, write a fact that only this case can show.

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

In feature verification, when the plan does not cover a risk, look for a basis in sources 2 to 6.

If there is no basis, or sources of the same rank disagree, do not invent an expected result. Write "open", add it to the open questions, and still run the case.

## Step 4. Run the cases

Actually run each case and keep evidence for it: the commands run and their output, screenshots, logs, file contents. Reading the code and judging "this will work" is not running. A case you cannot run stays in the list as Not run. Do not delete it.

- **Path**: run through the path a user uses (UI, CLI, API). Go to a lower layer only when that path cannot create the condition, and say so in the evidence. An existing test's result counts as evidence only when that test contains the case's steps and expected result as written.
- **Data**: run in a test-only environment (emulator, temporary folder, test database) with data created for the test. Do not touch the user's real data.
- **Can the check fail?** Skip the action or change the input so that the expected result does not hold, then see that the same check fails. Example: check the order without changing the sort. This is mandatory for cases under data loss or permission leak risks, and optional for the rest. If the check does not fail, fix the observation method. If you cannot fix it, the verdict is Inconclusive. When the call verifies a bug fix, also keep the failure on the pre-fix build as evidence. If an earlier report already holds it, point to that report.
- **No way to observe**: look for a lower layer where the result can be measured. Example: for audio pitch, analyze the frequency of the output audio data. If you find none, the case is Not run. Do not turn it into a checklist for a person to check instead.

## Step 5. Assign verdicts

| Verdict | Condition |
| --- | --- |
| Pass | The case ran, the observation matches the expected result, and there is evidence |
| Fail | The case ran, and the observation differs from the expected result or a common condition was broken |
| Inconclusive | The case ran, but pass and fail cannot be told apart |
| Not run | The case did not run |

- **Intermittent**: if the observation differs from the expected result even once on the same target, the verdict is Fail. If a rerun passes, keep Fail and note "intermittent".
- **Pre-existing**: the verdict is Fail even when this change is not the cause. If you confirmed the same failure on the build before the change, add "pre-existing defect".
- **Inconclusive** applies in three situations only. The check could not run properly (an environment error stopped the steps, or the observation window was missed). The check turned out to be unable to fail. The expected result is open. For the first two, keep evidence of what blocked the check.
- **Changing a check**: do not change a check after a failure in order to make it pass. If the steps or the observation method were misreading the expected result, you may fix them. Then show again, with the step 4 method, that the fixed check can fail, and state the fix in the report. Change an expected result only when you find a higher-ranked basis, and report it together with the verdict from before the change.
- **Outside the cases**: if you see a defect outside the cases, add it as a case and run it. Record anything you inferred from reading code but could not reproduce by running as a **Suspicion**, separately.

## Step 6. Report

Write the report in this order.

1. Target
2. Conclusion (feature verification only). "Failed" if any case failed. "Unconfirmed" if no case failed and item 3 or item 5 has entries. "Passed" if both are empty. Whether to proceed on "Unconfirmed" is the caller's decision.
3. Not verified: Inconclusive and Not run cases with their reasons, and risks you could not write a case for
4. Failed cases: the actual observation and the evidence
5. Suspicions
6. Passed cases
7. Open questions

Give counts only with all four verdicts together. Do not use "done" or "no problems" beyond what the passed cases cover.
