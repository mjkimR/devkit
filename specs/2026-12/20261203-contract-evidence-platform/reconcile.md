---
reconcile_id: REC-contract-evidence-platform
status: resolved
targets: []
formal_docs:
  design: "none: the change adds pytest contract markers to existing tests only; no DESIGN document describes test markers, and no source, format or mechanism changes"
  domain: "none: no domain entity, term or lifecycle is introduced; markers cite existing rule IDs"
  operations: "none: no operations routing changes; the evidence report is computed by devkit docs evidence at read time and nothing is stored"
---

# Reconciliation: `SPEC-contract-evidence-platform`

## Contract comparison

The diff ae8b585b0..HEAD adds only `pytest.mark.contract` decorators and `import pytest` lines to owned test
files (372 markers, two rule IDs dropped in review, 0 removed lines) and refreshes `.devkit/installation.json` as sync output of the
three projected bundle rule tests. No capability, use case, architecture or decision document changes: rule status is
computed from the collected markers by `devkit docs evidence` (`CAP-DOCS-contract-evidence`), never written to
`docs/`. The Living Spec therefore has no target.

## Evidence counts

Before at ae8b585b0, after at the reviewed head; `rules`/`covered` from `devkit docs evidence --area <value>` and
`devkit docs evidence <CAP ID>`. Workspace: 685 rules, covered 0 → 244 (238 in reach, 6 in other capabilities),
7,670 collected items, no collection error.

| Area value or capability | Rules | Covered before | Covered after |
| :--- | ---: | ---: | ---: |
| distribution | 40 | 0 | 38 |
| harness | 27 | 0 | 3 |
| gate | 5 | 0 | 4 |
| worktree | 4 | 0 | 4 |
| compact | 6 | 0 | 6 |
| collaboration | 8 | 0 | 0 |
| host | 0 | 0 | 0 |
| integration | 6 | 0 | 6 |
| mcp | 0 | 0 | 0 |
| cli | 19 | 0 | 19 |
| advisory | 5 | 0 | 5 |
| generated | 6 | 0 | 6 |
| `CAP-DLV-deep-research` | 40 | 0 | 21 |
| `CAP-DLV-design-exploration` | 21 | 0 | 19 |
| `CAP-DLV-idea-discovery` | 19 | 0 | 2 |
| `CAP-DLV-maintenance-history` | 14 | 0 | 12 |
| `CAP-DLV-performance-pass` | 30 | 0 | 3 |
| `CAP-DLV-release-handbook` | 21 | 0 | 17 |
| `CAP-DLV-review-refactor` | 17 | 0 | 1 |
| `CAP-DLV-test-management` | 20 | 0 | 2 |
| `CAP-DLV-uiux-improvement` | 30 | 0 | 30 |
| `CAP-DLV-workflow-envelopes` | 8 | 0 | 8 |
| `CAP-GOV-evaluation-lifecycle` | 12 | 0 | 12 |
| `CAP-GOV-rule-authoring` | 7 | 0 | 5 |
| `CAP-GOV-rules-engine` | 17 | 0 | 15 |
| **In reach** | **382** | **0** | **238** |
| `CAP-DLV-workflow-orchestration` (partly owned) | 6 | 0 | 4 |
| `CAP-DLV-project-policy` (partly owned) | 10 | 0 | 0 |

Also covered outside the in-reach list: `CAP-DLV-delivery-workflows` 1 rule and `CAP-DOCS-document-model` 1 rule.

## Unverified rules in reach

No owned test verifies these 144 rules under the backfill criteria (rule slugs per capability):

- CAP-COLL-work-scope-registry (8): detection-never-blocking, unknown-is-not-no-overlap, declarations-are-not-merged, one-token-per-worktree, idempotent-release, atomic-publication, cleanup-after-finish, absolute-shared-path
- CAP-DIST-in-repo-bundles (1): snapshot-source
- CAP-DIST-sync-and-transactions (1): atomic-replacement
- CAP-DLV-deep-research (19): explicit-invocation, research-authority, bounded-evidence, truthful-verification, optional-support, independent-alternatives, research-provenance, optional-criticism, initial-synthesis, bounded-partial-result, research-completion, selective-promotion, deliverable-framing, usefulness, selective-verification, retrieval-recovery, access-refusal, proportionate-follow-up, recovery-provenance
- CAP-DLV-design-exploration (2): preserved-goal, refused-operation
- CAP-DLV-idea-discovery (17): context-before-questions, minimum-interview, facts-versus-decisions, bounded-first-wave, local-delegation, independence, honest-fallback, concrete-proposals, critique-timing, uncertainty-routing, further-work, execution-authority, conversation-default, scratch-boundary, refused-access, discovery-outcome, requested-retention
- CAP-DLV-maintenance-history (2): outcome-separation, empty-history
- CAP-DLV-performance-pass (27): intake, target-selection, modes, resolving-review-refactor, dispositions, approval, following-edits, revalidation, loop-requirements, real-process, same-input, run-states, noise-floor, quiet-machine, composite-operations, attribution, baseline-record, candidates, behavior-preserving, contract-change, route, found-differences, parallel-edits, per-change-measurement, differential-inputs, reviewer-brief, final-measurement
- CAP-DLV-release-handbook (4): language-boundary, no-index-entry, wording, on-request-only
- CAP-DLV-review-refactor (16): intake, surface-batches, cross-surface-findings, following-edits, subagent-review, findings, dispositions, reduction-grounds, shared-implementations, preservation-evidence, helper-placement, route, direct-mode, commits-and-verification, review-report-and-integration, contract-removals
- CAP-DLV-test-management (18): entry, repository-evidence, user-aims, recommendation, resource-safety, inventory, native-verification, incomplete-evidence, exact-revision, local-example, cloud-example, existing-requirements, repair-routing, observation, result-delivery, comparable-evidence, decision, evidence-limits
- CAP-GATE-commit-gates (1): deployed-with-their-preset
- CAP-GOV-rule-authoring (2): file-local-extraction, immutable-records
- CAP-GOV-rules-engine (2): no-built-in-document-model, one-evaluation-path
- CAP-HARN-agent-guidance (14): context-first, one-pointer-in-agents-md, managed-files-are-read-only, classification, progressive-disclosure, no-session-hijacking, playbooks-offered-at-intake-run-on-confirmation, templates-by-path, skill-names, context, living-spec-and-scope, classification-and-authority, verification-and-completion, managed-files
- CAP-HARN-command-design (6): conditional-context, purpose, distinct-entry-points, interfaces, compatibility, verification
- CAP-HARN-command-mount (4): errors-are-advisories, libraries-never-print, every-code-is-documented, public-surface-only

Most DLV gaps are agent-facing procedure rules whose shipped text no test asserts. The review removed two loose tags
(maintenance-history empty-history and performance-pass resolving-review-refactor), so those rules count as unverified. Three rules are verified only by
one case of a plain-value parametrize and stay unverified; a fourth, command-mount stdout-is-the-result, is covered by
other tests although its parametrized case could not be tagged (`FB-contract-marker-needs-param-conversion`); the
test-management Worker ownership rule has no rule ID (`FB-lettered-rule-number-gets-no-rule-id`).

## Candidate tests outside the write scope

- deep-research no-suggestion: `packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py`
  `test_no_file_names_or_suggests_the_research_entry` (already covered here; a second verifying test).
- command-mount every-code-is-documented: `packages/devkit-docs/tests/integration/package/test_documented_codes.py`
  and `packages/devkit-spec/tests/integration/package/test_documented_codes.py`.
- project-policy decision-boundaries-and-task-intent: `packages/devkit-spec/tests/integration/features/policy/test_cli_policy.py`.
- document-model frontmatter-grammar: `packages/devkit-docs/tests/integration/features/documents/test_memo_index.py`
  (not in reach; covered here through `devkit-core`).

## Deferred work and source feedback

- `FB-evidence-area-filter-no-match-silent`: measured per frontmatter area value as its workaround; stays open for a
  later `devkit docs evidence` change.
- `FB-lettered-rule-number-gets-no-rule-id` and `FB-contract-marker-needs-param-conversion`: recorded in this unit,
  open for Backlog triage; neither changes this unit's contract.
