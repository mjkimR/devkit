---
reconcile_id: REC-adaptive-shared-worktree
status: resolved
targets:
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-kernel.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-orchestration-stance-as-docs-skill.md
    resolution: modified
  - file: docs/decisions/2026-11/20261102-adaptive-development-and-research.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/decisions/2026-11/20261106-skill-local-swarm-roles.md
    resolution: modified
  - file: docs/decisions/2026-11/20261106-worktree-isolated-parallel-workers.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-adaptive-assignment-commands.md
    resolution: modified
  - file: docs/decisions/2026-11/20261110-adaptive-requires-document-system.md
    resolution: modified
  - file: docs/decisions/2026-11/20261113-coordinator-led-adaptive-delegation.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-adaptive-doc-first-direction.md
    resolution: modified
  - file: docs/decisions/2026-12/20261207-spec-worktree-orchestrator.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-adaptive-check-tiers.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-adaptive-extension-points.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-adaptive-kernel-recast.md
    resolution: modified
  - file: docs/decisions/2026-12/20261214-adaptive-batch-sequence.md
    resolution: modified
  - file: docs/decisions/2026-12/20261218-adaptive-trial-evidence.md
    resolution: modified
  - file: docs/decisions/2026-12/20261218-adaptive-trial-selection.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-adaptive-single-trial.md
    resolution: modified
  - file: docs/decisions/2026-12/20261222-adaptive-steering.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-adaptive-host-discretion.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-lead-shared-worktree.md
    resolution: modified
  - file: docs/decisions/2026-12/20261224-leads-on-request.md
    resolution: modified
  - file: docs/designs/delivery/DESIGN-adaptive-extension-schema/design.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/usecases/delivery/UC-extend-adaptive-development.md
    resolution: modified
related_designs: [DESIGN-adaptive-extension-schema]
formal_docs:
  domain: "none: docs/domain/ states no adaptive orchestration rule; the changed terms live in the glossary, which is a target."
  operations: "none: no recovery step or operator action changes."
---

# Reconciliation for `SPEC-adaptive-shared-worktree`

| Criterion | Rules |
| --- | --- |
| AC-01 | `CAP-DLV-adaptive-development#host-discretion`, `CAP-DLV-adaptive-development#leads-on-request` |
| AC-02 | `CAP-DLV-adaptive-development#one-writer-per-file`, `CAP-DLV-adaptive-development#one-committer-per-shared-worktree`, `CAP-DLV-adaptive-development#unfinished-work-kept`, `CAP-DLV-adaptive-development#role-boundaries` |
| AC-03 | `CAP-DLV-adaptive-kernel#shared-worktree-attribution`, `CAP-DLV-adaptive-kernel#scope-overlap` |
| AC-04 | `ADR-adaptive-host-discretion` |
| AC-05 | `CAP-DLV-adaptive-development#verified-landing`, `CAP-DLV-adaptive-development#truthful-verification` |

- `ADR-adaptive-host-discretion` supersedes seven decisions in whole and named clauses of ten more.
- Citations of removed rules in older decisions lose their trace; renamed rules are cited by their new slug.
- The glossary entries for the task tier, batch tier, batch sequence and lead follow the new meaning.
- Choosing probes and changing strategy after repeated failures become recommendations. Reporting a probe with its
  expected signal and actual outcome stays required.
- The existing entrypoints cover the changed files. No planned rule, source feedback or deferred work applies.
