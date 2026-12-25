# Planning turn 1: rechecked evidence and options

Measured at worktree HEAD `bd4aac626` (base `9515271bd`). Sources: historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/scout-01.yaml` (code and
compatibility), `scout-02.yaml` (normative sources), `scout-03.yaml` (guidance and tokens), `scout-04.yaml` (autohub,
overlap, Phases 3-4). Reads outside the worktree were read-only: the sibling repositories autohub, agents, app-common,
rside, resource-indexer, setup-scripts, the base checkout `repos/devkit` and the
`devkit-wt-plan-challenger-and-planning-direction-balance` worktree.

## 1. Draft claims versus measurement

| Draft claim | Measured | Effect on the decision |
| --- | --- | --- |
| 400-800 Host-less-only tokens per task | About 130-200 words per spec-feature workflow read, 50-80 per session workflow read: about 100-300 tokens (1.3-1.5 tokens per word assumed, no tokenizer). The draft's 355 and 417 word figures count exception, merge and lint text local work needs | Token gain is 2-4 times smaller than drafted |
| Phase 1b collapses Jinja for a token win | The local render already drops all 15 cloud branches; local agents read 0 words of them. What they read is unconditional Markdown | Phase 1b saves about 0 tokens; its value is maintenance only |
| 15 branches in 9 files, list includes `backlog.md.jinja` | 15 in 9 confirmed; `backlog.md.jinja` has no branch (plain "Cloud Agent" text at line 64); the 9 files have no other Jinja variables | List correction |
| Code switch about 97 lines | About 93 real lines in 15 files; the draft omits `usecases/commands.py`, `services/installation/receipt.py`, `project/models/receipt.py`, `project/usecases/configuration.py`, `services/installation/config.py` | Scope correction |
| About 40 tests, 750 lines, 15 files | 62 test functions, 24 files, about 1,054 body lines (39 spec guidance tests parametrized over `local`/`cloud`) | Maintenance saving larger than drafted |
| Phase 2 about 8-10 files | About 30 files (25-35); the three-way repair is an `ADR-proposal-acceptance` decision, so a superseding ADR | Phase 2 about 3 times the drafted cost |
| autohub pipeline use is rare | autohub still dispatches Codex cloud agents on draft PRs (dispatch code changed 2026-11-05 and 2026-11-17); its prompt says "Follow the repository instructions" and its `AGENTS.md` devkit block says start with `/spec`; it renders `local` | The cloud render is used by no consumer; autohub agents already read the local (Host) text |
| `ARCH-04-1-ecosystem-boundaries` autohub envelope claims stale | Confirmed false at lines 77 and 80 | A Living Spec correctness defect under every option |
| `CAP-DLV-delivery-workflows` 463-464: direct-mode Host envelopes | Those lines are runner-check rows; the text is `worker-records.md` section 1-2 and `CAP-DLV-delivery-workflows.md:483` | Citation correction |
| `ARCH-04-2-delivery-policy` section 2 modes clause | It is section 1 principle 2, line 22 | Citation correction |
| Phase 4 engine files at the drafted paths | 1,382 lines at `models/checks.py`, `models/definition.py`, `usecases/evaluate.py`, `services/definition/validation.py`; runner and exception logic serves local work | Phase 4 stays a rewrite |

## 2. Compatibility facts for removing the switch

- The receipt reader is strict (`receipt.py:24-33`, unknown keys are `RECEIPT_INVALID`;
  `CAP-DIST-sync-and-transactions` "one current schema, with no version dispatch"). All six sibling receipts and this
  repository's carry `"execution_environment": "local"`. A bare removal breaks every consumer's sync, status and
  context.
- The local-render digest includes the field (`local_render.py:82-87`). A writer that stops writing it changes each
  receipt once; `devkit sync --locked` (every sibling CI) refuses with `RECEIPT_STALE` until the consumer commits a
  plain sync. Pins move explicitly, so this lands at each consumer's next pin bump.
- `[execution]` is on the local and shared allow-lists (`local_config.py:68-70`, `config.py:80-97`); dropping it turns
  a stale table into `CONFIG_LOCAL_KEY_FORBIDDEN` or `CONFIG_INVALID`. Only the base checkout has a
  `config.local.toml`, holding only `[presentation]`. No sibling config uses `[execution]`.
- No sibling script or CI passes `--cloud` or `--local`; only the base checkout's `guides/INSTALL_GUIDE.md:244-246`
  documents them.

## 3. ADR routing (corrected by historical Git `f5b7f8a2d297fc2aff72636da96b9c8823d544b8:docs/proposals/PROP-host-only-delivery-model/envelopes/challenger-01.yaml` findings 1 and 2)

- New ADR retiring `cloud-pr` and the Cloud Agent role (the mode taxonomy and its MUST at
  `ARCH-04-2-delivery-policy:22` have no deciding ADR). It supersedes in part: `ADR-orchestration-workers` decision
  drivers 100 and 105; `ADR-proposal-acceptance` 35, 163 and 206 where autohub or the Cloud Agent is a decision actor,
  unless a neutral actor keeps their meaning; under full Phase 1b, `ADR-configuration-language-and-rendering`
  104-105, 112 and 146-172, plus 154-158 ("no legacy reader") because the receipt reader must tolerate the field.
- Phase 2 only: folding plain `accept` and the repair matrix supersedes `ADR-proposal-acceptance` in part.
- In-place repair for names and references only: `ADR-orchestration-workers:247`, `ADR-delivery-classification:186`,
  `ADR-verification-execution-ownership:40`, `ADR-mcp-runtime-and-shared-artifacts:147`.
- Unchanged: `CAP-DLV-test-management` rule 14 and its `ADR-verification-execution-ownership` mapping (consumer CI
  without a Host, not Host-less delivery).

## 4. Options for Q1 (first draft; `proposal.md` section 7 holds the reviewed table with O3a and O3b)

| Option | Scope | Benefit | Cost | Risk |
| --- | --- | --- | --- | --- |
| O1 No-go | Reject; keep the status quo | None; no churn | None, but the false `ARCH-04-1` claims stay unless fixed separately | Dead render dimension keeps doubling guidance tests |
| O2 Correctness only | Fix the false autohub claims and stale ecosystem rows in `ARCH-04-1-ecosystem-boundaries`; no mode or code change | Living Spec stops asserting false behavior | About 1-2 documents; no ADR | None material |
| O3 Partial-go (Phases 1 and 1b) | O2 plus retire `cloud-pr`, Cloud Agent and runner text from architecture, capabilities, guidance, workflows and catalog; remove the render switch with a compatibility path (Q3) | About 100-300 tokens per task; one render dimension and about 62 tests (about 1,054 lines) fewer or halved; clearer actor model | About 60-90 files: about 25 docs (one new ADR, wording repairs), about 25 bundle and catalog files, about 15 devkit-dist and devkit-spec code files, about 24 test files; one receipt diff per consumer at its next pin bump | Removing the only owner statement of retry caps and the docs write lock (keep one Host sentence); overlap with concurrent proposals (section 6) |
| O4 Full as drafted (1, 1b, 2) | O3 plus one Planning acceptance route | One acceptance command fewer | O3 plus about 30 files and a superseding ADR | Changes a working, tested acceptance path for little gain |

Phase 3 is independent of every option (section 5); Phase 4 and the optional shared-adapter trim are excluded from
all of them (Phase 4 is a rewrite of locally used logic; the 1,074-line shared adapter layer is unrelated to Host
topology).

## 5. Phase 3 independence

Each Phase 3 item stands without the removal: (a) direct-mode Host envelopes (`worker-records.md` section 1-2);
(b) `by: host` answers are already allowed (`worker-records.md:58`); (c) guidance contradicts itself on inline
Planning in orchestrated mode (`spec-orchestrate/SKILL.md.jinja:15` versus `planning.md:3`); (d) the
accept/land/handoff sequence is restated in seven passages, about 828 words; (e) question `context` targets "a reader
who has not seen the work"; (f) `CAP-DLV-human-interaction:27,55`. It changes Host behavior, so it deserves its own
evaluation.

## 6. Overlap with concurrent proposals

- `PROP-challenger-and-planning-direction-balance` (branch `plan-challenger-and-planning-direction-balance`) edits
  none of the 9 Jinja files, the workflows, `spec-orchestrate`, `spec-review-proposal` or `spec-next`. Shared targets:
  `skills/spec/references/planning.md` (only if Phase 3c runs), `CAP-DLV-proposal-planning`,
  `CAP-DLV-delivery-workflows` and `packages/devkit-spec/tests/integration/bundles/spec/`. A Phase 3 follow-up should
  sequence after it.
- Main moved to `0ddb5044c` during this turn and split `PROP-area-status-and-volatile-remarks` into an area-status
  rollup draft and a volatile-remarks store draft; both own all of `packages/devkit-spec/src/devkit_spec/`
  (path-level overlap only, unverified at file level).
- The `local-orchestrated` rename (Q4) touches about 18 docs and 16 bundle and test files, several shared with the
  proposals above; it is mechanical but widens the conflict surface.

## 7. Baseline for a before/after outcome

Word counts of the managed local render at `bd4aac626`: `sdd-spec-feature.md` 1,405 words (Host-less-only 133:
"Optional review feedback breakpoint" 86, "Runner notes" 47); `sdd-session-feature.md` 1,156 (cloud-only fragments
about 40-60); `sdd-spec-bugfix.md` 1,039; `sdd-session-bugfix.md` 626; `sdd-proposal.md` 1,288; `devkit get-context
spec` output 949 words with no cloud text. A development worker reproduces the after side with `wc -w` on the same
managed files in its worktree.

## Unverified

- How often an agent reads each workflow file per task (inferred from `skills/spec/SKILL.md:59`; no session logs).
- Token figures are word counts times an assumed ratio.
- The receipt churn and `RECEIPT_STALE` effect are inferred from code and `CAP-DIST-sync-and-transactions`, not run.
- Whether removing the unconditional cloud sentences changes autohub agents' behavior (no autohub test covers it).
- The draft's section 3.5 history counts (79 commits, 40 of 312 specs, 2 of 358 feedback envelopes).
