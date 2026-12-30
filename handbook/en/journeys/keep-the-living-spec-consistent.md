---
sources:
  CAP-DOCS-document-model: 2256821eb03e9c7fe2173f56835a5c35cd0468ef
  CAP-DOCS-namespaces: c8289a411a7cc599c4af67087ebfd298dc6b9d6d
  CAP-GATE-commit-gates: ea12b181971a89f6970341371b0af1df2a470f1c
  CAP-GOV-spec-rules: 03f9a6b53b1f069a887f2be0db0740e960f85037
  CAP-TRACE-code-entrypoints: b1f8aee2f2162c4966a14f45d8e4f9160904246c
  UC-keep-the-living-spec-consistent: 1e25a2213d46438a89fd2f7f2ef3d04ca56fc47f
title: Keep the Living Spec consistent
---

# Keep the Living Spec consistent

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

After editing a document or moving code, check both ends of the references you changed. The [governance rules](../areas/governance.md) check structure. To compare the claims with actual behavior, [request a maintenance sweep](run-a-maintenance-sweep.md).

## Check and repair

1. With the `docs` bundle selected, run `uv run devkit sync` to deploy its rules. The `development` bundle adds SDD lifecycle checks. Select it with `uv run devkit add development`.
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

Queued requests and Adaptive workspaces keep identity, namespace and reference checks. They skip the formal heading,
plan, coverage and lifecycle requirements. If their ownership markers conflict or are malformed, the rules report
the conflict and keep the applicable formal checks. Correct the markers yourself, because a fix never invents them.

If a lifecycle check still reports a file after you remove a workflow binding, inspect the previous snapshot.
The check also uses that snapshot to identify the unit that owned the file. Removing the binding alone
does not retire the unit.

## Check what is live

A `[planned]` rule describes intended behavior. At milestone close, with the `development` bundle synchronized, run `uv run devkit rules check -p hygiene` and review `SPEC_PLANNED_INVENTORY` for work that already shipped. Record obsolete markers for follow-up. This notice leaves the milestone decision with the reviewer.

## Sources

- [CAP-DOCS-document-model](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-model.md)
- [CAP-DOCS-namespaces](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-namespaces.md)
- [CAP-GATE-commit-gates](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/gate/CAP-GATE-commit-gates.md)
- [CAP-GOV-spec-rules](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/governance/CAP-GOV-spec-rules.md)
- [CAP-TRACE-code-entrypoints](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/traceability/CAP-TRACE-code-entrypoints.md)
- [UC-keep-the-living-spec-consistent](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/governance/UC-keep-the-living-spec-consistent.md)
