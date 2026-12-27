---
name: principle-prove-it-works
description: "Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'"
disable-model-invocation: true
---

# Prove It Works

Check the real thing directly: run the feature, run the tests that cover it, read the actual value, inspect the diff. Proxies (file mtimes, self-reports, cached output, "it compiles") do not count. When a check fails, suspect the observation method before the system.

Match the check to what a miss would cost.

- Use the product as its user would, on top of the tests, when the change touches money, accounts, personal data or stored data, when it is large, or when it is likely to be wrong.
- For any other small change, run the tests that cover it and stop there. When several of these have piled up, use the product once for all of them.

Script the check when you can. A deterministic script that reruns the comparison beats a one-time look. Keep its output where the human can see it, and commit it only when the trail must be auditable later.
