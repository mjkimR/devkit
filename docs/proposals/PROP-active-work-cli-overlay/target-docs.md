---
id: PROP-active-work-cli-overlay-target
title: Active-work overlay target blueprint
summary: "Plans the Living Spec changes for the devkit.docs.active_work extension point, its devkit-spec provider, devkit docs show on document IDs and devkit docs list --active-work, with their output, codes, architecture and decision updates."
status: draft
proposal: PROP-active-work-cli-overlay
created_at: 2026-12-07
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: docs/decisions/2026-12/20261204-rule-show.md
---

# [PROP-active-work-cli-overlay-target] Active-work overlay target blueprint

This is the future contract for `PROP-active-work-cli-overlay`. The planned rules are written:
`CAP-DOCS-document-lookup` section 3.7 rules 1-7, `CAP-DOCS-contract-evidence` section 3.5 rules 9-13,
`CAP-DLV-proposal-planning` section 3 rules 18-21 and `CAP-DLV-spec-bundles` section 3 rule 10. The rest below is the
non-rule change Development makes.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| Which work is changing a capability | Read `[planned: <ID>]` markers in the shared file, or open each `plan-*`/`dev-*` branch | `devkit docs show <CAP ID>`: one `[ACTIVE_WORK: ...]` line per proposal or spec, base and activity branches |
| The same for one rule | `devkit docs show <CAP ID>#<slug>` shows only the rule's own marker | The rule lookup adds its capability's active-work lines |
| Documents under change | None | `devkit docs list --active-work [KIND]...` |
| `devkit docs show <CAP ID>` | `ARGUMENT_INVALID` | A document lookup, no evidence collection |
| A broad `boundaries.owns` prefix | n/a | Matches nothing; only declared targets and exact owned files match |

## `CAP-DOCS-document-lookup`

- When rules 1-7 land: section 3.7 keeps them unmarked. Frontmatter `summary`, section 1 and section 2 In-Scope name
  the active-work overlay and `list --active-work`; section 2 Out-of-Scope keeps the computation of work items with the
  provider's owner (`CAP-DLV-proposal-planning`, `CAP-DLV-spec-bundles`).
- Section 3.4 rule 2 lists the `--active-work` filter beside the others; rule 4 adds the line field `active_work`
  (comma-separated work IDs, after the overlay fields) on lines of `list --active-work` only.
- Section 3.5 rules 3 and 4: `[NEXT_CMD: ...]` and `[HISTORY_CMD: ...]` repeat `--active-work` when given.
- Section 4.1: add `devkit docs list capability --active-work`. Section 4.2: the `list` line shape gains
  `active_work=` only with the option. Section 4.3 `list` row: records gain `active_work` (a list of
  `{"id", "kind", "status", "ref", "via"}`, `ref` `null` for the current checkout) only with the option.
- Section 4.5: widen the `DOCS_OVERLAY_FAILED` row to `list` and `show` and to a `devkit.docs.active_work` provider
  that failed to load, raised or returned a malformed result (3.7 rule 4); add `DOCS_ACTIVE_WORK_PARTIAL`
  (`NOTICE`, `devkit_docs.base.errors.ActiveWorkPartialNotice`): `list --active-work` and `show`, a provider skipped
  sources (3.7 rule 5); `[DETAIL]` lists `<source>: <reason>`; the exit code is unchanged, also under `--strict`.
- Section 3.6 rule 7 ("Display only") stays: the status overlay is unchanged and separate from the active-work
  overlay.

## `CAP-DOCS-contract-evidence`

- When rules 9 and 10 land: delete **Rule arguments only** and **One collection per call** and rename the
  replacements to them (rule IDs `rule-arguments-only` and `one-collection-per-call` stay); keep rules 11-13 under their
  names.
- Frontmatter `summary`, section 1 and section 2 In-Scope: `show` takes rule and Living Spec document IDs and reports
  active work.
- Section 4.2: `devkit docs show <ID>... [-w ROOT] [--format text|json] [-q] [-v] [--strict]`, `<ID>` a rule ID or a
  Living Spec document ID.
- Section 4.4: add
  `[DOCUMENT_SHOW: <document ID> kind=<kind> status=<status> path=<path> title="<title>"]` (with `alias=<alias>`
  when the argument was one) for each document argument, then
  `[ACTIVE_WORK: <document ID> work=<PROP or SPEC ID> kind=proposal|spec status=<status> ref=<branch|-> via=targets|reconcile|owns]`
  per item of each named document and of each rule's capability (`via` that of the item's path that matched the
  document), once per document, documents in first-argument
  order; all result lines precede the summary, which becomes
  `[RULE_SHOW: rules=<n> documents=<n> collected=<n|-> head=<commit|->]`. A document without active work prints no
  `[ACTIVE_WORK: ...]` line. Without a rule argument `collected` is `-`.
- Section 4.5: `show --format json` gains `"documents": [{"id", "kind", "status", "path", "title", "alias"}]` and
  `"active_work": {"<document ID>": [{"id", "kind", "status", "ref", "via"}]}`, both always present (empty when none).
- Section 4.6: a document-only call exits `0` without collection.
- Section 4.7: `ARGUMENT_INVALID` for `show` names a document of a kind outside rule 9 instead of a capability or
  other document ID; add the `DOCS_OVERLAY_FAILED` and `DOCS_ACTIVE_WORK_PARTIAL` rows for `show`
  (`CAP-DOCS-document-lookup` 4.5).
- Section 5: add a document lookup example: `uv run devkit docs show CAP-A-x` with one `[ACTIVE_WORK: ...]` line.

## `CAP-DLV-proposal-planning`

- When rules 18-21 land: section 2 In-Scope names the active-work provider; section 4.11 (Library) names the
  provider entry point `spec = devkit_spec.features.scope.<module>:active_work` in the group
  `devkit.docs.active_work` (module named by Development within `devkit_spec.features.scope`).
- Rule 10 stays: the status overlay keeps showing a draft proposal under Planning as `reviewing` in `list`.

## `CAP-DLV-spec-bundles`

- When rule 10 lands: section 2 In-Scope adds that open spec units are reported as active work.

## `ARCH-04-1-ecosystem-boundaries` and `ARCH-05-2-components`

- `ARCH-04-1-ecosystem-boundaries` section 3 table, `devkit-docs` row: "the `devkit.docs.status_overlay` and
  `devkit.docs.active_work` extension points".
- `ARCH-05-2-components`: the entry-point group list and the diagram edge add `devkit.docs.active_work`; the
  paragraph ending "only through the `devkit.docs.status_overlay` entry-point group" adds that delivery work reaches
  `devkit docs show` and `list --active-work` only through `devkit.docs.active_work`.
- No feature edge changes: devkit-spec's provider lives in `devkit_spec.features.scope`, which already depends on
  `devkit_docs.features.documents`, `devkit_spec.features.policy` and `devkit_spec.features.proposals`; the
  devkit-docs contract lives in `devkit_docs.features.documents`, which `evidence` already depends on. A
  `public_modules` entry in `.devkit/architecture.toml` is added only if the provider imports a devkit-docs module
  outside the package's feature `__init__` exports.

## Decisions

- `PADR-active-work-overlay` is promoted at handoff. `ADR-rule-show` gains one line below its heading repeating the
  PADR's `Supersedes in part` statement, naming the promoted ADR; it stays `accepted`.

## Other synchronized text

- `packages/devkit-docs/README.md`: name the `devkit.docs.active_work` entry point beside
  `devkit.docs.status_overlay`, and `devkit docs show` on document IDs.

## Design, domain and operations impact

- Design: no `DESIGN` document covers document lookup or scope collection (`devkit docs list design`: three, for
  distribution file replacement, proposal handoff and workflow stage evaluation); the provider reuses the scope
  observation mechanism without changing it, so none is affected or created.
- Domain: `DOMAIN-delivery-relationships` relates proposals, specs and their branches; the overlay reads those
  relations and adds no entity, state or transition, so it is unaffected.
- Operations: no `OPS` document routes document lookup; the new notice and widened warning carry their own
  `[ACTION]`, so none is affected or created.
