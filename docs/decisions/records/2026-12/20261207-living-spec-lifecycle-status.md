---
id: ADR-living-spec-lifecycle-status
title: Living Spec documents share one lifecycle status
summary: For Living Spec kinds with diverging, partly unvalidated statuses, we give all seven one validated planned | active | retired vocabulary, retired terminal, liveness checks exempt for planned and retired, to support Doc-first design and retirement, accepting a one-time legacy migration.
proposal: SPEC-living-spec-status-unification
supersedes: [ADR-formal-role-document-identities, ADR-ux-screens, ADR-planned-direction-placement, ADR-review-rule-status, ADR-terminal-statuses-are-historical]
status: accepted
created_at: 2026-12-07
---

# [ADR-living-spec-lifecycle-status] Living Spec documents share one lifecycle status

Superseded in part by `ADR-invariant-documents`: the clauses that list the seven kinds with the statuses `planned`, `active` and `retired`; invariant documents join them.

Superseded in part by `ADR-viewer-reduction`: the viewer's hiding of retired documents until Include retired is selected.

## 1. Context & Problem Statement

The seven Living Spec kinds declare three different status vocabularies: capabilities and UX documents
`draft | active | deprecated`, use cases `proposed | active | completed | deprecated` (templates only), and design,
domain and operations documents an exact `draft | active | retired` (`ADR-formal-role-document-identities`).
`RULE-spec-format` checks the values only for the last three and does not check architecture documents at all,
although `CAP-DOCS-namespaces` says it does. Only design, domain and operations have a terminal status
(`ADR-terminal-statuses-are-historical`), so a retired capability or use case stays in default `devkit docs list`,
search and `devkit docs evidence`. No governance rule reads status: a document describing behavior not built yet is
held to the liveness checks of current behavior (entrypoint existence, cited `devkit` commands, use case and screen
agreement), so the Living Spec can state unbuilt direction only as planned capability rules
(`ADR-planned-direction-placement` clause 7). `MS-living-spec-status-simplification` asks for Doc-first design:
whole documents that describe a planned state.

## 2. Decision Drivers

- One vocabulary an agent can read the same way on every Living Spec kind.
- A status separates document lifecycle from execution workflow, which work documents own.
- Retired documents leave default browsing as other settled documents do, with their IDs resolvable.
- Lint keeps checking every document; a status lifts only the checks whose premise it makes false.
- `devkit-docs` stays workflow-neutral: no rule reads proposals or specs to decide a status.
- Low migration cost for consumer projects.

## 3. Considered Options

- **`planned | active | retired` for all seven kinds, `draft` folded into `planned` (selected)**: one meaning per
  value; a document under authoring is a work artifact, not a Living Spec state. Costs a rewrite of `draft` values.
- **`draft | planned | active | retired`**: keeps today's role default, but `draft` and `planned` both mean "not
  built" and differ only in agreement, which the base convention already settles (the base carries only accepted
  direction).
- **Keep per-kind vocabularies and add `retired` to the terminal table only**: smallest change, but leaves
  capabilities, use cases and architecture unvalidated and gives no Doc-first state.

Exemptions were weighed per check: lifting every check for `planned` and `retired` documents (rejected: a status
would hide structural and reference defects), lifting none (rejected: unbuilt and historical documents fail
liveness checks by nature), and lifting only checks whose correction would rewrite the narrative of a non-active
document or state unbuilt behavior as current (selected). Entrypoints are navigation metadata that `devkit docs list
--file` reads, not narrative, so a retired document keeps their checks.

Legacy values were weighed: rewriting `draft` and `proposed` to `planned` automatically (rejected: these were
unchecked template and fix defaults, so a built document may carry them, and `planned` would silently lift its
checks), no automatic rewrite at all (rejected: `deprecated` and case variants have one safe target, so hand edits
add cost without a choice), and rewriting only `deprecated` to `retired` while reporting `draft` and `proposed` for a
hand choice between `planned` and `active` (selected).

## 4. Decision Outcome

Chosen: one `planned | active | retired` vocabulary, `retired` terminal, and exemptions per check.

- Every capability, use case, UX, architecture, design, domain and operations document has status `planned`,
  `active` or `retired`; status-aware behavior compares it trimmed and case-insensitively; execution-workflow
  statuses belong to milestones, proposals and spec bundles only. → `CAP-DOCS-document-model#living-spec-status`
  (MUST).
- The fix-time default of every Living Spec kind is `planned`, and so is each Living Spec template's status.
  → `CAP-GOV-spec-rules#living-spec-missing-status` (MUST).
- `RULE-spec-format` validates the vocabulary on all seven kinds and checks architecture documents in every docs
  root without the formal role checks. Its fix rewrites `deprecated` to `retired` and lower-cases case variants;
  `draft` and `proposed` are reported for a hand choice between `planned` and `active`.
  → `CAP-GOV-spec-rules#living-spec-status-values`, `CAP-GOV-spec-rules#legacy-status-fix`,
  `CAP-GOV-spec-rules#living-spec-missing-status` and `CAP-GOV-spec-rules#architecture-in-scope` (MUST).
- `retired` is terminal for every Living Spec kind: hidden from default list, search and evidence, resolvable, and
  still checked by the rules except where a rule names a status it does not check.
  → `CAP-DOCS-document-model#terminal-statuses` (MUST).
- An `active` non-capability body describes current state only. A work unit keeps drafts of new use cases, UX
  documents and other non-capability documents in its `target-docs.md` or `spec.md`, as
  `ADR-planned-direction-placement` and `ADR-ux-screens` decide; a `status: planned` document in `docs/` is written by
  Doc-first authoring outside a work unit.
- Every rule of a `planned` capability has the status a `planned` marker gives, before its marker and tests are
  read. → `CAP-DOCS-contract-evidence#planned-capability` (MUST).
- `planned` lifts entrypoint existence and snapshot-deletion checks; `retired` keeps them.
  → `CAP-TRACE-code-entrypoints#planned-entrypoints` (MUST).
- `planned` and `retired` Markdown files are skipped by the command-existence check of `RULE-cli-contract`, read from
  frontmatter by `devkit_agt` without importing `devkit_docs`; a file whose frontmatter is malformed or whose status
  is no string is checked.
- A link with a retired end needs no reverse link. → `CAP-GOV-spec-rules#retired-links` (MUST).
- Between a UX document and a use case of different statuses, or with a retired end, only the cross-document
  agreement checks are lifted: step citation, terminal and reachability; reference and structural checks stay.
  → `CAP-GOV-spec-rules#agreement-by-status` and `CAP-GOV-spec-rules#coverage-by-status` (MUST).
- Release handbook coverage omits `planned` and `retired` capabilities and use cases.
  → `CAP-DLV-release-handbook#coverage` (MUST).
- The viewer hides retired documents of every Living Spec kind until Include retired is selected and labels the
  three statuses. → `CAP-VIEW-repository-viewer#living-spec-status-labels`
  (MUST).

Supersedes in part `ADR-formal-role-document-identities`: the clause making draft/active/retired the strict role vocabulary.

Supersedes in part `ADR-ux-screens`: the UX statuses `draft`, `active` and `deprecated` with no terminal status.

Supersedes in part `ADR-planned-direction-placement`: clause 7, which admits marked rules as the only place unbuilt behavior is written in `docs/`; a `status: planned` Living Spec document is the other place.

Supersedes in part `ADR-review-rule-status`: clause 3, the inputs of a rule's status; a rule of a `planned` capability is `planned` before its marker and tests are read.

Supersedes in part `ADR-terminal-statuses-are-historical`: the clause that the rules keep checking terminal-status documents on every run; a rule may name a status whose documents it does not check.

Adding `retired` of the four remaining Living Spec kinds to the terminal table is the follow-up
`ADR-terminal-statuses-are-historical` already names.

## 5. Consequences

- Good: Doc-first design can write a whole planned document without a proposal ID, and lint does not fail it for
  code or commands that do not exist yet.
- Good: retiring any Living Spec document works the same way and leaves default browsing.
- Bad: consumer projects with `draft`, `proposed` or other legacy values get reports they resolve by hand, choosing
  `planned` or `active`; only `deprecated` and case variants are rewritten.
- Bad: a planned document's entrypoints and command citations are unchecked until it becomes `active`; the
  non-blocking drift notices of `MS-living-spec-status-simplification` cover the opposite drift.
- Follow-up: when a planned document's behavior is delivered, the delivering work sets it `active`, and its lifted
  checks apply again.

## 6. Confirmation

`RULE-spec-format`, `RULE-code-entrypoints`, `RULE-traceability-link`, `RULE-ux-links`, `RULE-ux-coverage` and
`RULE-cli-contract` tests in `packages/devkit-docs/tests/`, the rule-local tests under
`packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/rules/` and `packages/devkit/tests/`; the kind table tests in
`packages/devkit-docs/tests/unit/features/documents/`;
`packages/devkit-docs/tests/integration/features/documents/test_terminal_history.py`;
`tools/devkit-dev/tests/integration/test_handbook_script.py`; the viewer frontend tests. The current-state body
clause: review only.
