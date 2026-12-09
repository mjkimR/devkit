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
dev_effort: high                      # low | medium | high (hint for Development)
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
    - docs/capabilities/harness/CAP-HARN-agent-guidance.md
    - docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md
    - docs/usecases/governance/UC-speed-up-selected-slow-operations.md
    - docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
    - docs/steering/glossary.md
    - packages/devkit-catalog/README.md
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

This proposal parks a design discussion (2026-12-08). Planning turn 1 rechecked every count and citation at HEAD
`bd4aac626`. Planning turn 2 re-plans the whole proposal under the bidirectional direction axes, with the user's
settled decision that devkit no longer supports autohub's headless runs (`envelopes/answer-01.yaml`); it rechecked the
evidence at HEAD `ec554604f` after main was merged (`envelopes/scout-05.yaml` to `scout-07.yaml`, marked "(turn 2)").
Section 7 holds the turn 2 assessment and recommendation; turn 1's recommendation (correctness repair only) is
superseded.

## 1. Background & Hypothesis

devkit was partly shaped for a cloud pipeline: autohub dispatching Codex cloud agents on draft PRs, headless. Today
the owner works locally, through remote access to their own PC, or in provider-hosted cloud sessions that behave like
local ones (Claude Code web, Codex cloud, a headless SDK session). devkit no longer supports the headless pipeline
(answer q2).

The real axis is not cloud versus local but **Host present versus Host absent**:

- Host present (every current use): human, main agent acting as Host, and planning or development worker subagents.
- Host absent (pipeline): no Host, so guidance relies on deterministic procedure, recorded envelopes, policy-only
  approvals and explicit user requests.

Hypothesis: devkit can assume a Host in every delivery. Retiring the Host-less topology gives one actor model, removes
one render dimension no consumer uses and the restated topology text that unrelated changes keep rewriting
(section 3.5), and saves about 45 to 60 words per spec workflow read as a side effect. A future pipeline stays
possible by starting a Host inside the cloud task (section 3.6); the invariants listed there are a stated intent, not
a property any check guarantees.

Overall assessment (turn 2): the status quo causes no runtime defect, but it carries a documented recurring cost and
`ARCH-04-1-ecosystem-boundaries` asserts autohub behavior that is false. Scope (section 7, Planning decisions): Phase 1
with the full render removal (Phase 1b), ranked by the hypothesis's own driver; the plain `accept` fold is a Direction
tradeoff the user decides; Phase 4 and the shared-adapter trim are excluded.

## 2. Technical Spike Questions

Turn 1 asked Q1 to Q5 in `envelopes/worker-01.yaml`. q2 is answered (b); q1, q3, q4 and q5 were closed unanswered as
superseded by this re-plan. Turn 2 settles scope, the flag and key compatibility and the reversibility guard as
Planning decisions with their deciding driver or rule (section 7) and asks the rest in `envelopes/worker-02.yaml`
(section 5).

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
- (turn 1) autohub still dispatches Codex cloud agents on draft PRs. It renders devkit `local`, so the cloud render
  is unused.
- (turn 2, settled by the user in `envelopes/answer-01.yaml` q2) devkit no longer supports autohub's headless runs;
  autohub adapts on its own side, outside devkit scope. No option below preserves anything for autohub. autohub
  stays a toolchain consumer like the other siblings (wheel pins, `devkit sync --locked`, `devkit.advisory`).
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
  and approval webhooks (about lines 69, 96 and 116-134, turn 2).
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
  characters for a chip or button (about line 55); these move with `PROP-host-proactive-guidance`.
- `CAP-DLV-delivery-workflows`: the Host in direct mode writes its own records (turn 2: line 492 and
  `worker-records.md` §1-§2; lines 469-470 are runner-check rows); recovery (lines 96-106, not direct-mode specific).
- (turn 1) Also: `CAP-DLV-project-policy` (79, 262), `CAP-HARN-agent-guidance:79`, `CAP-DLV-delivery-workflows:519` (turn 2),
  `CAP-DLV-delivery-roles:246` (turn 2), `CAP-DIST-agent-projections:51`, `CAP-DIST-sync-and-transactions` (97, 574-608),
  `ADR-configuration-language-and-rendering` (decision clauses 104-105, 112, 146-172; turn 1 round 1),
  `ADR-delivery-classification:186`.
- `CAP-DLV-test-management` rule 14 "Cloud example" (line 75), a MUST through
  `ADR-verification-execution-ownership`.
- Code: non-direct `devkit spec proposal accept` in
  `packages/devkit-spec/src/devkit_spec/features/delivery/cli/proposals.py` (about lines 315-383) and
  `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py` (350 lines, shared with `--direct`
  and with `accept-plan`, which calls the same use case at `native_plan_accept.py:266`; turn 2).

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
- (turn 2, `envelopes/scout-06.yaml`) Recurring render cost: of 32 commits since 2026-10-21 that touched a branch
  region of the 9 `.jinja` files, 13 edited both the local and the cloud side for changes unrelated to cloud
  (for example `5d2efdefd`, `236eedb6f`, `e9f589c4f`); one cloud-review assertion in `test_cloud_guidance.py:79-80`
  was rewritten in five commits within four days for MCP and template changes.
- (turn 2, `envelopes/scout-07.yaml`) Host-less statements: about 92 lines in about 47 files; the same facts are
  restated three to eight times (cloud approval 5, no Hub invocation 3, worker cannot close 4, Cloud Agent as actor 8
  files, mode names 9 places), and unrelated commits kept rewriting them (`f77f927b2`, `e7f44f063`, `8debf9371`,
  `16c91e7b4`, `3b4a3a986`, `435d36896`, `222284b1f`, `f4d3d6260`). No `[planned]` rule depends on them.
- Conclusion (turn 2): keeping it costs no runtime defect but a documented recurring cost: restated topology text and
  dual-branch guidance and tests that unrelated changes keep editing. Token savings are a minor side effect.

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

Optional: one fixture test of a scripted Host pausing and resuming through a fake channel; turn 2 decided against it (section 7). autohub would change
its dispatch prompt to "act as Host, start with /spec" (autohub-side follow-up, out of devkit scope).

## 4. Proposed Design & Impact

Section 7 holds the turn 2 verdict per phase. The settled scope is Phase 1 and Phase 1b; the
`ARCH-04-1-ecosystem-boundaries` correction is part of Phase 1, not a separate change. `target-docs.md` holds their
targets and rule drafts and lists the targets only the plain `accept` fold adds.

### Phase 1: documents and guidance

- Remove the `cloud-pr` mode, the Cloud Agent role and the autohub delivery columns and claims from
  `ARCH-04-delivery-strategy`, `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-2-delivery-policy`; autohub stays in
  `ARCH-04-1-ecosystem-boundaries` only as a toolchain consumer.
- A new ADR (`PADR-retire-host-less-topology`) retires `cloud-pr` and the Cloud Agent role and supersedes in part
  `ADR-orchestration-workers` (decision drivers at lines 100 and 105) and `ADR-proposal-acceptance` (the autohub and
  Cloud Agent actors at lines 163 and 206). In-place wording repair only: `ADR-proposal-acceptance:35` (context),
  `ADR-delivery-classification:186`, a pointer note in `ADR-mcp-runtime-and-shared-artifacts` (cloud context at
  144-145, 170, 215). Turn 2: `ADR-orchestration-workers:247` and `ADR-verification-execution-ownership:40` carry no
  cloud wording and stay unless q2 renames the mode.
- Workflows: remove "Runner notes" and the feedback breakpoint's runner text, keeping one sentence that mirrors the
  new `CAP-DLV-delivery-workflows` Non-Goal: the executor declares `lint-ci-clean` and `merged` with `--given` and
  integrates each unit through the integration procedure; `class: runner` means declared, never evaluated. No new
  Host obligation is added. In the `dev-integration` gate rule (`sdd-spec-feature.md:159`), drop "or a runner binds
  the gate to the PR ready state" and "runner evidence" becomes "evidence". Keep the breakpoint's Living Spec
  ordering sentence. Remove Cloud Agent, autohub and Work
  Plan Item wording and the "no Hub invocation" disclaimers. Do not remove by the pattern "runner": the "Planning
  runner" of `CAP-DLV-proposal-planning` and `ADR-bidirectional-planning-criticism` means the Planning executor and
  stays (turn 2).
- Plain `accept` labels: the "`cloud-pr` route (autohub)" wording goes in every option. Local guidance that names
  plain `accept` as the Planning gate (`sdd-proposal.md:111`, `proposals-catalog.md:10`, the proposal scaffold at
  `scaffold.py:364` and `templates/proposal.md:46`, `packages/devkit-spec/README.md:69-70`) is restated to name
  `accept-plan` in every option, because the capability already names `accept-plan` the single Planning route
  (`CAP-DLV-proposal-acceptance:156`) and the other text is a second statement (turn 2, `scout-07`).
- Catalog playbooks and `CAP-DLV-performance-pass`, `CAP-DLV-review-refactor`: keep "an unattended run stops at the
  decision round with nothing applied"; drop only external-runner wording. `CAP-DLV-workflow-definitions` names the
  executor, not an external runner, as the declarer of `runner` checks.
- Out of scope and unchanged: `CAP-DLV-test-management` rule 14 and `test-management/references/execution.md` §3
  (consumer CI without a Host).
### Phase 1b: remove the render dimension (`PADR-remove-execution-render-dimension`)

- Remove `execution.environment`, `--cloud/--local`, the `[execution]` local config keys and the `config show`
  field; collapse the 15 Jinja branches to the local text and turn the 9 files back into plain Markdown; delete the
  cloud-parametrized guidance tests and re-fixture the generic template tests that use `{{ execution.environment }}`
  (`test_execution_rendering.py:37-38,131,153,168,191`) with `vars`.
- Local-render evidence and plan acceptance: the local-render digest drops the environment, and `accept-plan` stops
  hashing `resolve_execution_environment` and drops its "execution environment changed" message
  (`native_plan_accept.py:111-115,217`).
- Keep the generic render path: sandboxed Jinja, `StrictUndefined`, declared `vars`, `variables_digest` and the
  runtime-receipt guard serve `vars.language` of the `response-style` bundle (turn 2, `scout-06`).
- Receipt: the reader accepts and ignores `execution_environment`, the writer stops emitting it, and the field
  leaves the local-render digest and the runtime-receipt guard in the same change. Rejecting the field fails: the
  repairing `devkit sync` itself would fail with `RECEIPT_INVALID`. Writing a constant `"local"` would avoid consumer
  receipt churn but keep a dead field in every receipt; the stated driver (removing the dimension) ranks it out. Each
  consumer's receipt changes once at its next pin bump, absorbed by the plain sync a bump already needs.
- Flags and keys: `--cloud/--local` and the `[execution]` keys are removed outright; a stale use gets the existing
  unknown-option or `CONFIG_LOCAL_KEY_FORBIDDEN`/`CONFIG_INVALID` error naming it (section 7).
- Install guides: `guides/INSTALL_GUIDE.md` "Cloud setup" and its two links from `guides/install/` go; a cloud Host
  session follows the ordinary setup.

### Phase 2: fold non-direct `proposal accept` (Direction tradeoff)

- Fold: remove the plain non-direct CLI form; `accept-plan` stays the single Planning route and `--direct` stays for
  Backlog and for the repair of an accepted proposal without a gate record (that repair is local Host recovery,
  `ADR-proposal-acceptance:202-206`, so it is not collapsed). The shared `AcceptProposalUseCase` stays: `accept-plan`
  calls it. About 25 files and a partial supersession of `ADR-proposal-acceptance`.
- Keep: plain `accept` stays as the primitive that records acceptance on the current proposal checkout without
  integration, with neutral wording and no caller in devkit's own flows.

### Phase 3: Host-proactive guidance (moved out in turn 1)

`PROP-host-proactive-guidance` (draft). It sequences after this proposal's chosen scope.

### Phase 4: workflow engine (excluded)

Folding the `exception` and `merge` stages and the runner-class checks would rewrite logic the local Host uses:
`lint-ci-clean` and `merged` are declared with `--given` on the local path, and the `exception` stage and retry caps
are in every workflow (turn 2, `scout-07`). Only the "Runner notes" text is Host-less, and Phase 1 removes it.

### Optional shared-adapter trim (excluded)

The `devkit shared` CLI is used by the local Host; its remote-adapter layer has no consumer and is a deferred
requirement of `ADR-mcp-runtime-and-shared-artifacts` (lines 105-106, 213-214) that restarts in its own proposal. It
is unrelated to the Host topology; the only cross-host sentence is in a cloud branch Phase 1b removes.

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

- Under Phase 1b, a script or personal config passing a removed flag or `[execution]` key fails with an error naming
  it; no sibling uses either (turn 1, `scout-01`).
- autohub's Codex dispatch loses its cloud-specific guidance until autohub changes its prompt (accepted by q2).
- Dropping the section 3.6 invariants would make a later pipeline costly to restore.
- Concurrent proposals edit some of the same files (section 7).

## 5. Open Decisions

Asked in the turn 2 question round (`envelopes/worker-02.yaml`), options and recommendations in section 7:

- q1 `Direction tradeoff: plain proposal accept`: fold it into `accept-plan` or keep it with neutral wording.
- q2 Whether to rename `local-orchestrated`.

Scope, flag and key compatibility and the reversibility guard are Planning decisions (section 7); the user can still
overrule them at `plan-accept`.

## 6. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept` after Planning, or `--direct` for an eligible draft in
  Backlog; handed off to a spec bundle on `dev-host-only-delivery-model`; the proposal is deleted there and its
  decisions become ADRs.
- On Rejection: one base commit deletes the proposal and keeps what is still useful, with the user's decision and
  reason in its message; `plan-host-only-delivery-model`, if created, is discarded unmerged.

## 7. Planning assessment (turn 2)

Turn 1 was reviewed by `envelopes/challenger-01.yaml` to `challenger-04.yaml` under the earlier challenger criteria.
Turn 2 re-judges every phase on the direction axes (structural coherence and retired complexity, reversibility,
recurring against immediate cost) with only evidence observable now, and on the settled q2. No `moonshot` ran in turn
2 (first turn only; turn 1's return is in `materials/20261209-host-only-delivery-model-moonshot.md`); the minimal and
target-structure options below are Planning's own.

### Per phase

| Phase | Verdict | Immediate cost | Later cost if left out | Reversibility | Evidence |
| --- | --- | --- | --- | --- | --- |
| `ARCH-04-1-ecosystem-boundaries` correction | In scope, as part of Phase 1 | 1 document | False rows stay | Local | `scout-04`, `scout-05` |
| 1 documents and guidance | In scope | About 50-65 files, one new ADR; code only in the proposal scaffold text (`scaffold.py:364`) | Restated Host-less facts (3-8 copies each) keep being rewritten by unrelated changes; an actor model with an actor no supported consumer runs | Local: text and an ADR | `scout-07`, `challenger-05` |
| 1b render removal (full) | In scope (Planning decision) | About 15 code files (60-93 switch lines), about 66 test lines re-fixtured or removed, 9 guidance files, about 12 docs and guides, one new ADR | Kept: 13 dual-side commits in about 7 weeks and a five-times-patched cloud test | One tolerated receipt key, permanent until a later cleanup; otherwise local | `scout-06` |
| 1b-lite | Rejected (Planning decision) | 9 guidance files, tests, 4 doc amendments | Leaves a no-op contract: selector, flags, keys, receipt field, `config show` and a status notice describing a dimension nothing renders | Local | `scout-06` finding 5 |
| 2 fold plain `accept` | Direction tradeoff (q1) | About 25 files, partial supersession of `ADR-proposal-acceptance` | Kept: a CLI route with no caller in devkit flows, its 22 tests and the plain-route repair branch | Local: re-adding a CLI form; no sibling calls it | `scout-07`, `scout-01` |
| 3 Host-proactive guidance | Moved | - | - | - | `PROP-host-proactive-guidance` |
| 4 workflow engine | Excluded (Planning decision) | A rewrite of 1,382 lines | None: the logic serves the local Host | - | `scout-07` |
| Optional shared adapter | Excluded (Planning decision) | 1,074 lines | None from topology; a deferred conditional requirement | - | `scout-07` |

### Planning decisions

- Scope is Phase 1 with the full render removal. Deciding driver: the hypothesis (section 1) names removing "one
  render dimension that no consumer uses", and keeping the dimension keeps a measured recurring cost (`scout-06`).
- 1b-lite is dropped: the same driver ranks the full removal, and 1b-lite itself creates a second statement (a
  documented input with no render effect, `scout-06` finding 5).
- Receipt: tolerate and ignore the field. Rejected alternatives: rejecting it (the repairing sync would fail) and a
  constant `"local"` field (no consumer churn, but a dead field the driver ranks out). Dropping the tolerance later
  is a separate change once every consumer receipt is rewritten; no trigger is tracked.
- Flags and keys are removed outright, not kept as a deprecated no-op (that would be the no-op contract the removal
  retires) and not rejected with a new advisory code (new code for a migration no sibling needs: no sibling script,
  CI or config uses them, `scout-01`); the existing errors name the offending flag or key.
- No reversibility fixture test: the repository adds a check only for a concrete failure (`AGENTS.md` Guardrails),
  and no pipeline is planned. Development audits the reworded guidance once against section 3.6 invariants 1 and 2
  and records the result in its final change report.
- Phase 4 and the shared-adapter trim are excluded: neither retires Host-less complexity (the engine logic and the
  shared CLI serve the local Host), so no direction axis favors them here.
- The "`cloud-pr` route (autohub)" labels go and local guidance names `accept-plan` as the Planning route under both
  answers to q1 (section 4), because the label's subject is gone and the guidance text is a second statement of the
  capability's single route.
- No new Host obligation: the runner Non-Goal keeps only what the executor does today (`challenger-05` finding 3).
- Development acceptance items: an integration test reads a receipt carrying `execution_environment` (`local` and
  `cloud`) through sync, status and context with no error; `rg -n 'execution\.environment|execution_environment'
  packages/*/src` matches only the tolerant reader in `features/project/repositories/receipt.py` and its tests; the managed workflows' word counts are reproduced with `wc -w`
  against the baseline in `materials/20261209-host-only-delivery-model-evidence.md` section 7 (rechecked unchanged at
  `ec554604f`, `scout-05`).
- `dev_effort` is `high`: the scope changes a strict published reader and spans devkit-dist, devkit-spec, the catalog
  and about 60 documents.

### Recommendation on plain `accept` (q1): fold

With autohub out, plain non-direct `accept` has no caller in devkit's own flows; `accept-plan` reuses the shared
writer, and `--direct` stays for Backlog and for the local repair of an accepted proposal without a gate record.

| Option | Immediate cost | Later cost | Reversibility | Affected rules and documents |
| --- | --- | --- | --- | --- |
| a fold (recommended) | About 25 files: the CLI form, its 22 tests, about 4 guidance and 8 docs; partial supersession of `ADR-proposal-acceptance` | None from this route | Local: re-add a CLI form; no sibling calls it | `CAP-DLV-proposal-acceptance`, `CAP-DLV-delivery-workflows` command row, `CAP-DLV-proposal-handoff` error row, `CAP-DLV-proposal-planning` repair text, `UC-plan-and-hand-off-a-proposal`, `ADR-proposal-acceptance` plain-route clauses |
| b keep with neutral wording | About 5 wording edits | A documented route, its 22 tests and the plain-route repair branch stay for no caller; acceptance changes keep covering three forms | Nothing to undo | `CAP-DLV-proposal-acceptance` wording only |

The `--direct` repair text stays in its copies under both options; the dead class-level fix text in
`packages/devkit-spec/src/devkit_spec/base/errors.py:250-257` is removed under both. No stated driver ranks the two,
so this is your tradeoff.

### Recommendation on the mode name (q2): keep `local-orchestrated`

With `cloud-pr` gone the "local" contrasts with nothing, but no evidence shows a cost from the name, and a rename adds
about 34 file edits and conflict surface.

### Overlap with concurrent proposals

- `SPEC-challenger-and-planning-direction-balance` has landed (completed); it edited none of this proposal's Jinja
  files, workflows or `CAP-DLV-proposal-acceptance`. Its "Planning runner" wording stays (section 4).
- `PROP-area-blockers-overlay` (draft) owns `ARCH-04-1-ecosystem-boundaries`, `CAP-DLV-proposal-planning` and
  `packages/devkit-spec/src/devkit_spec/`; `PROP-volatile-remarks-store` (draft) owns
  `packages/devkit-spec/src/devkit_spec/`. Overlap is path-level and unverified at file level (turn 2, `scout-05`).
- `PROP-host-proactive-guidance` (draft) shares the spec bundle and sequences after this proposal.
- Renaming `local-orchestrated` (q2) touches about 18 docs and 16 bundle and test files, widening the conflict surface.
