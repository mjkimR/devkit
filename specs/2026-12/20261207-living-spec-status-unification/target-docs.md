---
id: PROP-living-spec-status-unification-target
title: Living Spec status unification target blueprint
summary: "Plans the Living Spec changes that give all seven Living Spec kinds one validated planned | active | retired status with retired terminal, per-check liveness exemptions, planned capability evidence, viewer labels and the legacy status migration."
status: draft
proposal: SPEC-living-spec-status-unification
created_at: 2026-12-07
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/documents/CAP-DOCS-contract-evidence.md
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/governance/CAP-GOV-spec-rules.md
  - file: docs/capabilities/traceability/CAP-TRACE-code-entrypoints.md
  - file: docs/capabilities/delivery/CAP-DLV-release-handbook.md
  - file: docs/capabilities/viewer/CAP-VIEW-repository-viewer.md
  - file: docs/usecases/documents/UC-find-the-right-documents.md
  - file: docs/ux/viewer/UX-browse-formal-documents.md
  - file: docs/development/reference/rules.md
  - file: docs/decisions/2026-12/20261204-review-rule-status.md
  - file: docs/decisions/2026-10/20261026-terminal-statuses-are-historical.md
  - file: docs/decisions/2026-11/20261116-formal-role-document-identities.md
  - file: docs/decisions/2026-11/20261102-ux-screens.md
  - file: docs/decisions/2026-12/20261204-planned-direction-placement.md
---

# [PROP-living-spec-status-unification-target] Living Spec status unification target blueprint

This is the future contract for `SPEC-living-spec-status-unification`; the decision is
`ADR-living-spec-lifecycle-status`. The planned rules are written: `CAP-DOCS-document-model` section 3.1 rules
10-11, `CAP-DOCS-contract-evidence` section 3.4 rule 8, `CAP-GOV-spec-rules` section 3.5 rules 1-4, section 3.6
rule 1, section 3.15 rule 1 and section 3.16 rule 1, `CAP-TRACE-code-entrypoints` section 3.2 rule 5,
`CAP-DLV-release-handbook` section 3.2 rule 6 and `CAP-VIEW-repository-viewer` section 4.5 rules 19-20. The rest
below is the non-rule change Development makes. Facts behind it: `docs/materials/2026-12/20261207-living-spec-status-unification/status-handling-inventory.md`.

## Before and after

| Need | Before | After |
| --- | --- | --- |
| Status of a capability, use case, UX or architecture document | Any non-blank string (architecture unchecked) | `planned`, `active` or `retired`, reported otherwise |
| Status of a design, domain or operations document | `draft`, `active` or `retired` | `planned`, `active` or `retired` |
| Status the fix or a template writes | `draft` (use case template `proposed`) | `planned` |
| A retired capability, use case, UX or architecture document | Listed, searched and counted by default evidence | Hidden unless `--history` or `--status retired`; resolvable; still checked |
| A whole document describing a design not built yet | Fails entrypoint, CLI citation and UX agreement checks | `status: planned`: those liveness checks are lifted, structure and references still checked |
| Unmarked rules of a planned capability in evidence | Computed from tests (`unverified` without one) | `planned` |
| Legacy `deprecated`, `draft`, `proposed` values | Accepted on capability, use case and UX | Reported; `devkit rules fix` rewrites `deprecated` to `retired`, `draft` and `proposed` are chosen by hand (`planned` or `active`) |

## Planned-rule landing

When the planned rules land, `spec-sync` removes the markers and:

- `CAP-DOCS-document-model`: deletes rule 8 **Terminal statuses** and moves rule 11 to its place under that name
  (rule ID `terminal-statuses` stays); rules 9 and 10 keep their numbers.
  Formal role schema (section 3.2): "Status MUST be exactly draft, active or retired, with draft the template/fix
  default" becomes a pointer to section 3.1 rule 10; "Retirement hides default browse/search" stays. The `ux` row
  paragraph drops "no terminal status (statuses `draft`, `active`, `deprecated`)" for "the Living Spec statuses and
  terminal `retired` of section 3.1". The kind table prose is unchanged (it already lists terminal statuses and the
  default status as row facts). The frontmatter `summary` names the unified Living Spec status. Section 4 interface
  table row `status`: "Lifecycle status (section 3.1 rule 10 for Living Spec kinds); ...".
- `CAP-DOCS-contract-evidence`: section 2 Out-of-Scope "The capability's lifecycle `status` (`draft`, `active`,
  `deprecated`)" becomes "(`planned`, `active`, `retired`)"; section 3.3 rule 4 already excludes terminal
  capabilities and needs no change; section 5 Example is unchanged. Rule 8's wording "the status a `planned` marker
  gives" names the status by reference, so it holds whichever of this proposal and `PROP-opt-in-contract-evidence`
  lands first; that proposal keeps the status token `planned`, and Development reconciles the wording only if a
  later change renames it.
- `CAP-DOCS-document-lookup`: the formal-role paragraph after the error table ("Their retired status is hidden by
  default ...") covers every Living Spec kind; the `--history` help text in
  `packages/devkit-docs/src/devkit_docs/features/documents/cli/commands.py` names `retired` Living Spec documents
  instead of design/domain/operations only. Section 3 `--history` bullet (the terminal status list) adds `retired`
  Living Spec documents. Prose only; no new rule.
- `CAP-GOV-spec-rules`: section 3.1 catalog rows of `RULE-spec-format` (status vocabulary, architecture documents,
  legacy fix), `RULE-code-entrypoints` (planned exemption), `RULE-traceability-link` (retired links),
  `RULE-ux-links` and `RULE-ux-coverage` (status pairing); section 3.5 lead and Scope add architecture documents and design, domain and
  operations documents, and its **Fix** bullet replaces `status: draft` with "the kind's default status (`planned` for
  Living Spec kinds and milestones, `open` for proposal feedback, `draft` otherwise)"; once delivered, rules 1-4
  stay as numbered rules of the section. Section 3.11 adds one sentence pointing to `CAP-TRACE-code-entrypoints`
  section 3.2 rule 5. Formal role validation: "exact draft/active/retired status" becomes "the Living Spec status of
  section 3.5 rule 1" and "Retired role nodes remain checked" stays.
- `CAP-TRACE-code-entrypoints`: the paragraph "Retired DESIGN nodes remain subject to liveness checks" generalizes
  to every retired entrypoint-bearing document.
- `CAP-DLV-release-handbook`: deletes rule 5 **Coverage** and renames rule 6 to it (rule ID `coverage` stays).
- `CAP-VIEW-repository-viewer`: deletes rule 4 **Retirement** and moves rule 19 there as **Retirement** (rule ID
  `retirement` stays); rule 20 stays in section 4.5 as **Living Spec status labels**.
- `UC-find-the-right-documents` extension 1f: "The desired role document is retired" becomes "The desired Living
  Spec document is retired".
- `UX-browse-formal-documents` Content: "Search, Include retired and selected explicit target" applies to every
  chapter; chapter entries show canonical ID, title and status for every Living Spec kind.
- `docs/development/reference/rules.md`: rows of `RULE-spec-format` (vocabulary, architecture scope, legacy fix),
  `RULE-code-entrypoints` (planned exemption), `RULE-traceability-link`, `RULE-ux-links`, `RULE-ux-coverage` (status
  pairing) and `RULE-cli-contract` (skips Markdown whose frontmatter `status` is `planned` or `retired`).

## Decisions

At handoff `ADR-living-spec-lifecycle-status` becomes an ADR. Development adds one partial-supersession pointer
line, repeating the PADR's statement text, to each of `ADR-formal-role-document-identities`, `ADR-ux-screens`,
`ADR-planned-direction-placement`, `ADR-review-rule-status` and `ADR-terminal-statuses-are-historical`
(`decision-writing` Supersession); none becomes `superseded`.

## `RULE-cli-contract` (no owning capability)

No capability owns `RULE-cli-contract`; its contract is `docs/development/reference/rules.md` and the rule's
`guide.md` in `packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/`. The rule skips a
targeted Markdown file whose frontmatter `status`, read through the rule cache's frontmatter reader
(`ctx.cache.get_frontmatter`), is `planned` or `retired`, trimmed and compared case-insensitively. A file whose
frontmatter is absent or malformed (the reader raises `FrontmatterError`, as the bundle's `templates/usecase.md`
placeholder does) or whose `status` is no string is checked as today; the skip never raises. It reads no kind table
and imports no `devkit_docs`, so a planned milestone or a `spec.md` with `status: planned` is skipped too, while that
bundle's `plan.md` and `tasks.md`, which carry no such status, stay checked; that is intended. `guide.md` and the
`rules.md` row state the skip and the malformed-frontmatter fallback.

## Bundle guidance, templates and seeds

In `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/` (run `devkit get-context authoring` first):

- `rules/{spec_format,code_entrypoints,traceability_link,ux_links,ux_coverage}/guide.md`: the vocabulary, the
  legacy fix (`spec_format/guide.md` lines 47, 59 and 106 state `draft` defaults, the role-only vocabulary and "invalid
  values are never guessed") and each rule's status exemption.
- `AGENTS.md` (docs constitution): "Only a capability rule marked `[planned: <work ID>]` states behavior not yet
  built" admits `status: planned` Living Spec documents as the second place.
- `instructions/living-spec-writing.md` Current State and History: the body of an `active` use case, UX,
  architecture, design, domain or operations document describes current state only (guidance only: no
  mechanical check exists); a `planned` document describes intended state; future
  non-capability design is a separate `planned` document or a proposal or spec. Inside a work unit, drafts of new
  non-capability documents stay in `target-docs.md` or `spec.md` (`ADR-planned-direction-placement`,
  `ADR-ux-screens`); a `planned` document in `docs/` comes from Doc-first authoring outside a work unit. Retirement
  sets `retired` and keeps the document.
- `instructions/capability-writing.md`: a capability whose whole contract is unbuilt may be `status: planned`
  instead of marking every rule.
- `instructions/{ux,usecase,architecture,design,domain,operations}-writing.md`: each status sentence, where present,
  names `planned | active | retired`.
- `templates/{capability,usecase,ux,design,domain,operations}.md`: `status: planned  # planned | active | retired`.
- `seed/docs/architecture/README.md` line 33: the same comment.

`packages/devkit-docs/README.md` line 88 ("Status is draft, active or retired") names the Living Spec vocabulary.
Other cross-cutting guidance (spec constitution §2, harness, adaptive-dev and its rule that a document describing
unimplemented behavior is a defect, glossary, other READMEs) is `PROP-living-spec-guidance-cleanup`'s, which depends
on this proposal.

## Code

- `packages/devkit-docs/src/devkit_docs/features/documents/models/kinds.py`: CAP, UC, UX, ARCH rows
  `terminal_statuses=frozenset({"retired"})`; all seven Living Spec rows `default_status="planned"`; ARCH
  `format_scope=FormatScope.EVERY_ROOT`. A shared Living Spec status tuple lives in the documents models so
  `spec_format` and the rules read one definition.
- `packages/devkit-docs/src/devkit_docs/features/governance/usecases/spec_format.py`: the role-only status check
  becomes the Living Spec check of every row with `living_spec=True`; the legacy rewrite edits only the `status:`
  value as `RULE-spec-lifecycle`'s fix does; the module docstring and `REMEDIATION["status"]` follow.
- `.../governance/usecases/code_entrypoints.py`, `traceability_link.py`, `ux_links.py`, `ux_coverage.py` and
  `services/ux.py`: status-aware selection per the planned rules.
- `.../features/evidence/services/status.py` and its callers: the planned capability rule (show and evidence).
- `packages/devkit/src/devkit_agt/features/rules/services/builtins/cli_contract/rule.py`: the frontmatter skip.
- `scripts/handbook.py` `collect_status`: the gap condition.
- `packages/devkit-viewer/frontend/src/features/knowledge/KnowledgeViews.svelte` (retired filter for every Living
  Spec prefix), `ChapterSection.svelte` (status for every Living Spec kind), `KnowledgeSidebar.svelte`,
  `features/document/FrontmatterHeader.svelte` (badge styles for `planned`, `active`, `retired`), and the rebuilt
  static assets.

## Verification

Tests per the PADR's Confirmation, plus: `packages/devkit-spec/tests/integration/bundles/spec/test_ux_guidance.py`
(template line and comment); the rule-local tests under `bundles/docs/bundle/rules/` whose UX fixtures are
`status: draft` beside `active` use cases (`ux_links/tests/test_rule.py` lines 46 and 365,
`ux_coverage/tests/test_rule.py` lines 33 and 175) move to matching statuses, plus one mixed-status case per
status-aware rule; a `RULE-cli-contract` test with the usecase template's malformed frontmatter; `tools/devkit-dev/tests/integration/test_handbook_script.py` (a `planned` and a
`retired` capability are no gaps, an `active` uncited use case is); a `RULE-spec-format` test that the fix rewrites
`deprecated` and `Active` and leaves `draft`, `proposed` and `completed` reported with their remediation; and `devkit rules check docs/architecture`
passing on this repository's 14 architecture documents. No before/after measurement is needed.

## Compatibility with sibling proposals

- `PROP-opt-in-contract-evidence` also edits `CAP-DOCS-contract-evidence` section 3.4 and the evidence feature; rule 8
  is a separate rule appended after rule 7 and names the planned status by reference, not by token, so either can
  land first; a textual merge conflict at the section end is possible.
- `PROP-decouple-planned-rule-markers` retires the `[planned: <work ID>]` syntax; this proposal's markers use the
  syntax in force on the base and are rewritten by whichever procedure is current at handoff; if that proposal lands
  first, its procedure keeps Planning rule changes as drafts in `target-docs.md`, and these planned rules move there.
  This proposal's placement decision (work units keep non-capability drafts in their own records; `status: planned`
  documents come only from Doc-first authoring) matches its Doc-first permission. Its notice for a
  `status: planned` document with live `entrypoints` complements the exemption in `CAP-TRACE-code-entrypoints`
  section 3.2 rule 5. Its `[planned]` + `linked` notice should key on the computed status `planned`, so a rule of a
  `planned` capability (`CAP-DOCS-contract-evidence` section 3.4 rule 8), which carries no marker, is covered. It also owns `RULE-cli-contract`'s directory; this proposal adds only the document-level skip.
- `PROP-active-work-cli-overlay` edits `CAP-DOCS-document-lookup`; this proposal changes only the formal-role
  paragraph there.
- `PROP-external-evidence-source-scoping` edits `CAP-VIEW-repository-viewer` section 6; this proposal edits section
  4.5 only.
