---
id: PROP-knowledge-curation-target
title: Knowledge guidance and verification
status: draft
proposal: SPEC-knowledge-curation
created_at: 2026-12-29
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
---

# Knowledge guidance and verification

## Capability drafts

### `CAP-DOCS-docs-bundle`

Update the summary, scope, core inventory and entrypoints for the two instructions.
Add these rules to §3.2. Keep the general placement rule in `living-spec-writing`.
Refer to `CAP-DOCS-document-model#knowledge-header` and the shipped templates for the format.

1. **Knowledge cue**: The docs context MUST point readers with an open external question and
   authors with a reusable finding to the relevant on-demand instruction.
2. **Knowledge lookup guidance**: The `knowledge-usage` instruction MUST demonstrate a bounded
   Knowledge-only lookup combining a reported symptom with a neutral English rewrite.
3. **Sense selection**: WHEN a spelling has several meanings, `knowledge-usage` MUST direct
   readers to compare accessible meanings before narrowing by topic and following the selected address.
4. **Source applicability**: WHEN an agent applies an explanation, `knowledge-usage` MUST direct
   it to check the supporting passage, version, assumptions and exceptions against the task.
5. **Evidence gaps**: IF an external claim is missing, disputed or stale, THEN `knowledge-usage`
   MUST distinguish what the available sources support from what remains to investigate within scope.
6. **Knowledge placement**: WHEN an author curates a reusable finding, `knowledge-writing` MUST
   direct the author to match the topic and sense before updating an explanation or choosing between
   a short glossary entry and a typed page.
7. **Claim refresh**: WHEN a source changes, `knowledge-writing` MUST direct the author to revise
   only the affected claims with separate evidence and limits for each applicable version.
8. **Reuse check**: WHEN a finding changes, `knowledge-writing` MUST direct authors to trace a differently
   worded query back to the revised evidence.

Use `packages/devkit-docs/src/devkit_docs/bundles/docs/bundle/` for the manifest, context and
instructions. Register both in `core` with trigger descriptions beginning with `Read before`
within 300 characters. Link the templates for concept, method, pattern, standard, case and glossary
selection. Use a material passage example and a URL example. Keep aliases for document identity.
Demonstrate the unfiltered and topic-specific term lookups with both fixture senses visible.
In the material example distinguish local resolution from citation readiness under the source's
own publication rules. Check exact inventory in `packages/devkit-docs/tests/integration/bundles/docs/test_writing_guidance.py`.
Replay AC-01 and AC-03 from instructions installed without development. Include a duplicate key,
a failed lookup and an empty selection. Each must remain distinguishable.

### `CAP-HARN-agent-guidance`

Update the summary and add these rules beside `CAP-HARN-agent-guidance#reference-first`.
Keep the existing rule and the separate decision procedure unchanged.

1. **External knowledge cue**: WHEN an unfamiliar term, symptom, method or pattern leaves an external
   question open, shared SDD and Adaptive guidance MUST point the Host or assigned delegate to
   `knowledge-usage` within existing read and research permissions.
2. **Evidence and adoption**: WHEN applying a sourced observation, development guidance MUST keep
   its conditions and local prediction separate from the project decision governing adoption.
3. **Curation beyond scope**: IF an agent cannot make the complete correction within its write scope,
   THEN development guidance MUST direct it to return the proposed change, destination and supporting
   passage with version limits to its caller.
4. **Retained research citation**: WHEN an agent proposes citing a retained research report, development
   guidance MUST direct it to verify the cited passage in committed material under
   `CAP-DLV-deep-research#research-completion`.

Use `packages/devkit-development/src/devkit_spec/bundles/development/bundle/` for the short
`AGENTS.md` cue, `context/reference-first.md` and the assigned-evidence pointer in `roles/scout.md`.
Link from the method guidance to the docs instructions by their installed names. Leave skill routing,
the Scout's assignment conditions and early evidence return unchanged. Apply AC-01 through AC-03
in `packages/devkit-development/tests/integration/bundles/`. Keep the negative checks for
`roles/scout.md`, `context/settled-decisions.md` and `skills/spec-plan/SKILL.md` in
`test_settled_decisions_lookup.py`. Preserve the existing `test_adaptive_dev.py` experiments and tests.

## Verification on the combined tree

The context verification work has a Development branch at `5a71ce1588458e6f99b8842be87026b06ce3d38e`.
Its test support module `packages/devkit-development/tests/support/spec_support/context_sources.py`
maps reviewed sources to cases and checks normalized spans in `context_spans.tsv`.
At Development start and after refresh, read the landed versions. Compare each changed contract,
instruction, cue and rendered passage against its use in both approaches. Review the method,
Scout, decision, handoff and routine-edit cases. Update affected associations, anchors and digests
only after comparing the actual passages. Preserve the distinction between an optional lookup and
a required context read. No blind regeneration or reclassification of unrelated cases.

Run the installed consumer in `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`,
the context source and model tests and the model command for the landed verification invariant.
Keep the existing delivery and expected routes. If the combined changes would require altering an
obligation, report that conflict before changing the model. Recheck that a stale passage still fails.

## Other responsibilities

- **Use cases and UX.** `UC-find-the-right-documents` extensions 1g and 1i already separate project
  choices from symptom lookup. Check both routes under AC-02. No CLI behavior or screen changes.
- **Architecture.** `ARCH-05-2-components` §2 assigns shared document instructions to docs and
  approach assets to development. `ARCH-05-1-containers` retains the same dependency direction.
  `ARCH-04-1-ecosystem-boundaries` §3 retains each approach's lifecycle. Inspect the two manifests
  and installed files. No package, edge or distributed role changes.
- **Decisions.** `ADR-direct-scout-discovery` §4 and `ADR-knowledge-entry-references` §4 remain in force.
  The cue and instruction split are reversible within existing Intent. No supersession or new policy.

| Responsibility | Owner and unchanged source | Verification |
| --- | --- | --- |
| Domain | `CAP-DOCS-document-model#entry-extent` keeps one entry key per sense. The shipped glossary template already preserves it. | AC-03 checks heading edits and citation repairs. |
| Design | `CAP-DOCS-document-search#knowledge-hit-context` and `CAP-DOCS-document-lookup#sense-lookup` supply addresses and topic selection. Guidance consumes their output without adding storage or ranking logic. | Replay AC-01 against the mounted CLI. |
| Operations | `CAP-DOCS-document-lookup#entry-lookup-errors` and `CAP-DOCS-document-search` §4 keep existing diagnostics. A disputed external claim adds no service or recovery action. | Compare lookup failures with empty results and inaccessible evidence in AC-03. |
