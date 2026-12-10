---
reconcile_id: REC-maintenance-sweep-checklists
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-maintenance-sweep.md
    resolution: modified
  - file: docs/usecases/governance/UC-run-a-maintenance-sweep.md
    resolution: modified
formal_docs:
  design: "none: no DESIGN document describes the maintenance playbooks; the change is Markdown checklist content in one bundle"
  domain: "none: no domain term is introduced or renamed; CLI surface, usage evidence and confidence tier stay playbook-local wording"
  operations: "none: no runbook, deployment or operational procedure changes; the playbook runs on demand in a consumer repository"
---

# Reconcile: `SPEC-maintenance-sweep-checklists`

## Living Spec changes

- `CAP-DLV-maintenance-sweep`: summary, §1 and In-Scope list the CLI surface area and `references/cli-surface.md`;
  rule 1 names five references; rule 10 caps the total at 36864 bytes; new rule 11 **CLI surface** states the removal
  contract (qualified-path usage search, every evidence class checked, Low with every class clean, contract change,
  separate confirmation for "no usage data"), tested by
  `packages/devkit-catalog/tests/integration/bundles/test_sweep_playbook.py`; §4 lists the five areas in run order,
  CLI surface first, and refactor's surfaces as `code` and `guidance`.
- `UC-run-a-maintenance-sweep`: summary lists CLI surface; step 2 detects which areas apply and records the intake with
  its baseline check.

## Unchanged documents

- `ADR-maintenance-sweep`: no Decision Outcome clause fixes the number of areas or the size; "one router with four
  checklists" (Considered Options) and "about 25 KB" (Consequences) describe the context of the decision and stay as
  history (spec assumption 3). No new ADR.
- `CAP-HARN-command-design` names `CAP-DLV-maintenance-sweep` as the owner of requested cleanup of existing
  interfaces; still true with the CLI surface area, so unchanged.
- `docs/architecture/` (searched for "sweep"): `ARCH-04-delivery-strategy` names the sweep only as a work-item
  source and `ARCH-05-2-components` only its stale-planned-direction report; neither states the area list, order or
  size, so both are unaffected.
- Derived references kept in step outside `docs/`: `packages/devkit-catalog/README.md` and
  `guides/install/bundle-recommendations.md` list the CLI surface area.

## Entrypoints

`devkit spec entrypoints derive` proposed the playbook directory, its tests, the catalog README and the install guide
for both documents. None is applied: the capability already lists the router `SKILL.md` as its doorway and the use
case reaches it through the capability; the references are read from the router, and tests, READMEs and guides are
not entrypoints.

## Planned direction

The targets hold no `[planned]` rule and no `status: planned` frontmatter.

## Deferred work and source feedback

None: the spec carries no source feedback and defers nothing.
