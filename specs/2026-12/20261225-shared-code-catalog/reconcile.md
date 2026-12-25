---
reconcile_id: REC-shared-code-catalog
status: resolved
targets:
  - file: docs/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/architecture/ARCH-05-2-components.md
    resolution: modified
  - file: docs/architecture/ARCH-05-3-command-plugins.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
    resolution: modified
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/capabilities/harness/CAP-HARN-shared-code.md
    resolution: modified
  - file: docs/decisions/2026-12/20261210-prune-dist-cli-surface.md
    resolution: modified
  - file: docs/decisions/2026-12/20261225-function-copy-check.md
    resolution: modified
  - file: docs/decisions/2026-12/20261225-shared-code-map.md
    resolution: modified
  - file: docs/development/reference/README.md
    resolution: modified
  - file: docs/development/reference/distribution.md
    resolution: modified
  - file: docs/development/reference/shared.md
    resolution: modified
  - file: docs/materials/2026-12/20261225-shared-code-catalog/20261224-shared-code-catalog-evidence.md
    resolution: modified
  - file: docs/materials/2026-12/20261225-shared-code-catalog/20261224-shared-code-catalog-map-trial.md
    resolution: modified
  - file: docs/materials/2026-12/20261225-shared-code-catalog/20261224-shared-code-catalog-moonshot.md
    resolution: modified
  - file: docs/materials/2026-12/20261225-shared-code-catalog/20261224-shared-code-catalog-trial.md
    resolution: modified
  - file: docs/steering/glossary.md
    resolution: modified
  - file: guides/install/bundle-recommendations.md
    resolution: modified
  - file: packages/devkit-agt/README.md
    resolution: modified
formal_docs:
  design: "none: The marker grammar, the configuration and the output are the interface of CAP-HARN-shared-code section 4. The scan stores nothing, and the copy check uses the documented facts cache of the rules engine."
  domain: "none: The glossary defines the two new terms. No lifecycle or relationship between concepts arises, and no DOMAIN document names shared symbols."
  operations: "none: The command only reads, and the rules run in the existing check and gate commands. No recovery step or runbook changes."
---

# Reconciliation of `SPEC-shared-code-catalog`

No target held a planned rule or document that the change delivers. The change has no screens.

- `CAP-HARN-shared-code` is new and holds the 29 drafted rules. These differ from `target-docs.md` after the code and document reviews: rules 16 to 18
  bind SDD work only, rule 13 names visible markers, rule 20 covers the configuration, rule 21 covers nested `for` directories, rule 24 numbers names by scope and
  rule 27 names every reported case. `CAP-HARN-agent-guidance` rule 19 states the condition of the guidance.
- `CAP-HARN-agent-guidance` and `CAP-DLV-delivery-roles` gain the reuse decision of planners and leaf briefs as a duty of SDD work.
- `CAP-DLV-adaptive-development` gains it as a recommendation. `ADR-adaptive-host-discretion` landed during Development and allows a fixed limit only where
  breaking it surely wastes work, which a skipped look at the map does not.
- `CAP-DLV-maintenance-sweep` gains the owner, caller and order questions.
- `CAP-DIST-content-packages`, `ARCH-05-1-containers`, `ARCH-05-2-components` and `ARCH-05-3-command-plugins` name the command, the feature with its edge to
  `devkit_agt.features.rules`, the harness name and the preset.
- `ADR-shared-code-map` cites the written rule and states that the command name was used before. `ADR-function-copy-check` keeps its text.
  `ADR-prune-dist-cli-surface` points to the new use of the name. The materials of Planning moved to `docs/materials/` with the handoff.
- `UC-run-a-maintenance-sweep`: no change. Its steps and guarantees stay, and the questions belong to the checklist.
- `CAP-GOV-rules-engine` and `CAP-GOV-rule-authoring`: no change. The rules use the existing interface.
- `CAP-DLV-adaptive-kernel`: no change. `repository` moved within `devkit_adaptive` and keeps its result and its code.

## Deferred work

The marker review found three places that repeat a marked owner in different words. They are recorded as `FB-rewritten-shared-owners`.
