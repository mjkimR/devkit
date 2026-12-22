---
sources:
  CAP-DOCS-document-model: 26f84c139faeae72801e291a57b2cda4c56ad91a
  CAP-DOCS-namespaces: 70df69e04ebc6f2893cb8beb5eff4bf89388d7d0
  CAP-GATE-commit-gates: 6dcf25e2cbd00c5f24cee377edf6fc5f627b70bf
  CAP-GOV-spec-rules: fdfa872d0f6130afd23e09f8d744387d3f041dfd
  CAP-TRACE-code-entrypoints: 10a504f754b6e1c134460d9283487d6fcf8d250f
  UC-keep-the-living-spec-consistent: b226e249b3124dc7f9461f1089511ad9c8d4b924
title: Keep the Living Spec consistent
---

# Keep the Living Spec consistent

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `334f10096f62`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

After editing a document or moving code, check both ends of the references you changed. The [governance rules](../areas/governance.md) check structure. To compare the claims with actual behavior, [request a maintenance sweep](run-a-maintenance-sweep.md).

## Check and repair

1. With the `docs` bundle selected, run `uv run devkit sync` to deploy its rules. The `spec` bundle adds SDD lifecycle checks.
2. Run `uv run devkit rules check docs/`. Use `uv run devkit rules explain RULE-document-reference` to interpret a reference error.
3. For `status=fixable`, preview `uv run devkit rules fix --dry-run docs/`, then apply `uv run devkit rules fix docs/`. An alias can resolve to its canonical ID. A reference to an unknown ID stays open until you correct it.
4. Review the diff and run `uv run devkit rules check`. Stage the related edits together. The [commit gate](../areas/gate.md) checks the index. CI checks the committed branch against its merge base.

## Resolve failures that cross files

| Finding | What to check |
| --- | --- |
| `RULE-traceability-link` | A use case and capability point to one another. A fix can append a missing reverse ID unless either end is retired |
| `RULE-code-entrypoints` | If you delete code, update every applicable declaration, even in a retired design. Paths start at the workspace root even for package documents. Planned documents can point to files that do not yet exist |
| `RULE-id-convention` | When moving a design, domain or operations document, move its supporting files with it. A snapshot can report files left without their parent |
| `RULE-reconcile-contract` | Stage each modified document with its record. When first marking a record resolved, account for design, domain and operations with related IDs or a specific reason each role is unaffected |

A `DOCS_CONFIG_INVALID` error stops evaluation. Check `[tool.docs]` and the registered namespaces first. Under adaptive development, document rules still apply. Lifecycle checks cover retained SDD workflow units. `SDD_LIFECYCLE_INACTIVE` records an omission when none applies.

If a lifecycle check still reports a file after you remove a workflow binding, inspect the previous snapshot.
The check also uses that snapshot to identify the unit that owned the file. Removing the binding alone
does not retire the unit.

## Check what is live

A `[planned]` rule describes intended behavior. At milestone close, run `uv run devkit rules check -p hygiene` and review `SPEC_PLANNED_INVENTORY` for work that already shipped. Record obsolete markers for follow-up. This notice leaves the milestone decision with the reviewer.

## Sources

- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/documents/CAP-DOCS-document-model.md)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/documents/CAP-DOCS-namespaces.md)
- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/gate/CAP-GATE-commit-gates.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/governance/CAP-GOV-spec-rules.md)
- [CAP-TRACE-code-entrypoints](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md)
- [UC-keep-the-living-spec-consistent](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/governance/UC-keep-the-living-spec-consistent.md)
