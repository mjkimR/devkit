---
generated: true
---
# Changes

<!-- handbook:provenance -->
> Snapshot of devkit `v0.3.0` at source commit `16248adfb316`, generated 2026-12-24. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

<!-- handbook:generated page -->
Since the handbook snapshot `v0.2.0`:

### New decisions

- [`ADR-active-orchestrate-delegation`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261224-active-orchestrate-delegation.md): For the orchestrate skill, we hand off all hands-on work, keep decision-free steps in one unit and define no mode, to restore early parallel delegation, accepting that very small tasks can take longer than inline work.
- [`ADR-adaptive-batch-sequence`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261214-adaptive-batch-sequence.md): For adaptive work too large for one batch, we run a dependency-ordered sequence of ordinary green batches with an In flight pointer and a whole-sequence review, to raise completeness ledger-free, accepting partial results on the target between batches.
- [`ADR-adaptive-goal-completion`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261218-adaptive-goal-completion.md): For open-ended requests, we let the existing adaptive Host judge progress against the delegated outcome, to pursue useful work without extra setup for small fixes, accepting judgment about provisional measures.
- [`ADR-adaptive-single-trial`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-adaptive-single-trial.md): For one candidate against a verified baseline, we assign comparison to the Host to avoid a redundant reviewer handoff, accepting that independent review occurs at the batch boundary.
- [`ADR-adaptive-steering`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-adaptive-steering.md): For mid-task suggestions and explicit requests to finish, we let the active Host apply steering to the current task, to keep independent work moving, accepting that the Host must judge which work is essential.
- [`ADR-adaptive-trial-evidence`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261218-adaptive-trial-evidence.md): For uncertain implementation choices in adaptive development, we compare locally verified candidates against a recoverable result and revisit the method when evidence changes, to avoid misleading gains, accepting extra work for discriminating trials.
- [`ADR-adaptive-trial-selection`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261218-adaptive-trial-selection.md): For competing adaptive trials, we use bounded direct assignments and independent comparison before integration to prevent incomparable results from entering the batch, accepting a separate verification cost.
- [`ADR-bugfix-cause-before-fix`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261224-bugfix-cause-before-fix.md): For defects that pass Red then Green while only their symptom is hidden, we require a confirmed cause before the fix in both bugfix workflows, to repair the fault at its origin, accepting an extra diagnosis step per bugfix.
- [`ADR-code-sweep-coverage`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261212-code-sweep-coverage.md): For code sweeps, we reconcile checklist coverage independently of finding decisions using a private temporary plan outside the repository, to expose skipped work even with zero pending decisions, accepting temporary storage and one reconciliation per run.
- [`ADR-dispatch-acpx-runtime`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261212-dispatch-acpx-runtime.md): For multi-agent dispatch, we run one installed acpx runtime per attempt to bind each turn to its exact session and launcher, accepting a small Node bridge and a versioned runtime dependency.
- [`ADR-document-graph-projection`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-document-graph-projection.md): For multi-hop document review, we project indexed occurrences into a disposable embedded graph to keep Cypher results traceable to Markdown, accepting a rebuild for each invocation.
- [`ADR-essential-review-p3`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261212-essential-review-p3.md): For essential code review and triage, we show evidence-backed P3 suggestions without extending rework, to preserve caller choice, accepting one more count and a short optional section.
- [`ADR-orchestration-replies`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261212-orchestration-replies.md): For user-facing replies, we move a short preference into the orchestration stance and retire the catalog bundle, to avoid a project-wide pointer and extra skill read, accepting explicit removal and the loss of a configured conversation default.
- [`ADR-paired-development-installation`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261223-paired-development-installation.md): For teams choosing a workflow per task, we ship both approaches in one optional wheel and bundle to remove partial setups, accepting a coordinated upgrade and a larger install for single-approach consumers.
- [`ADR-recompute-document-graph-comparisons`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-recompute-document-graph-comparisons.md): For citation review between Git snapshots, we project both captured inputs on every run, to keep one code path and no stored state, accepting repeated edge extraction.
- [`ADR-review-triage-loop`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-review-triage-loop.md): For delegated implementation, we start code review and fixes through explicit triage to let callers choose the review point, accepting that a triage invocation can edit the working tree.
- [`ADR-shared-request-ownership`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-shared-request-ownership.md): For deferred requests under either approach, we keep a neutral proposal until one verified transfer and preserve its origin in the workspace, to resume after checkpoint rotation, accepting extra validation at retirement.
- [`ADR-shared-test-clock`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261212-shared-test-clock.md): For deadline tests in multiple packages, we share a monotonic fake in devkit_dev.testing and bind it through test subclasses, to check exact expiry without a product dependency, accepting a protected clock method and package-local test paths.
- [`ADR-task-approach`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261218-task-approach.md): For concurrent tasks in one checkout, we carry each task’s original development approach separately from the project default, to preserve it across delegation and resumption, accepting that a caller must recover matching task evidence.
- [`ADR-trivial-triage-fixes`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-trivial-triage-fixes.md): For P3 findings in review triage, we fix those whose edit is a few harmless lines and leave the rest to the caller, to save a second request, accepting edits that only local checks verify.
- [`ADR-ux-interaction-occurrences`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261222-ux-interaction-occurrences.md): For agents tracing actions, we derive matrices and Cypher links from each UX interaction to preserve exact row evidence, accepting explicit local keys for item-level tracing.
- [`ADR-verify-loosened-checks`](https://github.com/mjkimR/devkit/blob/v0.3.0/docs/decisions/2026-12/20261224-verify-loosened-checks.md): For changes that pass by loosening a check, we have the reviewer verify the reason and name the change at every effort, to keep each loosening visible before integration, accepting that a low-effort author reviews their own.

### Completed specs

- [`SPEC-adaptive-decision-tracking`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-adaptive-decision-tracking/spec.md): Trace Adaptive choices affected by a changed assumption
- [`SPEC-adaptive-experiments`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261218-adaptive-experiments/spec.md): Use experiments to redirect adaptive development
- [`SPEC-adaptive-goal-pursuit`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261218-adaptive-goal-pursuit/spec.md): Pursue ambiguous goals through verified outcomes
- [`SPEC-adaptive-parallel-exploration`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261218-adaptive-parallel-exploration/spec.md): Compare competing approaches in adaptive development
- [`SPEC-adaptive-single-trial`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-adaptive-single-trial/spec.md): Compare one adaptive trial directly against the verified baseline
- [`SPEC-adaptive-staged-work`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261214-adaptive-staged-work/spec.md): Staged large-work flow for adaptive development
- [`SPEC-adaptive-steering`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-adaptive-steering/spec.md): Steer adaptive work and finish with the best verified result
- [`SPEC-adaptive-task-entry`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261218-adaptive-task-entry/spec.md): Run an explicit adaptive task in an SDD project
- [`SPEC-apply-code-sweep-findings`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-apply-code-sweep-findings/spec.md): Apply the remaining agreed code sweep findings
- [`SPEC-bugfix-cause-and-check-loosening`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261224-bugfix-cause-and-check-loosening/spec.md): Confirm bugfix causes and verify loosened checks
- [`SPEC-bugfix-origin-outside-boundary`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261224-bugfix-origin-outside-boundary/spec.md): Route a bugfix origin outside the boundary
- [`SPEC-close-sweep-follow-ups`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-close-sweep-follow-ups/spec.md): Close the small code sweep findings and open feedback
- [`SPEC-code-sweep-checklists`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-code-sweep-checklists/spec.md): Expand code-sweep checklists for list-detail separation and sweep findings
- [`SPEC-code-sweep-coverage-protocol`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-code-sweep-coverage-protocol/spec.md): Add mktemp scratchpad, checklist coverage tracking, and run protocol reference to code-sweep
- [`SPEC-compact-document-graph-cli`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-compact-document-graph-cli/spec.md): Compact the document graph commands before their first release
- [`SPEC-delivery-verification-routing`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261218-delivery-verification-routing/spec.md): Verify delegated work and route delivery requests consistently
- [`SPEC-diagram-examples`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261214-diagram-examples/spec.md): Show architecture and use case diagrams in devkit
- [`SPEC-dispatch-alpha`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-dispatch-alpha/spec.md): Dispatch work and collect results through acpx
- [`SPEC-document-content-graph`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-document-content-graph/spec.md): Trace structured content through UX interactions
- [`SPEC-document-graph-query`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-document-graph-query/spec.md): Query document relationships with read-only Cypher
- [`SPEC-document-graph-refresh`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-document-graph-refresh/spec.md): Refresh document relationships from Git changes
- [`SPEC-essential-review-p3`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-essential-review-p3/spec.md): Include P3 findings in essential review and triage
- [`SPEC-fix-trivial-triage-findings`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-fix-trivial-triage-findings/spec.md): Fix trivial findings during review triage
- [`SPEC-lean-doc-guidance`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261214-lean-doc-guidance/spec.md): Keep library documentation focused on actor goals and guarantees
- [`SPEC-list-minor-sweep-findings`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-list-minor-sweep-findings/spec.md): List the minor findings of a code sweep in its report
- [`SPEC-orchestrate-fast`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261224-orchestrate-fast/spec.md): Active delegation in orchestrate
- [`SPEC-orchestration-handoffs`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-orchestration-handoffs/spec.md): Clarify orchestration choices and worker handoffs
- [`SPEC-orchestration-patterns`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-orchestration-patterns/spec.md): Select shared orchestration patterns on demand
- [`SPEC-orchestration-reply-style`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-orchestration-reply-style/spec.md): Move lightweight reply guidance into orchestration stance and retire response-style bundle
- [`SPEC-oss-dispatch-feasibility`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-oss-dispatch-feasibility/spec.md): Evaluate open-source runners for agent dispatch
- [`SPEC-pi-ui-review-feasibility`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-pi-ui-review-feasibility/spec.md): Evaluate Pi for parallel UI reviews
- [`SPEC-polish-purpose-check`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261224-polish-purpose-check/spec.md): Check a polished skill against its purpose
- [`SPEC-polish-skill-verification`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261214-polish-skill-verification/spec.md): Verify skill behavior and delegation during polishing
- [`SPEC-product-review`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261215-product-review/spec.md): Product review skill for essential
- [`SPEC-retro`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261214-retro/spec.md): Review tool and skill use with a global retro
- [`SPEC-review-triage-loop`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-review-triage-loop/spec.md): Move code review and fixes to review-triage
- [`SPEC-sdd-task-entry`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261218-sdd-task-entry/spec.md): Run an explicit SDD task in an Adaptive project
- [`SPEC-shared-test-clock`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261212-shared-test-clock/spec.md): Shared test infrastructure for deterministic deadline tests
- [`SPEC-shared-workspace-backlog`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261222-shared-workspace-backlog/spec.md): Keep a shared backlog and lightweight Adaptive workspaces
- [`SPEC-shorten-spec-rule-packaging`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261223-shorten-spec-rule-packaging/spec.md): Shorten the governance rule packaging reference
- [`SPEC-task-approach-policy`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261218-task-approach-policy/spec.md): Resolve one development approach per task
- [`SPEC-unify-development-installation`](https://github.com/mjkimR/devkit/blob/v0.3.0/specs/2026-12/20261223-unify-development-installation/spec.md): Ship SDD and Adaptive in one optional development package and bundle
<!-- /handbook:generated -->
