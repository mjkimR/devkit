---
reconcile_id: REC-shorten-spec-rule-packaging
status: resolved
targets:
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
    resolution: modified
formal_docs:
  design: "none: Section 4.3 preserves the loader and package implementation."
  domain: "none: All rule identifiers and bundle names are unchanged."
  operations: "none: The testing commands and their isolation guarantees are unchanged."
---

# Rule packaging reference

At `a400d3f55`, `CAP-GOV-spec-rules` section 4.3 retains the package owners, instruction
mappings, subclass deployment and isolated testing steps. The text outside that section
matches the original. No new code entrypoints, planned changes or deferred work.
