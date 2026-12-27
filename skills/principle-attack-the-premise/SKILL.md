---
name: principle-attack-the-premise
description: "Apply when two or more fixes that share one premise have failed the same gate. Take the fixes out, test the premise directly, and have a fresh agent find the cause from the start."
disable-model-invocation: true
---

# Attack the Premise

When two or more fixes that share one premise have failed the same gate, suspect the premise, not the fixes. Do these before anyone writes another fix.

1. Take the failed fixes out, so that the next look sees the original fault.
2. Write the premise down: the one sentence every failed fix assumed. Find an observation that would come out differently if the premise were false, and make it where the user met the fault, with screenshots of what they see. Look at how the failures are distributed, not only at how large they are.
3. Have a fresh agent find the cause from the start. Give it the request, the evidence, and the failed fixes as changes that did not help. Leave out what you believe the cause is, because that belief has failed twice.

If the evidence contradicts the premise, look for what the failures share that it did not predict. If one part always lands on the losing side, change what puts it there instead of adding a mechanism that cleans up after it.
