---
reconcile_id: REC-context-corrections
status: resolved
targets:
  - file: docs/behavior/capabilities/distribution/CAP-DIST-working-context.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/usecases/delivery/UC-route-development-intent.md
    resolution: modified
  - file: docs/system/designs/distribution/DESIGN-working-context/design.md
    resolution: modified
  - file: docs/system/domain/delivery/DOMAIN-delivery-relationships.md
    resolution: modified
  - file: docs/reference/development/reference/distribution.md
    resolution: modified
related_designs: [DESIGN-working-context]
related_domains: [DOMAIN-delivery-relationships]
formal_docs:
  operations: "none: ContextStore retains the same failure modes and remedies. No change to hooks, search, sync behavior or wave recovery."
---

# Correction coverage

- AC-01/02. `CAP-DIST-working-context` and the distribution reference describe the project CLI,
  explicit target and effective reminder. The CLI and linked checkout tests cover first read, preview,
  confirmed and tag views, privacy and a late checkpoint. Existing v1 access stays confirmed only.
- AC-03. `DESIGN-working-context` describes WorkingContext and ContextStore validation, slot locking
  and the optional correction object. `DOMAIN-delivery-relationships` describes the revision change
  and unchanged authority. The race and replacement tests cover the two examples.
- AC-04/05. `CAP-HARN-agent-guidance` and `UC-route-development-intent` reflect guidance from
  development/AGENTS.md, both delegation references and context/working-context.md. The source and
  installed bundle checks cover available paths. See `PLAN-context-corrections` §7 for limits of observation.
- Reviewed `PROP-context-corrections-target` against all six targets. No planned marker changes,
  new terms, ADR, model transition, shared workflow state, architecture change or deferred task.
  Keep the project CLI, WorkingContext, ContextStore and existing bundle routes as entrypoints.
  Models, test files and package READMEs are supporting detail.
