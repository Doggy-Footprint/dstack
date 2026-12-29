---
name: principle-isolate-features
description: "Apply whenever handling code."
disable-model-invocation: true
---

# Isolate Features

Isolate each feature. Its code lives in a place of its own and uses no other feature's code.

A feature also does its job without another feature. `core` is the hub that connects features, and no feature knows another. What one feature owns, others reach through `core`.

`shared` knows no feature. It holds only code that no feature owns and that must change for all its users at once. Code that merely looks alike stays in each feature. When unsure, keep it separate.
