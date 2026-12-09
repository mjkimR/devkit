---
id: PROP-host-only-delivery-model
title: Retire the Host-less pipeline topology
summary: Retire the Host-less pipeline (cloud-pr) topology from devkit guidance, architecture and code so every delivery assumes a Host, keeping the invariants that let a Host-in-the-cloud setup resume a run from committed records.
status: reviewing                     # draft | reviewing | accepted
created_at: 2026-12-08
target_area: delivery/
priority: low                         # critical | high | medium | low
size: L                               # advisory estimate, gates nothing: S | M | L | XL (bundles and dependent waves)
planning_effort: high                 # low | medium | high (hint for Planning)
dev_effort: medium                    # low | medium | high (hint for Development)
boundaries:
  owns:
    - delivery/
    - distribution/
    - architecture/
    - packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/
    - packages/devkit-spec/src/devkit_spec/features/
    - packages/devkit-dist/src/devkit_dist/features/
    - packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/
    - packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/
    - development/
    - guides/
    - docs/decisions/2026-11/20261102-orchestration-workers.md
    - docs/decisions/2026-10/20261022-proposal-acceptance.md
    - docs/decisions/2026-10/20261022-configuration-language-and-rendering.md
    - docs/decisions/2026-11/20261102-delivery-classification.md
    - docs/decisions/2026-11/20261110-verification-execution-ownership.md
    - docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
  excludes:
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-host-only-delivery-model] Retire the Host-less pipeline topology

This proposal parks a design discussion (2026-12-08) so the owner can decide whether to do it. Planning turn 1
rechecked every count and citation at HEAD `bd4aac626`; corrected facts are marked "(turn 1)" and the evidence is in
`materials/20261209-host-only-delivery-model-evidence.md` with `envelopes/scout-01.yaml` to `scout-04.yaml`. Section 7
holds the Planning assessment and recommendation.

## 1. Background & Hypothesis

devkit was partly shaped for a cloud pipeline: autohub dispatching Codex cloud agents on draft PRs, headless. Today
the owner works locally, through remote access to their own PC, or in provider-hosted cloud sessions that behave like
local ones (Claude Code web, Codex cloud, a headless SDK session). Pipeline-style use is rare.

The real axis is not cloud versus local but **Host present versus Host absent**:

- Host present (every current use): human, main agent acting as Host, and planning or development worker subagents.
- Host absent (pipeline): no Host, so guidance relies on deterministic procedure, recorded envelopes, policy-only
  approvals and explicit user requests.

Hypothesis: devkit can assume a Host in every delivery. Removing the Host-less topology makes the delivery model
clearer, saves about 45 to 60 words per spec workflow read and 40 to 60 per session workflow read net of the text
kept (about 50 to 90 tokens per task, estimated; the discussion estimated 400 to 800 by counting exception, merge and
lint text local work needs), and removes one render dimension that no consumer uses. The intent is that a future pipeline stays possible by starting a Host inside the cloud task
(section 3.6); the invariants listed there are a stated intent, not a property any check guarantees (Q7).

Overall assessment: the status quo causes no runtime defects, but `ARCH-04-1-ecosystem-boundaries` asserts autohub
behavior that is false. Removal is about clarity, a small per-task token saving and one unused render dimension fewer.
Turn 1 recommendation (section 7): a minimal partial go (O2, the correctness repair only); Phase 1 (O3a) only if the
owner values a single actor model in the documents enough to fund a medium Development; Phase 2 dropped; Phase 3
moved to `PROP-host-proactive-guidance`; Phase 1b, Phase 4 and the optional trim excluded unless the owner chooses
them.

## 2. Technical Spike Questions

- **Q1 (proceed at all)**: is the clarity and token gain worth the change, given the status quo causes no defects
  (section 3.5)?
- **Q2 (autohub)**: does autohub's Codex dispatch continue? Turn 1: it continues; it renders `local`, its prompt says
  "Follow the repository instructions" and its `AGENTS.md` devkit block says start with `/spec`. Still open: whether
  devkit keeps supporting those headless runs, which decides plain `accept`'s purpose (section 7). The
  topology-neutral boundary already exists: `consumption.md:89-90` says "unavailable approval UI is not approval".
- **Q3 (compatibility, full Phase 1b only)**: for `config.local.toml` `[execution]` keys and the `--cloud/--local`
  flags: deprecated no-op with a notice, rejection with an advisory code, or plain removal? The receipt path is settled
  in turn 1 (section 4): the reader tolerates and ignores `execution_environment`; rejecting it is infeasible.
- **Q4 (mode name)**: keep `local-orchestrated`, or rename it to `orchestrated` or `delegated`? Asked in turn 1.
- **Q5, Q6 (Phase 3a, 3c)**: moved with Phase 3 to `PROP-host-proactive-guidance` in turn 1.
- **Q7 (reversibility)**: is one fixture test of a scripted Host pausing and resuming through a fake user channel
  worth adding to guard the invariants in section 3.6? Asked in turn 1 (section 7).

## 3. Findings

### 3.1 autohub does not run devkit

- autohub (`/Users/mj/workspace/workbench/repos/autohub`, a sibling repository) never calls devkit at runtime, never
  parses envelopes, never runs `devkit workflow` and never reads sentinels. It pins devkit wheels, runs
  `devkit sync --locked`, `devkit run` and `devkit rules check` in CI, reads scaffolded `status:` frontmatter and
  `plan-`/`dev-` branch names, and imports `devkit.advisory`.
- Its `.devkit/config.toml` sets `dev-integration = "auto"` and `proposal-handoff = "auto"`. The Codex cloud agents
  it dispatches follow the repository's devkit guidance headless; operator questions go through Hub's MCP `ask`
  tool. autohub's `docs/runbooks/sdd-runtime.md` states that Hub does not install or run devkit.
- `ARCH-04-1-ecosystem-boundaries` claims autohub parses PR head envelopes and blocks merges on problem envelopes
  (lines 77 and 80). This claim is stale and false.
- (turn 1) autohub still dispatches Codex cloud agents on draft PRs (dispatch code changed 2026-11-05 and
  2026-11-17). It renders devkit `local` (its receipt records `execution_environment: local`), so the cloud render
  is unused; its agents read the unconditional cloud sentences in the managed workflows and references.
- Other sibling repositories (rside, app-common, resource-indexer, setup-scripts) use devkit only as a toolchain and
  library. They depend on `devkit sync --locked`, `devkit run`, `devkit rules check`, `devkit docs list --strict` and
  the `devkit.advisory` API, all of which stay.

### 3.2 Code footprint is small

- There is no CI detection, no `--yes` or headless flag and no runner environment variable.
- The only pipeline-specific code is the `execution.environment = local|cloud` switch, about 93 lines in 15 files
  (turn 1), mostly in devkit-dist:
  - `packages/devkit-dist/src/devkit_dist/features/distribution/cli/selection.py` (`--cloud/--local`);
  - `features/distribution/services/bundles/templates.py`, `services/installation/inventory.py`, `local_render.py`,
    `usecases/sync.py`, `status.py`, `models/results.py`;
  - `features/project/repositories/receipt.py` and `local_config.py`;
  - the `config show` field;
  - (turn 1) also `usecases/commands.py`, `services/installation/receipt.py`, `services/installation/config.py`
    (`FIELDS`), `features/project/models/receipt.py` and `features/project/usecases/configuration.py`;
  - one call in devkit-spec:
    `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_plan_accept.py`.
- Contract surface around it: the receipt field `execution_environment`, the byte-identical local-cloud-local round
  trip rule, `RECEIPT_STALE` mismatch handling and `--no-save --cloud` in `CAP-DIST-sync-and-transactions` (about
  lines 575 to 600).
- Its original reason, hiding MCP guidance from cloud agents (`SPEC-cloud-agent-rendering`), ended with
  `ADR-remove-mcp-surface`.
- (turn 1) The receipt and config readers are strict: an unknown receipt key is `RECEIPT_INVALID`, an unknown
  `[execution]` table is `CONFIG_LOCAL_KEY_FORBIDDEN` or `CONFIG_INVALID`, and the local-render digest includes the
  field. Every sibling receipt carries `"execution_environment": "local"`; no sibling passes `--cloud/--local` or sets
  `[execution]`.

### 3.3 Guidance footprint

Spec bundle root: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

- 15 `{% if execution.environment == "local" %}` branches in 9 `.jinja` files, none with another Jinja variable
  (turn 1: `backlog.md.jinja` has no branch; its "Cloud Agent" sentence at line 64 is plain text):
  - `skills/spec/references/completion.md.jinja`, `git-policy.md.jinja`;
  - `skills/spec-integrate/SKILL.md.jinja` and `references/recovery.md.jinja`;
  - `skills/spec-review-proposal/SKILL.md.jinja`;
  - `skills/spec-orchestrate/SKILL.md.jinja`;
  - `skills/spec-next/references/workflow-signals.md.jinja`;
  - `subagents/planning-worker.md.jinja`, `subagents/development-worker.md.jinja`.
- Cloud text examples: "no interactive approval; mutate only through a separately authorized CLI/PR route; otherwise
  return results to the Host"; "same rules in local and cloud; no Hub invocation is promised" (also in
  `skills/spec-delegate/references/worker.md` and `skills/spec-review/references/scope-extension.md`).
- Cloud Agent or cloud run wording in `skills/spec/references/depth-and-close.md`, `classification.md` and
  `branches.md`.
- Workflows:
  - `sdd-spec-feature.md` and the bugfix variant: "Runner notes" and "Optional review feedback breakpoint" (an
    external runner dispatches stages, binds a gate to PR state, owns the docs write lock and retry caps, declares
    `lint-ci-clean`/`merged`, and owns wait and resume);
  - `sdd-session-feature`/`-bugfix` and `sdd-proposal.md`: Cloud Agent, Work Plan Item and autohub wording.
- devkit-dist `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md`: "Cloud
  execution means interactive approval is unavailable".
- Catalog maintenance playbooks under
  `packages/devkit-catalog/src/devkit_catalog/maintenance/bundle/playbooks/` (`review-refactor`, `performance-pass`,
  `test-management` `SKILL.md`): "unattended run stops at the decision round".
  `test-management/references/execution.md` §3 "Cloud PR example without an active Host" is about consumer CI; it
  stays unchanged (turn 1, section 4). Also `packages/devkit-catalog/README.md:144`.

### 3.4 Normative sources

- `ARCH-04-delivery-strategy`: modes `direct`, `local-orchestrated` and `cloud-pr` (about lines 54-55 and 75).
- `ARCH-04-1-ecosystem-boundaries`: Cloud Agent "mirrors worker execution", `cloud-pr` columns, autohub web UI cards
  and approval webhooks (about lines 69, 96 and 116-131).
- `ARCH-04-2-delivery-policy`: §1 principle 2 (line 22, turn 1) modes are transient and MUST NOT be stored in config; the worktree flowchart's
  `cloud-pr` branch (about line 60); §4 PR integration "Mode is cloud-pr?" (about lines 85-87). The PR choice is
  otherwise an independent axis governed by the `pull_request` policy.
- `ADR-orchestration-workers`: one contract for local and PR/cloud workers (about lines 100-147).
- `CAP-DLV-proposal-acceptance` (about lines 53, 56-70 and 155-157): plain `accept` is the `cloud-pr` route for
  autohub; `accept-plan` is the local Host route.
- `ADR-proposal-acceptance` (about lines 34-35, 163 and 200-206): the three-way repair matrix for
  `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`.
- `CAP-DLV-proposal-planning` lines 68-76.
- `CAP-DLV-human-interaction`: one renderer for a terminal or a web page (about line 27); title of at most 40
  characters for a chip or button (about line 55).
- `CAP-DLV-delivery-workflows`: the Host in direct mode writes its own records (turn 1: line 483 and
  `worker-records.md` §1-§2; lines 463-464 are runner-check rows); recovery (lines 96-106, not direct-mode specific).
- (turn 1) Also: `CAP-DLV-project-policy` (79, 262), `CAP-HARN-agent-guidance:79`, `CAP-DLV-delivery-workflows:510`,
  `CAP-DLV-delivery-roles:239`, `CAP-DIST-agent-projections:51`, `CAP-DIST-sync-and-transactions` (97, 574-608),
  `ADR-configuration-language-and-rendering` (decision clauses 104-105, 112, 146-172; turn 1 round 1),
  `ADR-delivery-classification:186`.
- `CAP-DLV-test-management` rule 14 "Cloud example" (line 75), a MUST through
  `ADR-verification-execution-ownership`.
- Code: non-direct `devkit spec proposal accept` in
  `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py` (about lines 315-383) and
  `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py` (349 lines, shared with `--direct`).

### 3.5 Cost of keeping it

- Since 2026-09-08, 79 commits touched pipeline terms in packages, architecture and capabilities (October 56,
  November 16, December 7): built in October, incidental since.
- 40 of 312 specs mention it; 2 are about it. 2 of 358 feedback envelopes concern it. No defect was caused by the
  two-mode split.
- `devkit get-context` output carries no cloud text; rendered skills carry about 200 words. Workflow files are the
  main load: 10 to 35 percent of their text is runner, exception, merge or cloud text. Turn 1: only part of it is
  Host-less-only (`sdd-spec-feature.md` 133 of 1405 words in "Optional review feedback breakpoint" and "Runner
  notes", about 45 to 60 net of the sentences section 4 keeps; `sdd-session-feature.md` about 40 to 60 of 1156),
  about 50 to 90 tokens per task (estimated). The local render
  already omits every Jinja cloud branch, so collapsing them saves no local tokens.
- Turn 1: 62 test functions (about 1,054 body lines in 24 files; 39 spec guidance tests parametrized over `local`
  and `cloud`) cover the two-mode split, for example
  `packages/devkit-dist/tests/integration/features/distribution/test_execution_rendering.py`,
  `test_local_config.py` and
  `packages/devkit-spec/tests/integration/bundles/spec/test_cloud_guidance.py`. Runner-class lines appear in 18 test
  files under `packages/devkit/tests/integration/features/workflow/`.
- Conclusion: keeping it is cheap; removal is mainly clarity and per-task token savings.

### 3.6 Reversibility: a Host in the cloud

If a pipeline is needed again, the cloud task starts a main agent that acts as Host and runs `/spec` Planning and
Development. The Host model already covers what the cloud branches encoded:

- "no interactive approval" is the `auto` policy;
- "return results" is the envelopes;
- runner state is the run files;
- asynchronous questions: the Host asks through a remote user channel (PR comment, MCP `ask`), commits the questions
  and run state, and exits; the next session resumes from Git, the same path as context-loss recovery.

Genuine degradations, all of them the orchestrator's job and none needing cloud guidance:

- a session restart per question (mitigated by front-loading questions into one round);
- a concurrency lease so two triggers do not resume one run;
- authenticating the remote "user".

Invariants to preserve so the removal stays cheaply reversible:

1. Every run is resumable from committed records alone.
2. Questions go through one named user channel; guidance never assumes the asker waits synchronously.
3. Gates are decided by policy; `auto` needs no human.
4. Workers are topology-agnostic (one-shot, committed envelopes).
5. Envelope and run-file status stays machine-readable.

Optional: one fixture test of a scripted Host pausing and resuming through a fake channel (Q7). autohub would change
its dispatch prompt to "act as Host, start with /spec" (autohub-side follow-up, out of devkit scope).

## 4. Proposed Design & Impact

All phases are options for Planning; none is settled. Section 7 holds the turn 1 recommendation, the options and the
corrections below.

### Phase 1: documents and guidance (low risk, the main token win)

- Remove the `cloud-pr` mode, the Cloud Agent role and the autohub columns and claims from
  `ARCH-04-delivery-strategy`, `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-2-delivery-policy` (drop the "Mode is
  cloud-pr?" branch and the worktree flowchart branch). Fix the stale autohub claims.
- A new ADR retires `cloud-pr` and the Cloud Agent role and supersedes in part (turn 1 corrected routing):
  `ADR-orchestration-workers` decision drivers at lines 100 and 105; `ADR-proposal-acceptance` lines 35, 163 and 206
  where autohub or the Cloud Agent is an actor in the decision, unless a neutral actor name keeps their meaning;
  with Phase 1b, `ADR-configuration-language-and-rendering` lines 104-105, 112 and 146-172 (and 154-158 "no legacy
  reader" if the receipt reader tolerates the field). In-place repair only for names and references:
  `ADR-orchestration-workers:247`, `ADR-delivery-classification:186`, `ADR-verification-execution-ownership:40`,
  `ADR-mcp-runtime-and-shared-artifacts:147`. Its Host statement is scoped to devkit SDD delivery.
- Workflows: remove "Runner notes" and the feedback breakpoint's runner text, keeping one Host sentence that mirrors
  `CAP-DLV-delivery-workflows:55-57`: the Host (executor) serializes the docs-reflection-to-merge window across
  parallel workers, enforces retry caps, executes the merge and declares `lint-ci-clean` and `merged` with `--given`;
  `class: runner` means declared, never evaluated. Keep the breakpoint's Living Spec ordering sentence. Remove Cloud
  Agent, autohub and Work Plan Item wording and the "no Hub invocation" disclaimers.
- `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md:42` ("Cloud execution
  means interactive approval is unavailable") describes the `execution` table that still ships; it stays under O3a and
  O3b and goes only with full Phase 1b.
- Catalog playbooks: keep the "an unattended run stops at the decision round with nothing applied" boundary, which
  also protects scheduled local runs; drop only external-runner wording.
- Out of scope and unchanged: `CAP-DLV-test-management` rule 14 ("Cloud example", consumer CI without a Host, a MUST
  through `ADR-verification-execution-ownership`) and `test-management/references/execution.md` §3; there is no
  `#cloud-example` retarget.
- Plain `accept`: relabel its "`cloud-pr` route (autohub)" wording in `sdd-proposal.md`,
  `CAP-DLV-proposal-acceptance:53,155-157` and the `ADR-proposal-acceptance` repair to the purpose chosen in the
  question round (section 7).
- Mode name (Q4): keep `local-orchestrated`, or rename it. Modes are transient and not stored in config
  (`ARCH-04-2-delivery-policy` §1 principle 2) and have no code enum; a rename touches about 18 docs files and about
  16 bundle guidance and test files. Historical `specs/` stay untouched; `accept-plan --mode` values are unrelated.

### Phase 1b: code (low to medium risk)

- Full 1b: remove `execution.environment`, `--cloud/--local`, the receipt field, the `[execution]` local config keys
  and the `config show` field.
  - Receipt (turn 1, the only feasible path): the reader accepts and ignores `execution_environment`, the writer stops
    emitting it, and the field leaves the local-render `variables_digest` and the runtime-receipt guard in the same
    change. Rejecting it would make the repairing `devkit sync` itself fail with `RECEIPT_INVALID`. Each consumer's
    receipt changes once at its next pin bump, absorbed by the plain sync a bump already needs.
  - Open (Q3): `[execution]` keys and `--cloud/--local`: deprecated no-op with a notice, rejection with an advisory
    code, or plain removal.
- 1b-lite (turn 1 option): the spec bundle stops branching on `execution.environment`; the devkit-dist selector, the
  flags, the `[execution]` keys and the receipt field stay as a generic template input. No consumer compatibility
  change and no Q3, but not contract-neutral (round 2): a `--cloud` render then emits the local text, so the
  cloud-render MUST of `CAP-DIST-content-packages` §1 and its test `test_cloud_guidance.py` must be amended, and the
  new ADR supersedes `ADR-configuration-language-and-rendering` 166-172 in part.
- Both: collapse the 15 Jinja branches to the local text and turn the 9 files back into plain Markdown; remove or
  de-parametrize the cloud guidance tests.
- Targets beyond the draft (turn 1): `CAP-DIST-content-packages` §1 (a MUST naming `test_cloud_guidance.py`),
  `CAP-DLV-delivery-workflows:554-555` and `ADR-verification-execution-ownership:58` test pointers; with full 1b also
  `CAP-DIST-manifest-spec:265` (the reserved `execution.environment` template input),
  `docs/development/reference/distribution.md` (61, 87, 108, 344) and `guides/INSTALL_GUIDE.md:244-246`.

### Phase 2: fold non-direct `proposal accept`

- One acceptance route for Planning (`accept-plan`); keep `--direct` for Backlog.
- Collapse the three-way `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED` repair to "the Host asks the user and reruns".
- Turn 1: about 30 files (two raise sites with different fix texts, about 9 guidance, 6 test and 8 docs files) and a
  superseding ADR for `ADR-proposal-acceptance`, not 8 to 10.

### Phase 3: Host-proactive guidance (moved out in turn 1)

Moved to the follow-up draft `PROP-host-proactive-guidance` (items a to f, former Q5 and Q6): it stands without the
removal, changes Host behavior and edits passages this proposal's Jinja collapse also edits, so it sequences after
this proposal's chosen scope and after `PROP-challenger-and-planning-direction-balance`.

### Phase 4: workflow engine (deferred; likely not worth it)

- Fold the `exception` and `merge` stages and the runner-class checks in the workflow engine
  (`packages/devkit/src/devkit_agt/features/workflow/` `usecases/evaluate.py`, `models/checks.py`,
  `models/definition.py`, `services/definition/validation.py`, 1,382 lines;
  5 workflows; 18 test files), and turn the session workflows into a skill checklist.
- `exception` also handles local retry caps, and `merged`/`lint-ci-clean` gate local integration, so this is a
  rewrite, not a deletion. Recommendation: defer.

### Optional

- Trim the speculative remote shared-artifact adapter plugin layer
  (`packages/devkit-dist/src/devkit_dist/features/shared`, `DEVKIT_SHARED_ADAPTER`; no remote backend ships). Small
  benefit.

### Keep (looks Host-less but stays)

- Worker one-shot envelopes, problem and emergency commits, the single question round for workers, `needs_input`.
- The payload table, write tiers, `devkit spec worker inspect`, the delegate snapshot.
- Blocked and held units gate integration; humans handle `exception`; acceptance is never recorded unasked.
- `--expected-digest`, `needs_recovery`, the git-operator contract.
- The `auto` approval policy (the owner's local standing delegation).
- The GitHub PR integration route (`devkit integration prepare --route pr`) and the `pull_request` policy.
- Remote-aware Git (`--existing-branch remote/branch`, `scope collect --fetch`).
- Pinned wheels and contract receipts; `devkit sync --locked`, `devkit run`, `devkit rules check`,
  `devkit docs list --strict` and `devkit.advisory`, which sibling repositories' CI consumes.
- deep-research cloud handoff (user-mediated research, unrelated to this topology).

### Risks

- Under full Phase 1b, scripts or personal configs passing a removed flag or `[execution]` key break unless Q3 keeps a
  compatible path; receipts carrying the field stay readable by the settled tolerant reader.
- autohub's Codex dispatch, if it continues, loses its cloud-specific guidance until its prompt changes (Q2).
- Dropping invariants in section 3.6 would make a later pipeline costly to restore.
- Phase 3 changes Host behavior, not only text; it needs its own evaluation.
- Phase 4 is a rewrite with broad test impact.

## 5. Open Decisions

Asked in the turn 1 question round (`envelopes/worker-01.yaml`), options and recommendations in section 7:

- Scope: whether to proceed and with which phases (Q1).
- autohub's headless runs and the purpose of plain `accept` (Q2).
- Compatibility for `[execution]` and `--cloud/--local`, only under full Phase 1b (Q3).
- Whether to rename `local-orchestrated` (Q4).
- Whether to add a reversibility fixture test (Q7).

## 6. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept` after Planning, or `--direct` for an eligible draft in
  Backlog; handed off to a spec bundle on `dev-host-only-delivery-model`; the proposal is deleted there and its
  decisions become ADRs.
- On Rejection: one base commit deletes the proposal and keeps what is still useful, with the user's decision and
  reason in its message; `plan-host-only-delivery-model`, if created, is discarded unmerged.

## 7. Planning assessment (turn 1)

Reviewed by `envelopes/challenger-01.yaml` (round 1, two lenses) through `challenger-04.yaml` (round 4, no findings); their folded
findings are reflected here and in section 4.

### Recommendation on Q1: minimal partial go (O2)

The measured gain is small: about 45 to 60 words per spec workflow read and 40 to 60 per session workflow read net
of the text kept (about 50 to 90 tokens per task, estimated), and the status quo has no runtime defect. The one
defect is the false autohub rows in `ARCH-04-1-ecosystem-boundaries`, drafted in `target-docs.md`; O2 fixes it in one
document without an ADR. Choose O3a instead if a single actor model in the architecture, capabilities and guidance is
worth a medium Development of about 45 to 60 files and one new ADR to you; it leaves the `CAP-DIST-content-packages`
§1 cloud-render MUST intact but still supersedes parts of two ADRs and edits the `ARCH-04-2-delivery-policy` mode MUST.
O3b adds a spec bundle without Jinja branches and about 39 de-parametrized tests, at the price of amending a
capability MUST. O1 leaves the false rows in place.

| Option | Scope | Benefit (net of text kept) | Cost | Risk |
| --- | --- | --- | --- | --- |
| O1 no-go | Reject | No churn | None | The false `ARCH-04-1-ecosystem-boundaries` rows stay unless fixed separately |
| O2 correctness only (recommended) | The `ARCH-04-1-ecosystem-boundaries` rows in `target-docs.md` | The Living Spec stops asserting false autohub behavior | 1 document, no ADR; dev effort low | None material |
| O3a Phase 1 | O2 plus retiring `cloud-pr`, the Cloud Agent and runner text in docs, guidance, workflows and catalog; the 15 Jinja cloud branches stay, so the cloud render still meets `CAP-DIST-content-packages` §1 | About 45-60 words fewer per `sdd-spec-feature.md` read and 40-60 per `sdd-session-feature.md` read (about 50-90 tokens per task, estimated); one actor model | About 45-60 files; one new ADR superseding `ADR-orchestration-workers` (100, 105) and `ADR-proposal-acceptance` (35, 163, 206) in part; the `ARCH-04-2-delivery-policy:22` mode MUST edited; plain `accept` relabelled in `CAP-DLV-proposal-acceptance`; in-place repairs to four ADRs; dev effort medium | Live autohub runs read the changed text (Q2); concurrent-proposal overlap |
| O3b Phase 1 with 1b-lite | O3a plus collapsing the 15 Jinja branches and de-parametrizing the cloud guidance tests | O3a plus 9 plain Markdown files and about 39 tests de-parametrized; no consumer compatibility change | O3a plus about 30 bundle and test files, an amendment of the `CAP-DIST-content-packages` §1 cloud-render MUST and `test_cloud_guidance.py`, partial supersession of `ADR-configuration-language-and-rendering` 166-172 | A `--cloud` render loses its Host boundary |
| O3 Phase 1 with full 1b | O3a plus removing the selector, flags, keys and receipt field | O3b plus about 93 code lines and about 23 dist tests removed | O3b plus about 15 code files, broader supersession of `ADR-configuration-language-and-rendering`, one receipt change per consumer at its next pin bump, Q3 | Strict readers; consumer CI `sync --locked` until the pin-bump sync is committed |
| O4 as drafted | O3 plus Phase 2 | One Planning acceptance command fewer | O3 plus about 30 files and a superseding ADR | Rewrites a working, tested acceptance path that autohub runs may use (Q2) |

Word ranges are `wc -w` measurements on the managed files (evidence material, section 7) minus the sentences section
4 keeps; tokens per task are an estimate (read frequency and ratio unverified).

### Per phase

| Phase | Verdict | Reason |
| --- | --- | --- |
| `ARCH-04-1-ecosystem-boundaries` correction | Go | The only defect; one document |
| 1 documents and guidance | Owner's value choice (O3a) | Clarity of the actor model for a small token gain; corrections from round 1 are in section 4 |
| 1b code | Exclude unless chosen | Saves no local tokens; 1b-lite amends a capability MUST, full 1b changes strict published readers; the selector is also a generic template input (`CAP-DIST-manifest-spec:265`) |
| 2 fold plain `accept` | Drop | About 30 files and an ADR supersession; plain `accept` may still be autohub's route (Q2) |
| 3 Host-proactive guidance | Moved | `PROP-host-proactive-guidance` |
| 4 workflow engine | Exclude | A rewrite of logic local work uses (retry caps, `merged`, `lint-ci-clean`) |
| Optional shared adapter | Exclude | 1,074 lines unrelated to Host topology |

### Planning decisions

- Development acceptance item (any go option beyond O2): audit the reworded guidance once against section 3.6
  invariants 1 and 2 and record the result in the final change report; no new test unless Q7 says so.
- Before/after outcome: the baseline is the word counts in the evidence material, section 7; a development worker
  reproduces the after side with `wc -w` on the same managed files.
- Remaining targets and rule drafts are written when the scope answer folds; `target-docs.md` holds the shared
  `ARCH-04-1-ecosystem-boundaries` correction now.

### Overlap with concurrent proposals

- `PROP-challenger-and-planning-direction-balance` edits none of the 9 Jinja files, workflows, `spec-orchestrate`,
  `spec-review-proposal` or `spec-next`; this proposal shares `CAP-DLV-delivery-workflows`, `CAP-DLV-proposal-planning`
  (the cloud-pr acceptance wording) and the spec guidance test directory with it. `PROP-host-proactive-guidance`
  would also share `planning.md`.
- On main, commit `0ddb5044c` (after this branch's base) split `PROP-area-status-and-volatile-remarks` into an
  area-status rollup draft and a volatile-remarks store draft; both own all of `packages/devkit-spec/src/devkit_spec/`.
  The overlap is path-level and unverified at file level.
- Renaming `local-orchestrated` (Q4) touches about 18 docs and 16 bundle and test files, widening the conflict surface.
