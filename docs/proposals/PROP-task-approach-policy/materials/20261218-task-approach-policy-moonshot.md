# Alternatives from the independent brief

isolation: brief only

Codex emulation relied on a fresh brief and the agent's report of no tools, reads or writes.

## Returned designs and assumptions

**A. Bind the choice to an existing task identity.** At intake, the Host atomically stores the choice and
its source against the task identifier. Concurrent attempts must agree with the first binding. Delegates and
fresh sessions look up that identifier. Inspection shows the task, its choice, provenance and current policy.
A policy change leaves the binding intact. Conflicting records require identifying the right task or repairing
the evidence. This assumes existing durable task metadata, atomic updates and stable cross-session identity.

**B. Carry the choice in a portable task reference.** The Host issues one nonsecret reference containing the
identifier, approach and provenance. Commands, delegated briefs and resume instructions carry the same
reference. Compare it with attributable records and other supplied references. Divergent references require
reconciliation. This works across hosts without common storage. An isolated command cannot detect a conflicting
reference it never receives. It assumes one intake authority and recoverable handoffs, with no authentication
requirement.

For both options, recover older work from uniquely attributable conclusive evidence. If it is absent, ask the
user to confirm the historical fact. A missing record never establishes adaptive development. Prefer A if
stable metadata exists and B if a single Host issues references and handoffs preserve them. Both keep
devkit-adaptive, the shared default, independent checks and integration protections. Neither needs migration,
history or secrets. Neither permits an automatic switch or mixed execution.

## Planning disposition

- A lacks context. The registry in `CAP-COLL-work-scope-registry` §2 tracks scope for SDD creation and
  cleanup. It cannot identify every session or pre-Unit request. The mutable current context of
  `CAP-DLV-adaptive-development` describes the product. Adding universal storage would introduce a second
  lifecycle and require coordinating cleanup with every caller. No existing rule forced a choice between two
  equivalent stores.
- B is adopted. Its single-issuer condition fits the Host. Matching the reference against an independently
  identified active task catches accidental cross-task reuse. Its limit on detecting unseen references remains.
- Adopt conclusive historical evidence and user confirmation of the original approach. A disagreement stays
  unresolved until attribution is corrected. No confirmation changes a known choice.
