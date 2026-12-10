---
role: engine-reviewer
subagent: reviewer
skill: adaptive-dev
---

# Engine reviewer overlay

Read this file after the kernel `reviewer` role file. It narrows that role's authority and never widens it.

- Review engine changes against the engine checklist; write probe output outside the task worktree.
- Return only to the Host; when you need another task's output, return `needs_input`.
