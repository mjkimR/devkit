---
reconcile_id: REC-generic-subagents
status: resolved
targets:
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
    resolution: modified
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-workflow-orchestration.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-cli-and-output.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
    resolution: modified
  - file: docs/architecture/ARCH-05-4-distribution-components.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/development/reference/workflow.md
    resolution: modified
formal_docs:
  design: "none: no active design states subagent placement or role-to-contract resolution; DESIGN-workflow-stage-evaluation shows the [STAGE] line only, whose shape does not change"
  domain: "none: the change adds no domain term or entity; role files and generic subagents are distribution assets owned by capabilities"
  operations: "none: OPS-distribution-sync keeps its sync procedure; the identity and override migration is a release-note item"
---

# Reconcile: `SPEC-generic-subagents`

Blueprint: `PROP-generic-subagents-target`. Every target it lists is reflected; the rule drafts land as current
rules because the change delivers each of them.

## Targets

- `CAP-DIST-agent-projections`: "Shared General Subagent" became "Generic Development Subagents" with the four-subagent
  host table. Rules **Shared role worker** and **Role-file procedure** are replaced by **Generic subagents** and
  **Role-file assignment**; **Overlay precedence**, **Fixed variant limits**, **Bundle role files** and **Reviewer host
  settings** are new. Entrypoints name the four docs bundle sources instead of the devkit bundle's `role-worker`. The
  closing sentence names the `docs` bundle and the override split.
- `CAP-DIST-content-packages`: the `devkit` row ships no development asset.
- `CAP-DIST-sync-and-transactions`: the `[subagents.roles]` example names `docs:scout`, since `spec:scout` no longer
  exists and that entry would fail sync (review-01 finding 1).
- `CAP-DOCS-document-model`: "Document asset distribution" lists the generic subagents and the `doc-writer` role file;
  rules **Doc-writer role** and **Doc-writer route** are new. "The bundle introduces no SDD entry" stays true: no
  generic body loads spec context (checked by `test_distribution.py`).
- `CAP-DLV-delivery-roles`: rules **Spec role files** and **Spawn by role file** are new; §4.1 says a role file's
  subagent also receives the role file path (reconcile-check-01 finding 1); §4.1 describes role files on
  generic subagents, the role table gains a "Subagent" column, the implementer host table moved to
  `CAP-DIST-agent-projections`, the scout level names the generic `scout` and roles on one subagent share its level.
  Entrypoints name the role files instead of `subagents/implementer.md.jinja`.
- `CAP-DLV-workflow-orchestration`: the **Subagent roles** bullet adds bundle role files, role-file precedence, the
  two validation codes, the `roles_dir` overlay rule and the `subagent=` field.
- `CAP-DLV-cli-and-output`: the `[DELEGATE]` row adds `subagent=<name>`; the code table adds `ROLE_FILE_CONFLICT` and
  `ROLE_SUBAGENT_UNKNOWN` with their triggers; the JSON `delegate` example and the `validate --format json` paragraph
  carry the new key and codes.
- `CAP-HARN-agent-guidance`: **Context first** names spec role files and spec subagent contracts; the inventory lists
  the five spec subagents that stay and the `roles` document asset; the skill-local delegation paragraph cites
  `ADR-generic-subagents-in-docs-bundle` beside `ADR-role-worker-subagent`.
- `ARCH-04-1-ecosystem-boundaries`: rule 1 states that the distribution layer ships no development asset; the
  devkit-docs, devkit-spec and support-roles rows follow the target.
- `ARCH-05-4-distribution-components`: the `devkit` bundle is distribution guidance only; devkit-docs registers the
  `docs` bundle with the generic subagents.
- `docs/development/reference/distribution.md` §4: the `role-worker` row and sentence are gone; the paragraph names
  the `docs` bundle. `docs/development/reference/workflow.md`: the `roles_dir` comment names the overlay form.

Planned direction: none of the target documents holds a `[planned]` rule or `status: planned` frontmatter for this
change.

## Removed and moved paths

| Removed | Replacement |
| --- | --- |
| `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/subagents/role-worker.md` | `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/subagents/role-worker.md` (adds a Precedence section) |
| `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/subagents/{challenger,code-reviewer,reconcile-reviewer,ux-reviewer}.md` | `.../spec/bundle/roles/<role>.md` on `docs:reviewer` |
| `.../spec/bundle/subagents/scout.md` | `.../spec/bundle/roles/scout.md` on `docs:scout` |
| `.../spec/bundle/subagents/implementer.md.jinja` | `.../spec/bundle/roles/implementer.md` on `docs:implementer` |

Each role file keeps the former body; only the frontmatter changed to `role`, `subagent` and the former `skill`.

## Formal documents

- Design: none of `DESIGN-distribution-file-directory-replacement`, `DESIGN-proposal-handoff`,
  `DESIGN-spec-wave-execution` and `DESIGN-workflow-stage-evaluation` states subagent placement or role-to-contract
  resolution; the last shows `[STAGE: ... role=...]` only, whose shape is unchanged.
- Domain: no domain term or entity changes.
- Operations: `OPS-distribution-sync` keeps its procedure.

## Unaffected owners

- `ADR-role-worker-subagent`: gained its "Superseded in part" line at the Planning handoff (the base of this range),
  so this range does not change it; its pointers to `ADR-skill-local-research-roles` and
  `ADR-package-ownership-and-release-version` stay.
- `ARCH-08-2-resource-taxonomy`: defines the `agent-subagent` kind and the role-contract mechanism, no inventory.
- `CAP-DLV-deep-research`, `CAP-DLV-uiux-improvement`, `CAP-DLV-design-exploration`, `CAP-DLV-idea-discovery`: name
  `role-worker` and cite `CAP-DIST-agent-projections`, which keeps owning it.
- `CAP-DLV-workflow-envelopes`, `ADR-review-loop`: envelope kinds are unchanged.
- `CAP-DIST-manifest-spec`: its `source = "subagents/challenger.md"` line is a manifest-format example, not an
  inventory.

## Notes

- A project override of a removed subagent stays recorded and `devkit override list` names it; `devkit sync` reports
  no notice for it (`packages/devkit-dist/tests/integration/features/distribution/test_subagent_move.py`). Adding a
  sync notice needs a devkit-dist sync change outside this unit's scope; it is reported to the Host.
- The `devkit config` template help in
  `packages/devkit-dist/src/devkit_dist/features/distribution/services/installation/config.py` still shows
  `"spec:scout"` as the role override example; that source is outside this unit's write scope and is recorded as
  feedback `FB-config-role-override-example-names-removed-identity` for the Host.
- `guides/install/bundle-recommendations.md` (SDD row) and `packages/devkit-spec/README.md` say `docs:core` supplies
  writing instructions and document rules without adding that the spec role files run on its generic subagents
  (reconcile-check-01 finding 2, P3). The rows stay true but incomplete; both files are outside every task
  `_Boundary:` and the scope-extension annotation window has passed, so the addition is reported to the Host.
- Release notes carry the identity and override mapping of `PLAN-generic-subagents` §4.
