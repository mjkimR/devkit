## B2 devkit integration package+bundles (P1 0, P2 4)
- F2.1 test_selective_releases.py:30-106 `repo` fixture rebuilds 5 wheels per test (28 uses, ~140 uv build) -> session template + per-test copy; P2 auto (move builder to tests/support)
- F2.2 scripts/releases/prepare.py:43 build driven by tests; test-only content-addressed build cache (key incl. mode bits; compose with builder= test); P2 auto-or-ask
- F2.3 test_release_cycles.py:13-24 imports other test module, uses fixture __wrapped__ -> move helpers to tests/support/testsupport; P2 ask
- F2.4 test_version_script.py:11-20,59-61 plain `uv run` against live repo may relock/sync -> UV_FROZEN=1 env; P2 ask
## B4 devkit-spec integration (P1 1, P2 6) — PARTIAL coverage: features/{scope,governance,policy,delivery,entrypoints,proposals}, worker/{inspect,scope_extensions,wave_check,wave_recovery}, package/help only skimmed -> needs follow-up finder
- F4.1 bundles/spec/test_workflows.py:149,163 write into module-scoped `synced` -> copy to tmp_path; P2 auto
- F4.2 test_workflows.py:36-53 duplicate of conftest synced_template; make synced_template session-scoped, drop dup; P2 auto
- F4.3 features/delivery/test_cleanup.py:353 flake: 10s scope git deadline under load (5/5 pass alone) -> inject deadline; P2 report
- F4.4 features/scope/test_read_access.py:44 dir/symlink cases in-process, keep fifo subprocess; P2 auto
- F4.5 features/worker/test_wave_pilot.py:150 tests only test-local helpers/stdlib -> delete or rewrite vs CheckWaveUseCase; P1 ask (mutation: none)
- F4.6 test_wave_pilot.py:81 threading assertions test the test; depends on real specs/2026-11 units -> keep product checks, drop threading/print, snapshot fixtures; P2 ask
- F4.7 bundles/spec/test_handoff_language.py:14-41 stub-echo asserts (tautological) -> drop/replace, move to features/delivery; P2 ask
- F4.8 features/policy/test_cli_policy.py:97 raises(Exception)+two codes -> concrete type, one code per case; P2 ask
## B6 devkit-dist (P1 1, P2 3) — large distribution files not exhaustively checked for copy-paste
- F6.1 integration/features/distribution/test_cli_contract.py:478 patches status.get_project_listing but commands.py imports by name -> inner `assert active` never runs; patch commands module; P1 ask
- F6.2 integration/features/shared/test_shared.py:261 13s: 103 real puts (~15 git spawns each) -> 1 put + write 102 envelopes directly; P2 ask (open q: keep real put?)
- F6.3 shared/repositories/local.py:55 fixed 10s deadline per op; 3 tests fail under load (concurrent puts) -> injectable deadline or cut redundant _eligible/discover git work; P2 report
- F6.4 integration/adapters/conftest.py == features/project/conftest.py (identical 49 lines) -> share; P2 auto
## B5 devkit-spec unit+e2e (P1 3, P2 13)
- F5.1 e2e/bundles/spec/test_sdd_baseline_scenarios.py:194-200 tautological (only rules check real) -> delete/merge; P1 ask (mutation covered by formal-baseline test)
- F5.2 same:203-216 exercises fixture code -> delete/merge; P1 ask
- F5.3 same:133-148,272-293 report() writes unread file + config show subprocess x10; tautologies; conditional assert L293; P2 ask
- F5.4 same:74-101 Exercise.__init__ per test (git init + 4 CLI) -> module template copytree; P2 auto
- F5.5 e2e/.../test_formal_document_lifecycle_scenarios.py:107-119,270-487 6 params 7-9s, ~30 CLI subprocesses each -> (a) module template auto (b) in-process CliRunner ask; P1
- F5.6 spec vs adaptive formal lifecycle files line-for-line dup, drifted, dead branches -> shared support parametrized by approach; keep both approaches ≥1 role; P2 ask (open q: helper home)
- F5.7 same:184-200 reconcile_snapshot self set-arithmetic logged as "rejected" -> drop or real rules-failure check; P2 ask
- F5.8 same:315-316,567-586,255-267 tautologies, exec of test's own file, unread observations -> remove; P2 ask
- F5.9 e2e/features/delivery/test_integration.py:138-274 `_complete_bugfix_spec` dead helper -> delete; P2 auto
- F5.10 test_integration.py:437-466 accepts exit 0|1 and two statuses -> assert one outcome; P2 ask
- F5.11 test_integration.py:422-434 accepted_handoff_base per test (17) -> module template + worktree re-add; P2 auto
- F5.12 test_integration.py:284-410,734-781 _complete_feature_spec rebuilt 7x -> module template; P2 ask
- F5.13 tests/support/spec_support/delivery.py:36 synced_template module->session; P2 auto (same as F4.2)
- F5.14 e2e/.../test_plan_accept_cli.py:103-112 vs :427-453 -> fold invalid --mode row into table; P2 ask
- F5.15 e2e/features/proposals/test_spec_new.py:36-185,258-295 in-process tests in e2e (excluded from test-affected) -> move to unit/integration; P2 ask
- F5.16 unit/.../test_boundary_extensions.py:36-38 weak `assert task.annotation_errors` -> also values + error content; P2 ask
## B9 adaptive/catalog/viewer (P1 0, P2 9)
- F9.1 adaptive e2e test_formal_document_lifecycle_scenarios.py:207-403 dup of spec (see F5.6); adaptive bundle ships no rules -> shared support, adaptive keeps 1 param; P2 ask
- F9.2 viewer test_server.py:302-336 + test_worktree.py:184-234 3x2 matrix over path-agnostic reader -> one representative per level; P2 ask
- F9.3 viewer test_namespace_roadmap.py:100-114 dup of parametrized :26-47 -> move contract marker, delete; P2 ask
- F9.4 catalog/adaptive prose change detectors (whole-sentence `in`) and adaptive term-anywhere weakness -> assert_rule; P2 ask (files: catalog test_verification_ownership.py:15-21, test_maintenance_history.py, test_bundles.py:283-285,416-419, e2e design_explore & app_uiux_improve installed_consumer; adaptive test_adaptive_dev_documents.py:142-165)
- F9.5 viewer frontend SddViewer.test.ts:79,81,146,197 fixed setTimeout sleeps; absence asserts prove nothing -> fake timers; P2 ask
- F9.6 viewer FormalReading.test.ts:368-420 reads 5 live repo docs, asserts prose; times out under load -> frozen fixtures; P2 ask
- F9.7 adaptive e2e test_installed_consumer.py:110 pins docs instruction count ==11 -> required subset; P2 ask
- F9.8 viewer test_cli.py:113-115 test_port_range only exit 2 -> assert message names --port/range; P2 ask
- F9.9 catalog test_deep_research.py:221-227 asserts spec bundle wording -> move to devkit-spec; P2 report
## B7 devkit-docs (P1 1, P2 3)
- F7.1 integration/features/documents/test_formal_kinds.py:159-161,198-201,231-236 negative controls pass on leftover violations (probe confirmed) -> assert specific file+message; P1 ask
- F7.2 unit/features/documents/test_memo.py:245-246 fingerprint "versions" half proves nothing -> monkeypatch inputs, assert differs; P2 ask
- F7.3 evidence test stubs duplicated x6 + status_overlay dup of active_work install -> parametrize record_runs(index), install(group); P2 auto
- F7.4 bundles/docs test_style_source_guidance.py:11-20, test_supersession_guidance.py:11-13 raw read_text phrase pins -> text()/assert_rule; P2 ask
## B3 devkit integration features (P1 1, P2 2) — partial reading (pattern/AST scan for most files)
- F3.1 integration/features/integration/test_pull_request.py:96 remote_service + test_cli.py:84,420: FakeGitHub uses real 20s NETWORK_BUDGET/5s timeout vs real monotonic -> flake under load (3/3 alone) -> monkeypatch budget/timeout or override _remaining; P1 auto
- F3.2 gate/test_registry_and_runner.py:305 5s from STOP_GRACE -> monkeypatch STOP_GRACE 0.5 (precedent compact/test_execute.py:227); P2 auto
- F3.3 compact/usecases/execute.py:437-466 _stop waits full 5s grace on macOS for `sh -c "a; b"` -> investigate; P2 report
## B8 core/cli/advisory/starter/tools + rule tests (P1 0, P2 7)
- F8.1 tools/devkit-dev/.../rules/{architecture,usecase-boundaries}/tests/test_rule.py helpers drop file/line; `any(substr in msg)` -> exact (path,line,msg); P2 ask
- F8.2 weak any/truthy asserts in task_coverage:119,152; decision_supersession:50,72; document_reference:52,122-135,497,678,768; id_convention:596,631,765,819; document_summary:106; ux_links:95-142 -> exact findings; P2 ask
- F8.3 tools/devkit-dev/tests/integration/test_architecture.py:10,16 (4.2s+5.8s) duplicate CI rules-check -> drop or separate suite; P2 ask
- F8.4 `_parses_through_the_shared_cache` copied in 5-7 rule tests -> shared helper in devkit_agt rules testing (public surface q); P2 ask
- F8.5 rule tests run git without stripping GIT_* (reconcile_contract, code_entrypoints, document_reference, steering_documents) -> env filter like secret_leak; P2 auto
- F8.6 docs spec_format/tests/test_rule.py:13 TODAY at import, midnight flake -> inject/accept adjacent date; P2 auto
- F8.7 devkit-core test_git.py:48-51,111-116,138-139; test_git_helpers.py:115-119 assume tmp_path outside git -> GIT_CEILING_DIRECTORIES; P2 auto
## B4a spec integration scope/gov/policy/entrypoints/package (P1 1, P2 4)
- F4a.1 features/scope/test_collection.py:256-265 `or pairs_total == 0` always true (probe) -> add second task, assert incomplete; P1 ask (mutation: removing compute.check passes)
- F4a.2 test_collection.py:110-112 patches location.load_token, callers import by name -> patch flow.load_token or spy file; P2 ask
- F4a.3 test_collection.py:540-544 duplicate of stronger test_collection_horizon.py:221-235 -> delete; P2 ask (mutation: none)
- F4a.4 entrypoints/test_derive.py:35-63 devkit-docs pure-function tests (only coverage) -> move to devkit-docs unit; P2 ask
- F4a.5 entrypoints/test_apply.py:108-181, test_derive.py:97-180,336-459, test_cli.py:234-252 pure string tests in integration -> move to unit; P2 ask
## B1 devkit unit+e2e (P1 3, P2 5)
- F1.1 e2e/package/test_affected_tests.py:22-29 each select builds new Workspace (1.5-4s); memoize ROOT Workspace in fixture subclass (identical results 6/6) -> ~150-200s worker CPU; P1 auto
- F1.2 e2e/features/isolated_execution/test_lifecycle.py:258-269 ProcessLookupError flake under load; fixed sleeps -> gate file + poll; P1 auto
- F1.3 e2e/features/integration/test_base_advance.py:339-350 wall-clock <5s over whole integrate -> time only lock wait; P1 ask
- F1.4 e2e/features/worktree/test_lifecycle.py:615-644 autouse module template 2.65s for 4/49 tests -> non-autouse fixture; P2 auto
- F1.5 isolated_execution/test_lifecycle.py:129-137 SIGINT after fixed 0.2s, outcome discarded -> assert outcome/readiness; P2 ask
- F1.6 isolated_execution/test_lifecycle.py:160,186,321 fixed sleeps (~1.7s) -> poll; P2 auto
- F1.7 tier placement (unit test_runs.py real git; test_affected_tests in e2e; many e2e in-process) -> P2 report
- F1.8 e2e/features/gate/test_hooks.py:86-204 `code != 0` vs contract exit 2 -> ==2; P2 ask
## B4b spec integration delivery/proposals/worker (P1 0, P2 15) — paths under packages/devkit-spec/tests/integration/features/
- F4b.1 synced_template session scope (=F4.2/F5.13); xdist grouping = ask
- F4b.2 delivery/test_handoff_commit.py:97,72,204,133,157 overlapping full handoffs -> fold :97 into :204, :157 into :133 (keep base checks); P2 ask
- F4b.3 test_handoff_commit.py:122 uses big synced base for git status parsing -> make_repo; P2 auto
- F4b.4 delivery/test_handoff_error_modes.py:78 unspecced lambdas, private _commit_handoff; covered by real-hook tests -> move unique checks to :157, drop; P2 ask
- F4b.5 delivery/test_handoff.py:146, test_spec_initialization.py:49 only exit 0 + absence -> assert primary result; P2 ask
- F4b.6 proposals/test_decomposition_fixture.py:89-104 self-edit asserts -> product checks; P2 ask
- F4b.7 proposals/test_proposal_accept.py:353-378 single-file case guards wrong proposal -> snapshot PROP-solo; P2 ask
- F4b.8 proposals/test_settle_conflicts.py:292 all() on possibly empty list -> exact unsettled list; P2 ask
- F4b.9 worker/test_wave_recovery.py:93-107 only returncode!=0 -> assert Hold: reason; P2 ask
- F4b.10 worker/test_scope_extensions.py:177-187 CLI only exit 1 -> outside_scope + code; P2 ask
- F4b.11 worker/test_worker_inspect.py x7 + test_scope_extensions.py:180 copied monkeypatch block -> helper; P2 auto
- F4b.12 proposals/test_proposal_cli.py:170-199 date.today() midnight -> freeze; P2 auto
- F4b.13 test_proposal_cli.py:242-282 text/json halves duplicated -> parametrize; P2 ask
- F4b.14 delivery/test_session_units.py:9-12 agt signature change-detector in spec -> move/delete; P2 ask
- F4b.15 pure in-memory tests in integration (test_approval_error_modes, test_handoff_error_modes:24-74, test_binding_guidance, test_proposal_report:74) -> unit; P2 ask
## CROSS-BATCH (X1-X11)
- X1 git isolation: core conftest == 2 dist conftests; 28 local git helpers inherit GIT_*; shared coresupport/git.py autouse isolated_git (+ceiling) -> supersedes F6.4, merges F8.5(git env), F8.7; P2 ask
- X2 agt e2e/integration features/integration conftest identical 74 lines -> testsupport/integration.py, apply with F3.1; P2 auto
- X3 Exercise harness x3 (spec lifecycle, adaptive lifecycle, sdd_baseline) -> docs_support/formal_lifecycle.py; merges F5.6,F9.1,F5.4,F5.5a; order F5.7/F5.8, F5.1/F5.2 first; P2 ask
- X4 spec synced templates: session synced_template + committed_synced_template; merges F4.2,F5.13,F4b.1; consumers F5.11,F5.12,F4b.3; F4.1 first; P2 auto
- X5 wheel builds repeated (docs/adaptive/catalog consumers + release tests) -> distsupport/wheels.py content-addressed cross-worker cache; merges F2.1,F2.2; F2.3 helper home; P2 ask
- X6 deadline flakes: per-test monkeypatch owning constant (F6.3,F4.3); F3.1 github budget migrate to core Deadline = report; NEW spec test_proposal_handoff.py:819 `<0.5s` ReDoS guard -> <5; P2 auto
- X7 midnight flakes: F8.6, F4b.12 + NEW docs governance/test_kind_table.py:74, agt workflow/test_handoff.py:241 -> before/after window or today param; P2 auto
- X8 docs_support/bundle_text.py == spec_support/bundle_text.py -> distsupport/bundle_text.py reader factory; apply before F7.4/F9.4/F4.7; P2 auto
- X9 rule-test helpers into devkit_agt rules testing = public capability change -> report; merges F8.4, F8.5 rule part; F8.1 same edit
- X10 tier policy: F1.7,F4a.4,F4a.5,F4b.15,F5.15,F5.5b -> one policy decision (e2e excluded from test-affected); report
- X11 order: (a) F4b.4 retarget to merged :133 + F4b.15 together; (b) F1.2/F1.5/F1.6 one poll helper; (c) F4.5+F4.6 together; (d) F4a.3 delete last; (e) F5.9 before F5.12

# Verifier verdicts

## Verifier docs/small/viewer: all 20 passed
- F8.2 narrow: drop ux_links (already exact tuple membership)
- F8.3 duplication true but alone 0.82s total -> low payoff; ask keep/drop
- F8.7 fix must set GIT_CEILING after _isolated_git strip; trigger: devkit run TMPDIR inside .git
- F9.5 remedy: flush promises / waitFor aria-pressed, not fake timers
- F9.6 real-doc read may be deliberate -> separate suite vs fixtures (ask)
- F7.3 auto ok (assertions unchanged)
## Verifier devkit/dist: all 19 passed
- F1.1 P1 auto confirmed (3.7s/select, 55 sites); memo only for root==ROOT
- F1.3 -> P2 ask (risk, not seen)
- F1.4 39 tests not 49; auto ok
- F1.6 saving ~0.3-0.6s; auto only :160,:321 poll for leader exit
- F1.8 sites 86,92,133,146,175,185,192 (exclude :113)
- F2.1 template copy must include originals/, rewrite baseline URLs, root
- F2.2 -> ask: builder default bound at def time (product change needed); keep one uncached rebuild-equality test
- F2.4 add UV_NO_SYNC too
- F3.1 fix = fake _remaining not reading clock (not raising budget); failure WAS observed in finder batch run -> P1 auto with that method
- F6.3 report (only product fix)
- F6.4 -> ask / merged into X1; don't hoist autouse wider
## Verifier spec: 42 passed, 2 refuted
- F4.7 refuted in part: only the `status == "handed_off"` echo is tautological; `authority` and the auto-mismatch guard test are real. Drop only the status echo.
- F4a.3 refuted: the :540 test alone pins two no-input calls -> one entry. Keep it.
- F4a.4: only normalize/covers/overlaps move (entrypoint_bearing already tested in devkit-docs).
- F4a.5: only the pure subset moves (set_entrypoints, collapse, parse_boundaries, classify, feedback_file, aggregate, exclude/select, unmatched_selectors, candidates); tests that write files stay.
- F4b.11 -> ask (refactor helper). F4b.13: shared setup helper + two tests, not a parametrized branchy test.
- F4b.14: agt already covers the explicit-source contract; delete the spec copy.
- F5.5: P2; (a) template saves little; (b) in-process CLI not adopted (e2e subprocess boundary kept).
- F5.4: confirm no synced file stores the absolute workspace path before templating.
- F5.12: per-variant seeds needed; F5.9 first.
