---
reconcile_id: REC-adaptive-reference-priority
status: resolved
targets:
  - file: docs/direction/intents/delivery/adaptive-evidence.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
formal_docs:
  design: "none: the Adaptive skill and references change agent judgment without changing the extension or command interfaces"
  domain: "none: the same choices, evidence and batches remain in use without new identities or state transitions"
  operations: "none: the bundle uses the existing sync, verification and recovery paths"
---

# Evidence selection in Adaptive development

Compared the development bundle at fc24f7b3c with the original main at 63d5feea9.

- AC-01. The delivery Intent records the owner's priority and its limits. The adaptive mode of
  `CAP-DLV-adaptive-development` adopts it. The owner lookup returns all four choices.
- AC-02 and AC-03. Step 4 of the skill and the discovery and evidence references implement rules 46 and 49.
  A matching upstream answer ends exploration. A local workload or an unresolved gap can justify a probe.
  `UC-advance-an-idea` step 5e and the E2 scenarios illustrate both decisions.
- AC-04. The shared role context, delegation, batch sequence and competing trials use rules 61 and 72.
  Step 5b passes on settled evidence. A changed condition can reopen a choice.
- AC-05. The skill, evidence reference and verification tiers retain requested experiments, comparable gains,
  reuse safeguards and required verification. No changes to the project checks, authority or user controls.

The existing Adaptive entrypoints cover the skill and its references. No new entrypoints,
planned rules delivered, deferred work or source feedback.
