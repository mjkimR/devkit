---
reconcile_id: REC-orchestration-guidance
status: pending
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-orchestration-stance-as-docs-skill.md
    resolution: modified
  - file: docs/decisions/2026-12/20261208-skill-context-prerequisite-switch.md
    resolution: modified
formal_docs:
  design: "none: DESIGN-spec-wave-execution covers wave verification and recovery, which this spec leaves to PROP-wave-verification-tiers, and mentions neither delegation stance nor parallel launch; no design document describes skill prerequisite insertion or guidance-block rendering"
  domain: "none: DOMAIN-bundle-selection-and-installation names no individual skill and gains no concept; the switch is an asset attribute inside the existing manifest concept, not a new entity or relation"
  operations: "none: OPS-spec-wave-recovery covers wave recovery, unchanged here; the switch adds no refusal or recovery path beyond the existing BUNDLE_INVALID manifest error"
---

# Reconcile: `SPEC-orchestration-guidance`

## Targets

| Target | Change | Source |
| --- | --- | --- |
| `CAP-DOCS-document-model` | "Document asset distribution" inventory gains the model-invocable `orchestration` skill; new current rules 3-5 `#orchestration-skill`, `#orchestration-skill-wording`, `#orchestration-skill-scope`; entrypoints gain `skills/orchestration/`. | `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/bundle.toml`, `skills/orchestration/SKILL.md`, `test_orchestration_skill.py` |
| `CAP-HARN-agent-guidance` | New current rule 14 `#orchestration-skill-as-base`. | The four spec bundle sources, `test_orchestration_base.py` |
| `CAP-DLV-adaptive-development` | Rule 12 `#coordinator-led-delegation` rewritten in place to the draft (cites `CAP-DOCS-document-model#orchestration-skill`); same name and ID. | adaptive-dev `AGENTS.md`, `skills/adaptive-dev/SKILL.md`, `test_adaptive_dev.py` |
| `CAP-DIST-manifest-spec` | "Asset Kinds" skill bullet gains `context_prerequisite`; the "Manifest Syntax" `review` entry shows it; new rule 1 `#skill-context-switch` at the end of "4. Validation". | `manifest.py`, `test_skill_invocation.py` |
| `CAP-DIST-agent-projections` | "Skill context prerequisite" bullet gains the opt-out exception; new `### Skill Context Opt-out` with rule 8 `#skill-context-opt-out`. | `inventory.py`, `test_guidance_block.py` |
| `CAP-DIST-context-and-playbooks` | "Skill Prerequisite": the insertion skips an opted-out skill; "a skill that opts out needs no load" (non-rule change). | `inventory.py` |
| `CAP-DIST-workspace-ownership` | Rule 6 `#host-guidance-block-root-agents-md`: "Context requirement" sub-bullet gains the opt-out sentence condition; every other sub-bullet unchanged. | `guidance_block.py`, `sync.py`, `test_guidance_block.py` |
| `ADR-orchestration-stance-as-docs-skill`, `ADR-skill-context-prerequisite-switch` | Reference repair only: each "the **<draft>** draft for `CAP-...` (planned)" citation now names the written rule ID. No decision changed. | this file |

## Blueprint deviations

- **Host guidance block with skill opt-out** lands as the extended "Context requirement" sub-bullet of the current
  rule `CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md`, keeping its name and ID: the draft's new
  name was needed only for the planned-replacement form, and the ID has four citations (three tests and
  `DOMAIN-override-lifecycle`). `ADR-skill-context-prerequisite-switch` cites that ID.
- All drafts land as current rules without `[planned]`: the spec delivers each whole.
- `CAP-DOCS-document-model` rules land as 3-5 after the existing rules 1-2, and `CAP-HARN-agent-guidance` as rule 14.
- Rule test lines name the exact test files (`test_orchestration_skill.py`, `test_orchestration_base.py`) instead of
  the blueprint's directories.
- `MAT-orchestration-layer-map` section 3 items 3 and 4 stay in narrowed form as spec-layer additions
  (plan.md section 2): `spec-orchestrate` keeps its per-unit field list (slug, activity, stage, worker state) and
  `spec-delegate` keeps "only the payload, with the actual change and intent" as role isolation; their generic parts
  ("conflicting files" in the split rule, "not the main session's narrative") are gone.
  `CAP-HARN-agent-guidance#orchestration-skill-as-base` forbids only the generic points, so both rules hold.

## Planned direction

The targets held no `[planned]` rule or `status: planned` frontmatter tied to this change before landing; no marker
was removed.

## Companion documents

`packages/devkit-docs/README.md` and `guides/install/bundle-recommendations.md` list the `orchestration` skill in
`docs:core`; the `devkit` bundle's `resource-kinds` instruction gains the bundle-author line on
`context_prerequisite = false`; `packages/devkit-dist/README.md` states the opt-out exception to the skill
prerequisite (reconcile-check-01 P3, a recorded scope extension of T-01).

## Open: `ARCH-08-2-resource-taxonomy`

reconcile-check-01 (P2): the `package-constitution` consumption line of `ARCH-08-2-resource-taxonomy` says, without
exception, that the agent MUST run `uv run devkit get-context <bundle>` before the first skill of the bundle; after
this change a skill whose manifest entry sets `context_prerequisite = false` needs no load
(`CAP-DIST-context-and-playbooks`, `CAP-DIST-workspace-ownership#host-guidance-block-root-agents-md`). The needed
edit gives that line the opt-out exception or defers it to `CAP-DIST-context-and-playbooks` section 2.
`docs/architecture/` is outside this Development's write scope (protected), so the edit is recorded as a problem in
the worker envelope for the Host; this record stays `pending` until it lands. Its other lines (scope deferred to
`CAP-DIST-context-and-playbooks`, "Bundle source files MUST NOT receive the prerequisite") still hold.

## Unaffected documents

- `ARCH-05-4-distribution-components` mentions invocation settings only in the
  template rendering order, which the switch does not change.
- `CAP-DLV-delivery-workflows` and `CAP-DLV-spec-bundles`: the wave rules are unchanged.
- `CAP-HARN-agent-guidance#one-pointer-in-agents-md`: the skill adds no root guidance line.
