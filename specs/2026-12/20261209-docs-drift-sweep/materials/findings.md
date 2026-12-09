## delivery A-M (P1 0, P2 4)
D1 CAP-DLV-delivery-workflows.md:28-29 "eleven ... subagents/" stale since 16f14cc50: 5 subagents + roles doc asset (bundle.toml:161-181,216-221). fix-doc auto
D2 CAP-DLV-delivery-workflows.md:360-361 session stage order wrong: commit-session precedes approval-session (sdd-session-feature.md:49,61). fix-doc auto
D3 CAP-DLV-cli-and-output.md:40,:105 + CAP-DLV-delivery-workflows.md:528 omit `envelope worker --scope-extensions-file` (envelope.py:194). add-doc auto
D4 adaptive commands.py:181 `new --parent` help says "top-level" though nesting limit removed (983a183e6; validation.py:68-77). fix help string auto
## architecture/steering (P1 3, P2 8) — all fix-doc auto; architecture is protected (Tier A grant needed)
A1 P1 ARCH-08-cross-cutting.md:29 retry modes IMMEDIATE/AFTER_FIX/AFTER_INPUT/NEVER vs Retry SAFE/AFTER_FIX/UNSAFE (advisory/types.py:31-36)
A2 P1 glossary.md:45,:39 rule phases syntax/hygiene/linter/contract vs Phase LINTER/HYGIENE (rules/models/contracts.py:22-24)
A3 P2 ARCH-06-runtime-view.md:58 phase order same
A4 P1 ARCH-06-runtime-view:73 worktree under .devkit/worktrees vs <base>-wt-<branch> (worktree/usecases/lifecycle.py:165-166); --unit only with --existing-branch
A5 P2 ARCH-06-runtime-view:40,:30 SYNC sentinel fields + execute_sync() (dist output.py:59-60; commands.py:117 SyncSelection.execute)
A6 P2 ARCH-05-3-command-plugins:33 HARNESS_COMMANDS missing exec (dist cli.py:69-79)
A7 P2 ARCH-05-3-command-plugins:24 reserved names missing shared (cli.py:64)
A8 P2 ARCH-05-3-command-plugins:11 + ARCH-05-1-containers:92-97 agt mounts also exec, maintenance (packages/devkit/pyproject.toml:23,27)
A9 P2 ARCH-05-2-components:195-214 no row maintenance_history (architecture.toml:296)
A10 P2 ARCH-05-1-containers:132 spec CLI list missing wave (spec cli.py:40)
A11 P2 glossary.md:28 .codex/skills wrong -> .agents/skills, agents .codex/agents (dist settings.py:9)
Q-A: viewer pyproject declares devkit-agt dep but architecture.toml:397 + no import -> drop dep (code) or update docs? (ask)
## READMEs/guides/development (P1 3, P2 11) — all fix/add-doc auto
R1 P1 ci-cd.md:192,195,174-178 release cmds need --baseline; tag vs root VERSION; changed wheels only (scripts/releases/cli.py:74-79; 324a51547). open: point to README Releasing instead of copy?
R2 P1 reference/shared.md:37 entry-point group -> devkit.shared.adapters (shared/usecases/service.py:26)
R3 P1 reference/host.md:16 group -> devkit.host.handlers (host/usecases/runner.py:21)
R4 P2 ci-cd.md:55 smoke*.py moved to tests/e2e (1f173db9b)
R5 P2 docs/README.md:24 get-context docs lists steering, + ux-objects.md
R6 P2 reference/distribution.md:62,:131 config tables add gates (+maintenance at 62)
R7 P2 distribution.md:257 bundle build removed
R8 P2 distribution.md:277,284-288 devkit bundle 4 instructions incl content-snapshot
R9 P2 guides/install/bundle-recommendations.md:48 maintenance 5 playbooks + testing preset
R10 P2 packages/devkit/README.md:8,39-48 add exec; rows isolated_execution, maintenance_history
R11 P2 packages/devkit/README.md:69-71 integration edges worktree/generated/project; add isolated_execution, maintenance_history edges
R12 P2 packages/devkit-docs/README.md:6 add supersession
R13 P2 README.md:73, ci-cd.md:87, setup.md:33 test-affected --tier; just test-e2e
R14 P2 reference/README.md:7-26 add exec/shared/maintenance-history/rules-library rows; fix viewer row cells
## documents/governance/traceability/viewer (P2 9)
G1 CAP-GOV-spec-rules.md:22,:631 Fifteen/ten -> 16/11 rules (docs bundle.toml presets.core; 8e4168e70). fix-doc auto
G2 CAP-GOV-spec-rules.md:99 kind-table defect -> RULES_EXECUTION_FAILED (evaluator.py:185,299). fix-doc auto
G3 CAP-GOV-spec-rules.md:566-567 VIOLATION status also fixed, consider (rules cli/output.py:84-91). fix-doc auto
G4 CAP-GOV-rules-engine.md:43 repositories/workspace/markdown.py -> models/markdown.py; layout omits changes,relocation,ownership,read_sessions. fix-doc auto
G5 CAP-DOCS-namespaces.md:134 DOCS_CONFIG_INVALID keys namespaces+evidence (repositories/config.py:37). fix-doc auto
G6 CAP-TRACE-code-entrypoints.md:307-308 declared_entrypoints not exported (cd828b630). fix-doc auto
G7 CAP-VIEW-repository-viewer.md:84-85 tab labels Roadmap/Files (NavigationRail.svelte:15-16). fix-doc auto
G8 ASK P2 viewer dashboard.ts:67-74,214-216 proposal status `review` vs vocabulary `reviewing` -> reviewing proposals vanish from dashboard; doc :96 too. fix-code
G9 ASK P2 viewer dashboard.ts:76-81,170 feedback severity uses friction, vocabulary critical|blocked|workaround|noise; noise -> unknown; doc :96. fix-code
## dist/cli/advisory/host/generated/search (P2 6)
H1 CAP-DIST-content-packages.md:157,:125-126 HARNESS_COMMANDS + exec, maintenance. fix-doc auto
H2 CAP-DIST-content-packages.md:209-217 maintenance 5 playbooks + testing preset. fix-doc auto
H3 CAP-DIST-sync-and-transactions.md:222,:278-283 config tables gates, maintenance; template merge="no-ff", [shared][subagents][development]. fix-doc auto
H4 CAP-DIST-context-and-playbooks.md:225 playbook get accepts --format json (da948b1d5). fix-doc auto
H5 CAP-GEN-tracked-artifacts.md:33 {devkit} -> -m devkit_dist (registry.py:69-71); also docstring registry.py:19. fix-doc auto
H6 CAP-HOST-lifecycle-observation.md:23-25 group devkit.host.handlers; module paths models/hooks, repositories/adapters/codex.py, usecases/runner.py. fix-doc auto
## other bundles (P2 3)
B1 devkit bundle instructions/consumption.md:39-40 "tool registration" in config.local.toml stale (mcp removed; local_config.py:21-25,68-70) -> name allowed local tables. fix-doc auto
B2 catalog maintenance playbooks/drift-reconciliation.md:22,26 condition "devkit-spec repository" -> where devkit-docs installed. fix-doc auto
B3 adaptive guidance/adaptive-dev-pointer.md:1 `approach=adaptive-dev` -> configuration.development.approach (JSON). fix-doc auto
Q: CAP-INT-mcp-services ID name still "mcp" (report-only); cli-tool bundle mcp layer generic (not drift)
## harness/gate/compact/collab/integration/worktree (P1 2, P2 5)
K1 P1 CAP-GATE-commit-gates.md:52,57-58,62 run_hook -> RunHookUseCase().execute (gate/__init__.py; b5143e508); also reference/gate.md:27,127. fix-doc auto
K2 P1 CAP-COLL-shared-artifacts.md:80 group devkit.shared.adapters (dup of R2). fix-doc auto
K3 P2 CAP-CMP-bounded-execution.md:62 test paths -> tests/integration/features/compact/. fix-doc auto
K4 P2 CAP-HARN-command-mount.md:149-155 exit-code table: SPEC_WORKER_CHECK_FAILED, accept --check, settle-conflicts, proposal check exit 1. fix-doc auto
K5 P2 CAP-HARN-command-mount.md:93-95 add proposal settle-conflicts. add-doc auto
K6 P2 CAP-HARN-agent-guidance.md:530 adaptive-dev:core also swarm-*, adaptive-import, agent-asset-conversion. fix-doc auto
K7 P2 CAP-HARN-agent-guidance.md:547-550 deep-research:core + discovery. fix-doc auto
## usecases/ux (P2 2)
U1 UC-import-third-party-agent-assets.md:74 `bundle validate` needs <bundle source> (cli/bundles.py:27-30). fix-doc auto
U2 UX-browse-formal-documents.md:24-25 add Scope selector; filters per kind (KnowledgeSidebar.svelte:41,56,65,82). add-doc auto (borderline)
U3 note: spec proposals.py:22-24 docstring says disclosure=; emits verification=/handoff= (421-428). fix docstring auto
## delivery P-W (P2 3)
W1 CAP-DLV-workflow-orchestration.md:63,:98 `requests` subcommand removed -> next --view requests (run.py:21-22,47). fix-doc auto
W2 CAP-DLV-workflow-definitions.md:130 drop `plugin` check class (checks.py:29-33; cb2e33eb1); also reference/workflow.md:109,:129 load_plugin_checks. fix-doc auto
W3 CAP-DLV-spec-bundles.md:180 workflow="bugfix" -> "sdd-spec-bugfix". fix-doc auto
W4 code docstrings: spec base/errors.py:312,:637 mention removed plan-intent gate; proposals.py:22-26 disclosure=/commit= (merge with U3). fix-docstring auto
## spec bundle assets (P2 4)
S1 skills/spec-next/references/post-handoff.md:4 accept_and_handoff leaves handoff not_started; only handoff --effort commits (native_plan_accept.py:372,393-397). fix-doc auto
S2 playbooks/feedback-hygiene/SKILL.md:84-86 rules check -p hygiene reports WORKTREE_STALE_BRANCH, not [STALE_BRANCH] (stale.py:279-290; worktree cli.py:292). fix-doc auto
S3 skills/spec-delegate/SKILL.md:50 drop `review` from envelope new --kind list (envelope.py:18; cli/envelope.py:182-186). fix-doc auto
S4 skills/spec/references/planning.md:26 + proposals-catalog.md:9,19,28 name `--with-target-docs` (cli/proposals.py:219). add-doc auto
S5 note: spec-orchestrate/SKILL.md.jinja:60 INTEGRATION_GENERATED_SEEDED attributed to generated check; code from integration (errors.py:72). P2 WRONG? verify
## cross-batch (P2 5) — auto
X1 CAP-DLV-delivery-workflows.md:504 "eleven role contracts" with D1
X2 devkit_dist/cli.py:16-18 docstring mounts + exec, maintenance
X3 packages/devkit-dist/README.md:11-12 + devkit exec, maintenance
X4 dist installation/config.py:72-75 comment reserved tables + maintenance
X5 reference/workflow.md:107 PluginError, :129 plugins lazily (with W2)
Groups: shared group R2+K2; host group R3+H6; mounts A6,A8,H1,R10,X2,X3; four playbooks H2+R9 (catalog README:128 reference); config tables R6,H3,X4; G1 agree with CAP-DOCS-document-model:584. Duplicate: U3 merged into W4.
Note (not drift, test gap): tests/e2e/smoke.sh:130,312 harness loop lacks exec, maintenance.
## Verdicts B-W (verifier 2)
passed: B1 (list presentation, shared too), B3, K1 (+prose :62), K2, K3, K4, K5 (route CAP-DLV-proposal-handoff), K6, K7 (don't suggest discovery; explicit-only), U1, U2, U3->W4, W1, W2 (+reference/workflow.md:107 PluginError, :129), W3, S1, S2, S3, S4 (run authoring get-context)
refuted: B2 (CAP-DLV-drift-reconciliation.md:42 states same condition; widening = contract change -> drop)
adjusted: W4 errors.py:312,:637-638 plan-intent; proposals.py:24-26 only disclosure= -> verification=, accept_and_handoff -> handoff=not_started; keep commit= for handoff --effort
adjusted: S5 reword to attribute INTEGRATION_GENERATED_SEEDED to integration result; keep token order per test_moved_target_guidance.py:98-112
## Verdicts D/A/R/G/H (verifier 1): 41 passed, 5 adjusted, 0 refuted
A9 code cite architecture.toml:62,71; also isolated_execution row missing
R1 adjusted: keep tag-vs-VERSION check; fix --baseline at :192,:195 and "every workspace distribution"/"every package wheel" at :174,:177
R4 adjusted: only scripts/smoke*.py -> tests/e2e/smoke_integration.py; scripts/smoke.sh stays
G2 adjusted: ":99 -> rule execution error (RULES_EXECUTION_FAILED; RULES_RUN_FAILED from callers that wrap the run)"
H3 adjusted: drop [shared]/[subagents]/[development] part; add gates, maintenance, worktree merge="no-ff"
G8/G9 passed ASK fix-code: viewer -> reviewing; severity noise, missing->unknown; update tests + CAP-VIEW:96
Q-A adjusted ASK: not drift; option drop viewer devkit-agt dep (pyproject + uv sources + ARCH-05-1-containers:154,:59 + supersession note); changes viewer install variant
Totals after verify: 69 findings (P1 8: A1 A2 A4 R1 R2 R3 K1 K2; P2 61); B2 refuted; U3 merged into W4
