# Code-sweep findings (verified)

Source: code-sweep audit at main 89d5fe4d2 (MCP excluded) with verifier corrections. IDs are referenced by spec.md decisions.

Abbrev: AGT=packages/devkit/src/devkit_agt, DIST=packages/devkit-dist/src/devkit_dist, SPEC=packages/devkit-spec/src/devkit_spec, DOCS=packages/devkit-docs/src/devkit_docs, VIEW=packages/devkit-viewer, ADP=packages/devkit-adaptive/src/devkit_adaptive

## devkit-viewer
V1 [P1 ask] VIEW/frontend/src/SddViewer.svelte:39,52-54 + state/theme.svelte.ts:4-13 — theme prop defaults 'dark', App never passes it, so saved `sdd-theme` never restored (reload always dark). Fix: optional prop w/o default, or drop persistence.
V2 [P2 ask] VIEW/frontend/src/api/documents.ts:295-306 (+:228) — second image loop dead after sanitize hook; redundant srcset removal.
V3 [P2 ask] SddViewer.svelte:241-258,293-300 + DocumentViewer.svelte:128-129 — currentBlob.html eager render never displayed (wasted render+DOMPurify per open); unused `content` local.
V4 [P2 ask] api/documents.ts:46-56, api/artifacts.ts:17-24, SddViewer.svelte:242-250 — 3 copies of base64/utf-8 blob decoding.
V5 [P2 ask] api/roadmap.ts:113-120,136-137 — `!/proposal.md$/` always false: all blob errors silently dropped (network/5xx too).
V6 [P2 ask] proposal-anchor regex x5 (planning.ts:15, roadmap.ts:32, dashboard/loading.ts:34, KnowledgeViews.svelte:262, dashboard.ts:136), feedback predicate x2 FE + worktree.py:172 — add isProposalPath/isFeedbackPath.
V7 [P2 ask] milestones.ts:76-91 vs dashboard/loading.ts:63-82 (+roadmap/documents/artifacts) — 6-way blob read pool duplicated; readBlobs helper.
V8 [P2 report] milestones.ts:19-68 + roadmap.ts:111-125 vs browse/repositories/worktree.py:147-230 — client re-implements server milestone/proposal discovery.
V9 [P2 ask] features/dashboard/DashboardView.svelte:157-206 (+280-283) — hidden sr-only "AI Assistant Instructions" block read to screen readers; no spec covers it; pinned by DashboardView.test.ts:59-65.
V10 [P2 ask] VIEW/pyproject.toml:14-18 — depends on devkit-agt, imports only devkit_dist + devkit.advisory (transitive).
V11 [P2 ask] api/repository.ts:6-85 — `any`-typed data source, unused TreeItem.sha, array branch for shape server never sends.
V12 [P2 ask] api/roadmap.ts:3 + dashboard.ts:1 — pass-through re-export of isMilestonePath.
V13 [P2 ask] knowledge/BundleHeader.svelte:12,25 — unused `view` prop.

## devkit-core/cli/advisory/adaptive/catalog/starter, tools/devkit-dev, scripts
S1 [P2 ask] scripts/affected_tests.py:140 — UNTESTED_PREFIXES lists nonexistent scripts/smoke_integration.py (moved to tests/e2e); root tests/e2e edits fall to full suite.
S2 [P2 ask] scripts/releases/metadata.py:99 — selected() mutates `changed` in place; prepare.compute relies on aliasing.
S3 [P2 ask] packages/devkit-adaptive/pyproject.toml — imports devkit_dist at runtime but declares it only in dev group (transitive via docs→agt→dist).
S4 [P2 ask] ADP/base/errors.py:94 — NestingDepth/ADAPTIVE_NESTING_DEPTH never raised; documented legacy.
S5 [P2 ask] scripts/_lib.sh:18 — project_version() zero callers.
S6 [P2 ask] scripts/affected_tests.py:1196 — `--e2e` compatibility alias for --tier all (repo has no-shims decision).
S7 [P2 auto] ADP/base/errors.py:14-181 — 23 docstrings restating class names.
S8 [P2 auto] scripts/releases/prepare.py:213, artifacts.py:61,93,95 — function-local imports with no laziness reason.
S9 [P2 report] packages/devkit-catalog/.../cli_tool/bundle/rules/*/rule.py — 5 rules duplicate check() prologue and helpers.

## devkit-spec
P1x none.
SP1 [P2 ask] SPEC/base/units.py:16 — SPEC_DIR unused.
SP2 [P2 ask] SPEC/features/scope/models/model.py:214 — Record.public_dict() no caller.
SP3 [P2 ask] SPEC/features/delivery/usecases/native_plan_accept.py:236 — self.setup written never read.
SP4 [P2 auto] SPEC/features/proposals/usecases/handoff.py:1370-1377 — duplicate guards already raised at 406-415.
SP5 [P2 ask] handoff.py:861-864 — legacy supersedes placeholder string never scaffolded.
SP6 [P2 auto] SPEC/features/scope/services/collection.py:372 — always-true condition.
SP7 [P2 auto] SPEC/features/entrypoints/repositories/bundle.py:129-131 — unreachable except ValueError.
SP8 [P2 auto] SPEC/features/governance/usecases/spec_lifecycle.py:36 — orphan comment.
SP9 [P2 auto] SPEC/features/governance/usecases/hygiene.py:89,100,104 — redundant local import, config read per doc in loop, redundant kind test.
SP10 [P2 auto] SPEC/features/governance/services/applicability.py:39-76 — in-unit predicate x3 → _in_unit.
SP11 [P2 auto] SPEC/features/delivery/usecases/cleanup.py:121-124 — _sweep copies _worktree_records filter.
SP12 [P2 auto] SPEC/features/proposals/usecases/report.py:59,63 — literal 59 vs SLUG_LIMIT.
SP13 [P2 ask] retained-base predicate x4 (native_plan_accept.py:69, native_handoff.py:132, report.py:134, policy/repositories/branches.py:121) w/ raw "dev-"/"plan-".
SP14 [P2 ask] `any(w.startswith("sdd-"))` x8 across 4 modules → is_sdd_owned.
SP15 [P2 ask] NOT_APPLICABLE dup worker/usecases/inputs.py:66 vs entrypoints/services/derive.py:30.
SP16 [P2 ask] entrypoints/cli/commands.py:51,104 imports private _check_options; usecase lacks validation.
SP17 [P2 ask] delivery/cli/proposals.py:609 — CLI computes source_sha that usecase already computes.
SP18 [P2 report] proposals usecases helper import cycles (scaffold/specs/roadmap/backlog).
SP19 [P2 report] devkit-spec calls devkit-agt privates (IntegrationService._prepare/_compose_execute, lifecycle._prepare). (Also AGT batch.)
OQ: handoff.py:179-182/_drop_legacy_block self-declared removal condition.

## devkit-docs
D1 [P2 ask] DOCS/features/evidence/services/marks.py:18 CONTRACT unused.
D2 [P2 ask] DOCS/features/documents/models/rules.py:54 capability_rules() test-only.
D3 [P2 ask] DOCS/features/documents/repositories/index.py:169-175 TERMINAL_STATUSES test-only export.
D4 [P2 ask] DOCS/features/governance/usecases/decision_supersession.py:117 unused ctx param.
D5 [P2 ask] DOCS/features/documents/cli/commands.py:59-62 imports 4 private browse helpers.
D6 [P2 ask] _check_page dup browse.py:304 / evidence/usecases/report.py:139 → utils/paging.
D7 [P2 ask] milestone status vocab hand-written x4 (index.py:237, milestones.py:26, id_convention.py:158, spec_format.py:258) + devkit-spec x2; case handling differs.
D8 [P2 auto] DOCS/features/documents/services/dependencies.py:26 raw "completed" vs COMPLETED.
D9 [P2 ask] evidence/usecases/validate.py:86-92 _shown re-implements marks.rule_arguments rendering.
D10 [P2 ask] "not a rule ID" diagnosis dup sources.py:109 / marks.py:42.
D11 [P2 ask] document_reference.py:193,554 related_* set dup.
D12 [P2 auto] evidence/usecases/collect.py:56-57,111 _run_source forwarding wrapper.

## devkit-dist
DI1 [P2 ask] bare SYNC_COMMAND="devkit sync" (DIST/features/project/models/receipt.py:11; repositories/receipt.py:332-387; installation/guidance_block.py:59,62; host/usecases/status.py:68, runner.py:72) used in advisory fixes — contradicts ADR keep-uv-run; two same-named constants differ.
DI2 [P2 ask] DIST/features/project/repositories/receipt.py:79 READER_MODULES unused.
DI3 [P2 ask] DIST/features/shared/repositories/local.py:348-384 list_live generality unused since viewer Shared tab removal.
DI4 [P2 ask] DIST/features/distribution/services/installation/config.py:560 update_config test-only (41 test files).
DI5 [P2 ask] DIST/features/distribution/cli/configuration.py:24-28 `config show --effective` no-op flag still in guidance/docs.
DI6 [P2 auto] DIST/features/shared/usecases/service.py:107,122,131 redundant local imports.
DI7 [P2 auto] DIST/features/distribution/services/bundles/invocation.py:89 raw BOM literal vs frontmatter.BOM.
DI8 [P2 auto] DIST/features/distribution/usecases/sync.py:732 codex hooks set-comprehension + hard-coded path.
DI9 [P2 auto] hard-coded "uv run devkit ..." strings (snapshots/operations.py:102,105; host/models/errors.py:14-35; bundles/guidance.py:21; installation/guidance_block.py:45,53) → devkit_command.
DI10 [P2 auto] installation/playbook_skill.py:6, workflow_skill.py:6 MANAGED_ROOT hard-codes MANAGED_PATH.

## devkit-agt rules+workflow
R1 [P2 auto] AGT/features/rules/services/evaluator.py:124 raw "hygiene" vs Phase.HYGIENE.
R2 [P2 auto] evaluator.py:165, rules/usecases/project.py:205 literal code vs ChangeEvidenceNotice.code.
R3 [P2 ask] active-rule test dup project.py:164-169 / evaluator.py:120-125.
R4 [P2 ask] override narrowing dup project.py:312 / context.py:93.
R5 [P2 auto] rules/usecases/context.py:56 hard-coded managed/overrides prefixes vs is_pinned.
R6 [P2 ask] rules/repositories/workspace/cache.py:496-500 inconsistent stale-key invalidation.
R7 [P2 ask] rules/models/markdown.py:132-194,416 three backtick-run matchers.
R8 [P2 ask] markdown.py:362 fenced_lines test-only.
R9 [P2 auto/ask] rules/cli/output.py:41,46 identical _quote/_value (auto); shared quote helper across packages (ask).
R10 [P2 ask] workflow/repositories/project/config.py:36 POLICIES dup GATE_POLICIES.
R11 [P2 ask] workflow/usecases/commit_envelope.py:94-104 no-op re-raise handlers.
R12 [P2 ask] rules/__init__.py, workflow/__init__.py facades: many exports unused/test-only.
R13 [P2 report] workflow/services/envelope/model.py:434-515 file I/O in services layer.

## devkit-agt other features
A1 [P2 ask] AGT/features/worktree/usecases/lifecycle.py:871-917 _session/_kill_group copies devkit_core/core/git.py:196 _run_in_session.
A2 [P2 ask] private names used as API: worktree/usecases/planning.py:27-37 imports 7 lifecycle privates; devkit-spec → lifecycle._prepare, IntegrationService._prepare/_compose_execute; integration/usecases/pull_request.py:284,494,498 (merges with SP19).
A3 [P2 ask] worktree/compact/generated/integration/gate __init__ re-exports with no consumer.
A4 [P2 auto] AGT/features/integration/usecases/service.py:393,430,438,616 literal codes vs class .code.
A5 [P2 auto] integration/services/providers.py:34 POST_FINISH_GROUP dup worktree GROUP.
A6 [P2 auto] maintenance_history cli.py:137,235 + services/runs.py:144 outcome tuple x3 → OUTCOMES.
A7 [P2 ask] generated/usecases/engine.py:226 unused checkout param.
A8 [P2 auto] maintenance_history/services/runs.py:156 dead store record.json.
A9 [P2 ask] worktree/usecases/planning.py:51 type: ignore removable by explicit tuple.
A10 [P2 ask] worktree/usecases/stale.py:50 GhRunner alias.
A11 [P2 auto] worktree/usecases/lifecycle.py:212 function-local import.

## Cross-batch
X1 [P2 ask] DEVKIT="uv run devkit" copied in devkit-docs/base/errors.py:14 and devkit-spec/base/errors.py:14 (+2 equality tests); move AGENT_INVOCATION/devkit_command to devkit_dist.base.
X2 [P2 auto] AGT rules/usecases/related.py:76, worktree/usecases/stale.py:83, isolated_execution/cli.py:100 literal "uv run devkit" → devkit_command.
X3 [P2 auto consts / ask literal sweep] devkit-spec FEEDBACK x4, PROPOSAL_PREFIX dup of devkit_docs.base.layout; "PROP-" literal ~18 modules; scaffold.py:241 dup of units.py:21 path.
X4 [P2 ask] third limit/offset check SPEC entrypoints/cli/commands.py:105 (extends D6).
X5 [P2 report] SPEC scope/repositories/collection_git.py:22-80 third git runner; deadline.py docstring false.
X6 [P2 ask] docs/spec/viewer/adaptive pyproject: undeclared direct imports (devkit_dist, devkit.advisory) — one policy (S3+V10).
X7 [P2 report] viewer worktree.py/planning.py re-encode docs/spec layout grammar.
Merges: SP19=A2; DI1+DI9+X1+X2; S3+V10+X6 (conflicts with X7 option); D6+X4; A1+X5; R12+A3; R5+DI10; S8+A11+DI6+SP9-local-import; V6 after V8; R9 +compact/cli.py:54, workflow/cli/render.py:24; SP13 + worker/usecases/inputs.py:90, scope/services/observation.py:94,150.

## Handed over by remove-mcp worker (main be05c0159)
H1 [P2 ask] `start(before_step=...)` hook (worktree lifecycle start) has no production caller after MCP removal.
H2 [P2 ask] `HandoffProposalUseCase.execute(before_registration=...)` (devkit-spec proposals handoff) has no production caller after MCP removal.
