---
name: principle-isolate-features
description: "Apply whenever handling code."
disable-model-invocation: true
---

# Isolate Features

Isolate each feature. Its code lives in a place of its own and uses no other feature's code.

A feature also does its job without another feature. `core` is the hub that connects features, and no feature knows another.

What several features need lives in `shared`, which knows no feature.
