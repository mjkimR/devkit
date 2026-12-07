---
id: PADR-living-spec-lifecycle-status
title: Living Spec documents share one lifecycle status
summary: For Living Spec kinds with diverging, partly unvalidated statuses, we give all seven one validated planned | active | retired vocabulary, retired terminal, liveness checks exempt for planned and retired, to support Doc-first design and retirement, accepting a one-time legacy migration.
proposal: PROP-living-spec-status-unification
supersedes: [ADR-formal-role-document-identities, ADR-ux-screens, ADR-planned-direction-placement]
status: draft
created_at: 2026-12-07
---

# [PADR-living-spec-lifecycle-status] Living Spec documents share one lifecycle status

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
liveness checks by nature), and lifting only liveness checks whose correction would rewrite history or invent
current behavior (selected).

## 4. Decision Outcome

Chosen: one `planned | active | retired` vocabulary, `retired` terminal, and liveness exemptions per check.

- Every capability, use case, UX, architecture, design, domain and operations document has status `planned`,
  `active` or `retired`; execution-workflow statuses belong to milestones, proposals and spec bundles only.
  → `CAP-DOCS-document-model` section 3.1 rule 10 (MUST).
- The fix-time and template default of every Living Spec kind is `planned`. → `CAP-DOCS-document-model` section 3.1
  rule 11 (MUST).
- `RULE-spec-format` validates the vocabulary on all seven kinds, checks architecture documents in every docs root,
  and rewrites the legacy values `deprecated` to `retired` and `draft` and `proposed` to `planned`.
  → `CAP-GOV-spec-rules` section 3.5 rules 1-4 (MUST).
- `retired` is terminal for every Living Spec kind: hidden from default list, search and evidence, resolvable, and
  still checked by the rules. → `CAP-DOCS-document-model` section 3.1 rule 12 (MUST).
- An `active` non-capability body describes current state only; unbuilt design is a separate `planned` document or
  a proposal or spec. → `CAP-DOCS-document-model` section 3.1 rule 13 (MUST).
- Every rule of a `planned` capability has the status a `planned` marker gives. → `CAP-DOCS-contract-evidence`
  section 3.4 rule 8 (MUST).
- `planned` lifts entrypoint existence and snapshot-deletion checks; `retired` keeps them, because removing an
  obsolete declaration is the cheap correction. → `CAP-TRACE-code-entrypoints` section 3.2 rule 5 (MUST).
- `planned` and `retired` documents are skipped by the command-existence check of `RULE-cli-contract`, read from
  frontmatter by `devkit_agt` without importing `devkit_docs`.
- A link with a retired end needs no reverse link. → `CAP-GOV-spec-rules` section 3.6 rule 1 (MUST).
- UX and use case agreement and coverage are checked only between documents of the same status, `active` or
  `planned`; retired documents keep only their structural checks. → `CAP-GOV-spec-rules` sections 3.15 rule 1 and
  3.16 rule 1 (MUST).
- Release handbook coverage omits `planned` and `retired` capabilities and use cases.
  → `CAP-DLV-release-handbook` section 3.2 rule 6 (MUST).
- The viewer hides retired documents of every Living Spec kind until Include retired is selected and labels the
  three statuses. → `CAP-VIEW-repository-viewer` section 4.5 rules 19-20 (MUST).

Supersedes in part `ADR-formal-role-document-identities`: the clause making draft/active/retired the strict role vocabulary.

Supersedes in part `ADR-ux-screens`: the UX statuses `draft`, `active` and `deprecated` with no terminal status.

Supersedes in part `ADR-planned-direction-placement`: clause 7, which admits marked rules as the only place unbuilt behavior is written in `docs/`; a `status: planned` Living Spec document is the other place.

`ADR-terminal-statuses-are-historical` stays in force; its follow-up adds `retired` of the four remaining Living Spec
kinds to the terminal table.

## 5. Consequences

- Good: Doc-first design can write a whole planned document without a proposal ID, and lint does not fail it for
  code or commands that do not exist yet.
- Good: retiring any Living Spec document works the same way and leaves default browsing.
- Bad: consumer projects with `deprecated`, `draft` or `proposed` values get reports until `devkit rules fix`
  rewrites them; `completed` and other values need a hand edit.
- Bad: a planned document's entrypoints and command citations are unchecked until it becomes `active`; the
  non-blocking drift notices of `MS-living-spec-status-simplification` cover the opposite drift.
- Follow-up: when a planned document's behavior is delivered, the delivering work sets it `active`, and its lifted
  checks apply again.

## 6. Confirmation

`RULE-spec-format`, `RULE-code-entrypoints`, `RULE-traceability-link`, `RULE-ux-links`, `RULE-ux-coverage` and
`RULE-cli-contract` tests in `packages/devkit-docs/tests/` and `packages/devkit/tests/`; the kind table tests in
`packages/devkit-docs/tests/unit/features/documents/`; `packages/devkit-spec/tests/integration/features/documents/test_terminal_history.py`;
`tools/devkit-dev/tests/integration/test_handbook_script.py`; the viewer frontend tests.
