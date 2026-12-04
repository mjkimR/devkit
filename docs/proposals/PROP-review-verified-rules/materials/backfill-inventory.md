# Backfill inventory

Derived at the Planning head 6c6a7d118 (content of base 7001dc50f) with
`uv run devkit docs evidence --uncovered -n 0 --format json`: 716 rules, 540 implemented, 176 unverified, 0 planned,
0 partial (collected 7838). The 27 `CAP-VIEW-repository-viewer` rules are left to
`PROP-frontend-contract-evidence`; the other 149 rules below are the backfill set Development judges one
by one (`target-docs.md`, Backfill). Development re-derives the list at its own head; a rule that gained a counted
test meanwhile leaves the set, a rule that lost one joins it.

| Capability | Unverified rules |
| --- | --- |
| `CAP-DLV-adaptive-development` | 18 |
| `CAP-DLV-deep-research` | 18 |
| `CAP-DLV-delivery-workflows` | 3 |
| `CAP-DLV-design-exploration` | 1 |
| `CAP-DLV-idea-discovery` | 17 |
| `CAP-DLV-performance-pass` | 27 |
| `CAP-DLV-project-policy` | 2 |
| `CAP-DLV-proposal-planning` | 1 |
| `CAP-DLV-release-handbook` | 2 |
| `CAP-DLV-review-refactor` | 16 |
| `CAP-DLV-sdd-baseline-adoption` | 2 |
| `CAP-DLV-test-management` | 18 |
| `CAP-DOCS-documentation-ownership` | 9 |
| `CAP-GOV-rule-authoring` | 1 |
| `CAP-HARN-agent-guidance` | 8 |
| `CAP-HARN-command-design` | 6 |

## Rule IDs

- `CAP-DLV-adaptive-development#approach-inspection`
- `CAP-DLV-adaptive-development#inactive-entry`
- `CAP-DLV-adaptive-development#unreadable-policy`
- `CAP-DLV-adaptive-development#adaptive-clarification`
- `CAP-DLV-adaptive-development#bounded-evidence`
- `CAP-DLV-adaptive-development#representative-implementation`
- `CAP-DLV-adaptive-development#truthful-verification`
- `CAP-DLV-adaptive-development#iteration-scope`
- `CAP-DLV-adaptive-development#changed-direction`
- `CAP-DLV-adaptive-development#role-boundaries`
- `CAP-DLV-adaptive-development#shared-interface`
- `CAP-DLV-adaptive-development#voluntary-adoption`
- `CAP-DLV-adaptive-development#writer-isolation`
- `CAP-DLV-adaptive-development#recovery`
- `CAP-DLV-adaptive-development#risk-based-probes`
- `CAP-DLV-adaptive-development#probe-classification`
- `CAP-DLV-adaptive-development#no-progress-diagnosis`
- `CAP-DLV-adaptive-development#useful-recovery-facts`
- `CAP-DLV-deep-research#research-authority`
- `CAP-DLV-deep-research#bounded-evidence`
- `CAP-DLV-deep-research#truthful-verification`
- `CAP-DLV-deep-research#optional-support`
- `CAP-DLV-deep-research#independent-alternatives`
- `CAP-DLV-deep-research#research-provenance`
- `CAP-DLV-deep-research#optional-criticism`
- `CAP-DLV-deep-research#initial-synthesis`
- `CAP-DLV-deep-research#bounded-partial-result`
- `CAP-DLV-deep-research#research-completion`
- `CAP-DLV-deep-research#selective-promotion`
- `CAP-DLV-deep-research#deliverable-framing`
- `CAP-DLV-deep-research#usefulness`
- `CAP-DLV-deep-research#selective-verification`
- `CAP-DLV-deep-research#retrieval-recovery`
- `CAP-DLV-deep-research#access-refusal`
- `CAP-DLV-deep-research#proportionate-follow-up`
- `CAP-DLV-deep-research#recovery-provenance`
- `CAP-DLV-delivery-workflows#definitions-are-authoritative`
- `CAP-DLV-delivery-workflows#integration-is-a-stage-not-a-persona`
- `CAP-DLV-delivery-workflows#branch-checks`
- `CAP-DLV-design-exploration#refused-operation`
- `CAP-DLV-idea-discovery#context-before-questions`
- `CAP-DLV-idea-discovery#minimum-interview`
- `CAP-DLV-idea-discovery#facts-versus-decisions`
- `CAP-DLV-idea-discovery#bounded-first-wave`
- `CAP-DLV-idea-discovery#local-delegation`
- `CAP-DLV-idea-discovery#independence`
- `CAP-DLV-idea-discovery#honest-fallback`
- `CAP-DLV-idea-discovery#concrete-proposals`
- `CAP-DLV-idea-discovery#critique-timing`
- `CAP-DLV-idea-discovery#uncertainty-routing`
- `CAP-DLV-idea-discovery#further-work`
- `CAP-DLV-idea-discovery#execution-authority`
- `CAP-DLV-idea-discovery#conversation-default`
- `CAP-DLV-idea-discovery#scratch-boundary`
- `CAP-DLV-idea-discovery#refused-access`
- `CAP-DLV-idea-discovery#discovery-outcome`
- `CAP-DLV-idea-discovery#requested-retention`
- `CAP-DLV-performance-pass#intake`
- `CAP-DLV-performance-pass#target-selection`
- `CAP-DLV-performance-pass#modes`
- `CAP-DLV-performance-pass#resolving-review-refactor`
- `CAP-DLV-performance-pass#dispositions`
- `CAP-DLV-performance-pass#approval`
- `CAP-DLV-performance-pass#following-edits`
- `CAP-DLV-performance-pass#revalidation`
- `CAP-DLV-performance-pass#loop-requirements`
- `CAP-DLV-performance-pass#real-process`
- `CAP-DLV-performance-pass#same-input`
- `CAP-DLV-performance-pass#run-states`
- `CAP-DLV-performance-pass#noise-floor`
- `CAP-DLV-performance-pass#quiet-machine`
- `CAP-DLV-performance-pass#composite-operations`
- `CAP-DLV-performance-pass#attribution`
- `CAP-DLV-performance-pass#baseline-record`
- `CAP-DLV-performance-pass#candidates`
- `CAP-DLV-performance-pass#behavior-preserving`
- `CAP-DLV-performance-pass#contract-change`
- `CAP-DLV-performance-pass#route`
- `CAP-DLV-performance-pass#found-differences`
- `CAP-DLV-performance-pass#parallel-edits`
- `CAP-DLV-performance-pass#per-change-measurement`
- `CAP-DLV-performance-pass#differential-inputs`
- `CAP-DLV-performance-pass#reviewer-brief`
- `CAP-DLV-performance-pass#final-measurement`
- `CAP-DLV-project-policy#read-through-the-command`
- `CAP-DLV-project-policy#autonomy-between-boundaries`
- `CAP-DLV-proposal-planning#planning-writes-planned-rules`
- `CAP-DLV-release-handbook#language-boundary`
- `CAP-DLV-release-handbook#on-request-only`
- `CAP-DLV-review-refactor#intake`
- `CAP-DLV-review-refactor#surface-batches`
- `CAP-DLV-review-refactor#cross-surface-findings`
- `CAP-DLV-review-refactor#following-edits`
- `CAP-DLV-review-refactor#subagent-review`
- `CAP-DLV-review-refactor#findings`
- `CAP-DLV-review-refactor#dispositions`
- `CAP-DLV-review-refactor#reduction-grounds`
- `CAP-DLV-review-refactor#shared-implementations`
- `CAP-DLV-review-refactor#preservation-evidence`
- `CAP-DLV-review-refactor#helper-placement`
- `CAP-DLV-review-refactor#route`
- `CAP-DLV-review-refactor#direct-mode`
- `CAP-DLV-review-refactor#commits-and-verification`
- `CAP-DLV-review-refactor#review-report-and-integration`
- `CAP-DLV-review-refactor#contract-removals`
- `CAP-DLV-sdd-baseline-adoption#actual-evidence`
- `CAP-DLV-sdd-baseline-adoption#current-choices`
- `CAP-DLV-test-management#entry`
- `CAP-DLV-test-management#repository-evidence`
- `CAP-DLV-test-management#user-aims`
- `CAP-DLV-test-management#recommendation`
- `CAP-DLV-test-management#resource-safety`
- `CAP-DLV-test-management#inventory`
- `CAP-DLV-test-management#native-verification`
- `CAP-DLV-test-management#incomplete-evidence`
- `CAP-DLV-test-management#exact-revision`
- `CAP-DLV-test-management#local-example`
- `CAP-DLV-test-management#cloud-example`
- `CAP-DLV-test-management#existing-requirements`
- `CAP-DLV-test-management#repair-routing`
- `CAP-DLV-test-management#observation`
- `CAP-DLV-test-management#result-delivery`
- `CAP-DLV-test-management#comparable-evidence`
- `CAP-DLV-test-management#decision`
- `CAP-DLV-test-management#evidence-limits`
- `CAP-DOCS-documentation-ownership#unique-authority`
- `CAP-DOCS-documentation-ownership#orientation`
- `CAP-DOCS-documentation-ownership#transfer`
- `CAP-DOCS-documentation-ownership#role-separation`
- `CAP-DOCS-documentation-ownership#operational-authority`
- `CAP-DOCS-documentation-ownership#system-responsibility`
- `CAP-DOCS-documentation-ownership#local-mechanism`
- `CAP-DOCS-documentation-ownership#independent-usefulness`
- `CAP-DOCS-documentation-ownership#navigation`
- `CAP-GOV-rule-authoring#file-local-extraction`
- `CAP-HARN-agent-guidance#managed-files-are-read-only`
- `CAP-HARN-agent-guidance#progressive-disclosure`
- `CAP-HARN-agent-guidance#no-session-hijacking`
- `CAP-HARN-agent-guidance#context`
- `CAP-HARN-agent-guidance#living-spec-and-scope`
- `CAP-HARN-agent-guidance#classification-and-authority`
- `CAP-HARN-agent-guidance#verification-and-completion`
- `CAP-HARN-agent-guidance#managed-files`
- `CAP-HARN-command-design#conditional-context`
- `CAP-HARN-command-design#purpose`
- `CAP-HARN-command-design#distinct-entry-points`
- `CAP-HARN-command-design#interfaces`
- `CAP-HARN-command-design#compatibility`
- `CAP-HARN-command-design#verification`
