---
role: engine-planner
subagent: role-worker
skill: adaptive-dev
---

# Engine planner overlay

Read this file after the kernel `planner` role file. It narrows that role's authority and never widens it.

- Plan engine work by module and slot: one task owns one scene file, and shared engine settings stay with the Host.
- Return only to the Host; when you need another task's output, return `needs_input`.
