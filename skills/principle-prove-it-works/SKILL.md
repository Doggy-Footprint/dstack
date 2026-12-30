---
name: principle-prove-it-works
description: "Apply after completing a task, before declaring done, and before a deploy. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'"
disable-model-invocation: true
---

# Prove It Works

Check the real thing directly: run the feature, run the tests that cover it, read the actual value, inspect the diff. Proxies (file mtimes, self-reports, output from before the code last changed, "it compiles") do not count. When a check fails, suspect the observation method before the system.

Match the check to what a miss would cost.

- Use the product as its user would, on top of the tests, when the change fixes a bug, when a mistake in it would cost much, as with money, accounts, personal data or stored data, when it is large, or when it is likely to be wrong.
- For any other small change, run the cheapest check that would fail if the change were wrong, which is usually the tests that cover it. Using the product waits for a batch.

A check that waits for a batch runs once for all the changes in it. List each of them in `.audit/unchecked.md` in the project's main checkout, with its PR, or its commit when it has none, and the check that it waits for, in words that a later session can act on. Leave the list out of everything you push. Read the list whenever you add to it, and before a deploy, which is any step that brings changes to the product's users, such as a release, or a merge into a branch that they get the product from.

- Run the checks when the batch has grown large. It has when it is no small change any more, taken as one, and at 10 changes at the latest.
- Run them before a deploy for what it carries, however small that is. When a check costs much and could hardly find anything there, ask the user whether to skip it.

A check of a change is settled when it has passed on code that contains the change, or when the user has skipped it. Then it leaves the list, and no step waits for it any more.

Script the check when you can. A deterministic script that reruns the comparison beats a one-time look. Keep its output where the human can see it, and never push output saved only as evidence.
