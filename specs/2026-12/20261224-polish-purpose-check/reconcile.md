---
reconcile_id: REC-polish-purpose-check
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
formal_docs:
  design: "none: only skill instructions and their tests change; no mechanism or stored format is added."
  domain: "none: no registered term, identity or lifecycle changes."
  operations: "none: no command, recovery step or operator action changes."
---

# Reconciliation for `SPEC-polish-purpose-check`

- AC-01, AC-02 and AC-03 are stated by the new rule `CAP-DIST-essential-bundle#skill-purpose-check`, which has a contract
  marker in `test_explicit_skills.py`.
- `#skill-polish-verification` still holds: a redesign stays unapplied, and a run gains no critique round or subagent.
- No accepted decision changes. The bundle README and the guides name `polish-skill` only, so they stay unchanged.
