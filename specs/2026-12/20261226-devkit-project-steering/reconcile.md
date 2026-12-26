---
reconcile_id: REC-devkit-project-steering
status: resolved
targets:
  - file: docs/direction/steering/agent-first.md
    resolution: modified
  - file: docs/direction/steering/context-efficiency.md
    resolution: modified
  - file: docs/direction/steering/human-agency.md
    resolution: modified
  - file: docs/direction/steering/maintainability.md
    resolution: modified
  - file: docs/direction/steering/proportional-guardrails.md
    resolution: modified
formal_docs:
  design: "none: The five topics use the existing Markdown reader without changing its mechanism or format."
  domain: "none: The topics use existing actors and introduce no identity or lifecycle."
  operations: "none: The topics change no operational signal, diagnosis or recovery action."
---

# Project Steering for devkit

At `722719ca1`, the five direct files add 154 words to the empty collection.
Their plain prose follows `CAP-DOCS-document-model#project-steering-topics`.
The agent and safeguard goals preserve `ARCH-01-introduction-and-goals` §§1–3 and `AGENTS.md`.
Maintainability weighs the benefit of complexity against its upkeep.

The shared limits in `human-agency.md` cover all five goals under
`CAP-DOCS-documentation-ownership#steering-values` and `ADR-human-decision-authority` §4.
Reusing evidence still requires the reads in `ADR-project-steering-reading` §4.
All four delegation Intent records retain their scope and accepted costs.
No planned rule, code entrypoint, formal artifact or deferred work accompanies these topics.
