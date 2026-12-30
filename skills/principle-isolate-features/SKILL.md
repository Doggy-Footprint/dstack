---
name: principle-isolate-features
description: "Apply whenever handling code."
disable-model-invocation: true
---

# Isolate Features

Isolate each feature. Its code uses no other feature's code, and it does its job without another feature.

The project's structure says where that code goes and how features reach each other. Follow the one that the project has, whether its documents state it or its folders show it, also where it lets features use each other.

A new project with several features gets this one. Each feature has a place of its own. `core` is the hub that connects features, and no feature knows another. What one feature owns, others reach through `core`. `shared` knows no feature. It holds only code that no feature owns and that must change for all its users at once.

Code that merely looks alike stays in each feature. When unsure, keep it separate.
