---
role: engine-implementer
subagent: implementer
skill: adaptive-dev
---

# Engine implementer overlay

Read this file after the kernel `implementer` role file. It narrows that role's authority and never widens it.

- Edit engine scenes only through the engine tools; never write resource identifiers by hand.
- Return only to the Host; when you need another task's output, return `needs_input`.
