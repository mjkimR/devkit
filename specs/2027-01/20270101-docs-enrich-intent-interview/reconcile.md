---
reconcile_id: REC-docs-enrich-intent-interview
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
formal_docs:
  design: "none: The conversation in kit-docs-enrich sections 2 and 4 introduces no shared mechanism or stored state."
  domain: "none: Section 2 still requires an attributable human choice for later cases."
  operations: "none: The standalone review still runs from supplied evidence without a service or deployment change."
---

# Intent interview reconciliation

The existing skill entry in `CAP-DIST-essential-bundle` leads to the published instructions.
Rule 111 covers discovery in section 2 after source checks. Rules 112 through 114 and the interface
cover the ranked interview in section 4, including pruning and the first round. Rules 115 and 116
cover skips, partial answers and separate grants in sections 4 and 5. The contract tests in
`test_explicit_skills.py` check the published wording. The package README and installation
recommendations describe the optional exchange.

The skill owns its conversation steps. The decision standard, read-only fallback, package and
maintenance sweep are unchanged. No new domain term, persisted output, screen or operational procedure.
No planned rules in the target, waivers, deferred work or source feedback.
