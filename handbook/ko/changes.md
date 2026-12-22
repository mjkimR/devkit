---
generated: true
---
# 변경 사항

<!-- handbook:provenance -->
> 소스 커밋 `51ea5f162788` 기준 devkit `v0.2.2` 스냅숏이며 2026-12-22에 생성되었습니다. 내용이 다르면 `docs/`의 Living Spec이 우선하며, 이 페이지는 다음 갱신 전까지 바뀌지 않습니다.
<!-- /handbook:provenance -->

<!-- handbook:generated page -->
핸드북 스냅숏 `v0.2.0` 이후:

### 새 결정

- [`ADR-adaptive-batch-sequence`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261214-adaptive-batch-sequence.md) (영어 원문): For adaptive work too large for one batch, we run a dependency-ordered sequence of ordinary green batches with an In flight pointer and a whole-sequence review, to raise completeness ledger-free, accepting partial results on the target between batches.
- [`ADR-adaptive-goal-completion`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261218-adaptive-goal-completion.md) (영어 원문): For open-ended requests, we let the existing adaptive Host judge progress against the delegated outcome, to pursue useful work without extra setup for small fixes, accepting judgment about provisional measures.
- [`ADR-adaptive-single-trial`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261222-adaptive-single-trial.md) (영어 원문): For one candidate against a verified baseline, we assign comparison to the Host to avoid a redundant reviewer handoff, accepting that independent review occurs at the batch boundary.
- [`ADR-adaptive-steering`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261222-adaptive-steering.md) (영어 원문): For mid-task suggestions and explicit requests to finish, we let the active Host apply steering to the current task, to keep independent work moving, accepting that the Host must judge which work is essential.
- [`ADR-adaptive-trial-evidence`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261218-adaptive-trial-evidence.md) (영어 원문): For uncertain implementation choices in adaptive development, we compare locally verified candidates against a recoverable result and revisit the method when evidence changes, to avoid misleading gains, accepting extra work for discriminating trials.
- [`ADR-adaptive-trial-selection`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261218-adaptive-trial-selection.md) (영어 원문): For competing adaptive trials, we use bounded direct assignments and independent comparison before integration to prevent incomparable results from entering the batch, accepting a separate verification cost.
- [`ADR-code-sweep-coverage`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261212-code-sweep-coverage.md) (영어 원문): For code sweeps, we reconcile checklist coverage independently of finding decisions using a private temporary plan outside the repository, to expose skipped work even with zero pending decisions, accepting temporary storage and one reconciliation per run.
- [`ADR-dispatch-acpx-runtime`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261212-dispatch-acpx-runtime.md) (영어 원문): For multi-agent dispatch, we run one installed acpx runtime per attempt to bind each turn to its exact session and launcher, accepting a small Node bridge and a versioned runtime dependency.
- [`ADR-document-graph-projection`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261222-document-graph-projection.md) (영어 원문): For multi-hop document review, we project indexed occurrences into a disposable embedded graph to keep Cypher results traceable to Markdown, accepting a rebuild for each invocation.
- [`ADR-essential-review-p3`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261212-essential-review-p3.md) (영어 원문): For essential code review and triage, we show evidence-backed P3 suggestions without extending rework, to preserve caller choice, accepting one more count and a short optional section.
- [`ADR-orchestration-replies`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261212-orchestration-replies.md) (영어 원문): For user-facing replies, we move a short preference into the orchestration stance and retire the catalog bundle, to avoid a project-wide pointer and extra skill read, accepting explicit removal and the loss of a configured conversation default.
- [`ADR-recompute-document-graph-comparisons`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261222-recompute-document-graph-comparisons.md) (영어 원문): For citation review between Git snapshots, we project both captured inputs on every run, to keep one code path and no stored state, accepting repeated edge extraction.
- [`ADR-review-triage-loop`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261222-review-triage-loop.md) (영어 원문): For delegated implementation, we start code review and fixes through explicit triage to let callers choose the review point, accepting that a triage invocation can edit the working tree.
- [`ADR-shared-test-clock`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261212-shared-test-clock.md) (영어 원문): For deadline tests in multiple packages, we share a monotonic fake in devkit_dev.testing and bind it through test subclasses, to check exact expiry without a product dependency, accepting a protected clock method and package-local test paths.
- [`ADR-task-approach`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261218-task-approach.md) (영어 원문): For concurrent tasks in one checkout, we carry each task’s original development approach separately from the project default, to preserve it across delegation and resumption, accepting that a caller must recover matching task evidence.
- [`ADR-trivial-triage-fixes`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261222-trivial-triage-fixes.md) (영어 원문): For P3 findings in review triage, we fix those whose edit is a few harmless lines and leave the rest to the caller, to save a second request, accepting edits that only local checks verify.
- [`ADR-ux-interaction-occurrences`](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/decisions/2026-12/20261222-ux-interaction-occurrences.md) (영어 원문): For agents tracing actions, we derive matrices and Cypher links from each UX interaction to preserve exact row evidence, accepting explicit local keys for item-level tracing.

### 완료된 스펙

- [`SPEC-adaptive-experiments`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261218-adaptive-experiments/spec.md) (영어 원문): Use experiments to redirect adaptive development
- [`SPEC-adaptive-goal-pursuit`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261218-adaptive-goal-pursuit/spec.md) (영어 원문): Pursue ambiguous goals through verified outcomes
- [`SPEC-adaptive-parallel-exploration`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261218-adaptive-parallel-exploration/spec.md) (영어 원문): Compare competing approaches in adaptive development
- [`SPEC-adaptive-single-trial`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-adaptive-single-trial/spec.md) (영어 원문): Compare one adaptive trial directly against the verified baseline
- [`SPEC-adaptive-staged-work`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261214-adaptive-staged-work/spec.md) (영어 원문): Staged large-work flow for adaptive development
- [`SPEC-adaptive-steering`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-adaptive-steering/spec.md) (영어 원문): Steer adaptive work and finish with the best verified result
- [`SPEC-adaptive-task-entry`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261218-adaptive-task-entry/spec.md) (영어 원문): Run an explicit adaptive task in an SDD project
- [`SPEC-apply-code-sweep-findings`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-apply-code-sweep-findings/spec.md) (영어 원문): Apply the remaining agreed code sweep findings
- [`SPEC-close-sweep-follow-ups`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-close-sweep-follow-ups/spec.md) (영어 원문): Close the small code sweep findings and open feedback
- [`SPEC-code-sweep-checklists`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-code-sweep-checklists/spec.md) (영어 원문): Expand code-sweep checklists for list-detail separation and sweep findings
- [`SPEC-code-sweep-coverage-protocol`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-code-sweep-coverage-protocol/spec.md) (영어 원문): Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep
- [`SPEC-compact-document-graph-cli`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-compact-document-graph-cli/spec.md) (영어 원문): Compact the document graph commands before their first release
- [`SPEC-delivery-verification-routing`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261218-delivery-verification-routing/spec.md) (영어 원문): Verify delegated work and route delivery requests consistently
- [`SPEC-diagram-examples`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261214-diagram-examples/spec.md) (영어 원문): Show architecture and use case diagrams in devkit
- [`SPEC-dispatch-alpha`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-dispatch-alpha/spec.md) (영어 원문): Dispatch work and collect results through acpx
- [`SPEC-document-content-graph`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-document-content-graph/spec.md) (영어 원문): Trace structured content through UX interactions
- [`SPEC-document-graph-query`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-document-graph-query/spec.md) (영어 원문): Query document relationships with read-only Cypher
- [`SPEC-document-graph-refresh`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-document-graph-refresh/spec.md) (영어 원문): Refresh document relationships from Git changes
- [`SPEC-essential-review-p3`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-essential-review-p3/spec.md) (영어 원문): Include P3 findings in essential review and triage
- [`SPEC-fix-trivial-triage-findings`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-fix-trivial-triage-findings/spec.md) (영어 원문): Fix trivial findings during review triage
- [`SPEC-lean-doc-guidance`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261214-lean-doc-guidance/spec.md) (영어 원문): Keep library documentation focused on actor goals and guarantees
- [`SPEC-list-minor-sweep-findings`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-list-minor-sweep-findings/spec.md) (영어 원문): List the minor findings of a code sweep in its report
- [`SPEC-orchestration-handoffs`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-orchestration-handoffs/spec.md) (영어 원문): Clarify orchestration choices and worker handoffs
- [`SPEC-orchestration-patterns`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-orchestration-patterns/spec.md) (영어 원문): Select shared orchestration patterns on demand
- [`SPEC-orchestration-reply-style`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-orchestration-reply-style/spec.md) (영어 원문): Move lightweight reply guidance into orchestration stance and retire response-style bundle
- [`SPEC-oss-dispatch-feasibility`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-oss-dispatch-feasibility/spec.md) (영어 원문): Evaluate open-source runners for agent dispatch
- [`SPEC-pi-ui-review-feasibility`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-pi-ui-review-feasibility/spec.md) (영어 원문): Evaluate Pi for parallel UI reviews
- [`SPEC-polish-skill-verification`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261214-polish-skill-verification/spec.md) (영어 원문): Verify skill behavior and delegation during polishing
- [`SPEC-product-review`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261215-product-review/spec.md) (영어 원문): Product review skill for essential
- [`SPEC-retro`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261214-retro/spec.md) (영어 원문): Review tool and skill use with a global retro
- [`SPEC-review-triage-loop`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261222-review-triage-loop/spec.md) (영어 원문): Move code review and fixes to review-triage
- [`SPEC-sdd-task-entry`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261218-sdd-task-entry/spec.md) (영어 원문): Run an explicit SDD task in an Adaptive project
- [`SPEC-shared-test-clock`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261212-shared-test-clock/spec.md) (영어 원문): Shared test infrastructure for deterministic deadline tests
- [`SPEC-task-approach-policy`](https://github.com/mjkimR/devkit/blob/v0.2.2/specs/2026-12/20261218-task-approach-policy/spec.md) (영어 원문): Resolve one development approach per task
<!-- /handbook:generated -->
