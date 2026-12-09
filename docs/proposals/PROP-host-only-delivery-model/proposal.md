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
  excludes:
    - docs/decisions/
    - specs/
task_kind: feature                    # feature | bugfix: the spec follows sdd-spec-<task_kind>
workflow: sdd-proposal
---

# [PROP-host-only-delivery-model] Retire the Host-less pipeline topology

This draft parks a design discussion (2026-12-08) so the owner can decide later whether to do it. Every phase, name
and compatibility choice below is open; Planning settles requirements. Counts and line numbers were measured during
the discussion and are unverified until Planning's first-turn recheck.

## 1. Background & Hypothesis

devkit was partly shaped for a cloud pipeline: autohub dispatching Codex cloud agents on draft PRs, headless. Today
the owner works locally, through remote access to their own PC, or in provider-hosted cloud sessions that behave like
local ones (Claude Code web, Codex cloud, a headless SDK session). Pipeline-style use is rare.

The real axis is not cloud versus local but **Host present versus Host absent**:

- Host present (every current use): human, main agent acting as Host, and planning or development worker subagents.
- Host absent (pipeline): no Host, so guidance relies on deterministic procedure, recorded envelopes, policy-only
  approvals and explicit user requests.

Hypothesis: devkit can assume a Host in every delivery. Removing the Host-less topology costs little, makes the
delivery model clearer, saves roughly 400 to 800 tokens of Host-less-only text per task, and removes one render
dimension. A future pipeline stays possible by starting a Host inside the cloud task (section 3.6), provided a short
list of invariants is kept.

Overall assessment: the status quo causes no real problems. Removal is about clarity, per-task token savings and one
render dimension fewer. If it is done, the recommendation is Phases 1, 1b and 2 together, Phase 3 evaluated
separately, and Phase 4 deferred.

## 2. Technical Spike Questions

- **Q1 (proceed at all)**: is the clarity and token gain worth the change, given the status quo causes no defects
  (section 3.5)?
- **Q2 (autohub)**: does autohub's Codex dispatch continue? If it does, its dispatch prompt needs an autohub-side
  change to "act as Host, start with /spec" (out of devkit scope), and the timing of that change matters.
- **Q3 (compatibility)**: for existing receipts carrying `execution_environment`, `config.local.toml` `[execution]`
  keys and the `--cloud/--local` flags: reject with an advisory code, or ignore with a notice?
- **Q4 (mode name)**: rename `local-orchestrated` to `orchestrated` (recommended; matches existing orchestration
  vocabulary) or `delegated` (pairs with `direct`)?
- **Q5 (Phase 3a)**: does a direct-mode Host get a full exemption from writing its own worker and answer envelopes,
  or keep a lightweight record for context-loss recovery? Reviewers in the discussion disagreed.
- **Q6 (Phase 3c)**: may the Host plan inline in orchestrated mode instead of always delegating to a
  planning-worker?
- **Q7 (reversibility)**: is one fixture test of a scripted Host pausing and resuming through a fake user channel
  worth adding to guard the invariants in section 3.6?

## 3. Findings

### 3.1 autohub does not run devkit

- autohub (`/Users/mj/workspace/workbench/repos/autohub`, a sibling repository) never calls devkit at runtime, never
  parses envelopes, never runs `devkit workflow` and never reads sentinels. It pins devkit wheels, runs
  `devkit sync --locked`, `devkit run` and `devkit rules check` in CI, reads scaffolded `status:` frontmatter and
  `plan-`/`dev-` branch names, and imports `devkit.advisory`.
- Its `.devkit/config.toml` sets `dev-integration = "auto"` and `proposal-handoff = "auto"`. The Codex cloud agents
  it dispatches follow the repository's devkit guidance headless; operator questions go through Hub's MCP `ask`
  tool. autohub's `docs/runbooks/sdd-runtime.md` states that Hub does not install or run devkit.
- `ARCH-04-1-ecosystem-boundaries` claims autohub parses PR head envelopes and blocks merges on problem envelopes.
  This claim is stale and false.
- Other sibling repositories (rside, app-common, resource-indexer, setup-scripts) use devkit only as a toolchain and
  library. They depend on `devkit sync --locked`, `devkit run`, `devkit rules check`, `devkit docs list --strict` and
  the `devkit.advisory` API, all of which stay.

### 3.2 Code footprint is small

- There is no CI detection, no `--yes` or headless flag and no runner environment variable.
- The only pipeline-specific code is the `execution.environment = local|cloud` switch, about 97 lines in
  devkit-dist:
  - `packages/devkit-dist/src/devkit_dist/features/distribution/cli/selection.py` (`--cloud/--local`);
  - `features/distribution/services/bundles/templates.py`, `services/installation/inventory.py`, `local_render.py`,
    `usecases/sync.py`, `status.py`, `models/results.py`;
  - `features/project/repositories/receipt.py` and `local_config.py`;
  - the `config show` field;
  - one call in devkit-spec:
    `packages/devkit-spec/src/devkit_spec/features/delivery/usecases/native_plan_accept.py`.
- Contract surface around it: the receipt field `execution_environment`, the byte-identical local-cloud-local round
  trip rule, `RECEIPT_STALE` mismatch handling and `--no-save --cloud` in `CAP-DIST-sync-and-transactions` (about
  lines 575 to 600).
- Its original reason, hiding MCP guidance from cloud agents (`SPEC-cloud-agent-rendering`), ended with
  `ADR-remove-mcp-surface`.

### 3.3 Guidance footprint

Spec bundle root: `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`.

- 15 `{% if execution.environment == "local" %}` branches in 9 `.jinja` files:
  - `skills/spec/references/completion.md.jinja`, `git-policy.md.jinja`, `backlog.md.jinja`;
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
  may stay, shortened. Also `packages/devkit-catalog/README.md:144`.

### 3.4 Normative sources

- `ARCH-04-delivery-strategy`: modes `direct`, `local-orchestrated` and `cloud-pr` (about lines 54-55 and 75).
- `ARCH-04-1-ecosystem-boundaries`: Cloud Agent "mirrors worker execution", `cloud-pr` columns, autohub web UI cards
  and approval webhooks (about lines 69, 96 and 116-131).
- `ARCH-04-2-delivery-policy`: §2 modes are transient and MUST NOT be stored in config; the worktree flowchart's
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
- `CAP-DLV-delivery-workflows`: the Host in direct mode writes a worker envelope and answers in its own commit
  (lines 463-464); recovery (lines 96-106).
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
  main load: 10 to 35 percent of their text is runner, exception, merge or cloud text (`sdd-session-feature.md` 417
  of 1188 words; `sdd-spec-feature.md` 355 of 1415, including 181 words of runner sections). That is about 400 to
  800 tokens per task of Host-less-only text.
- About 40 tests (about 750 lines in 15 files) cover the two-mode split, for example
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

All phases are options for Planning; none is settled.

### Phase 1: documents and guidance (low risk, the main token win)

- Remove the `cloud-pr` mode, the Cloud Agent role and the autohub columns and claims from
  `ARCH-04-delivery-strategy`, `ARCH-04-1-ecosystem-boundaries` and `ARCH-04-2-delivery-policy` (drop the "Mode is
  cloud-pr?" branch and the worktree flowchart branch). Fix the stale autohub claims.
- Reword `ADR-orchestration-workers` through the SDD route (a wording repair or a superseding ADR, per its effect).
- Workflows: remove "Runner notes" and the feedback breakpoint, keeping one sentence: the Host serializes the
  docs-reflection-to-merge window across parallel workers. Remove Cloud Agent, autohub and Work Plan Item wording and
  the "no Hub invocation" disclaimers.
- Catalog playbooks: remove the "unattended run" sentences.
- Rename the mode `local-orchestrated` to `orchestrated` (Q4). Modes are transient and not stored in config
  (`ARCH-04-2-delivery-policy` §2) and have no code enum; the rename touches about 18 docs files and about 15 bundle
  guidance and test files. Historical `specs/` stay untouched; `accept-plan --mode` values are unrelated.

### Phase 1b: code (low to medium risk)

- Remove `execution.environment`, `--cloud/--local`, the receipt field, the `[execution]` local config keys and the
  `config show` field.
- Collapse the Jinja branches to the local text; turn files with no other variables back into plain Markdown.
- Remove the cloud render tests.
- Open (Q3): compatibility for existing receipts, `config.local.toml` `[execution]` and the removed flags.

### Phase 2: fold non-direct `proposal accept`

- One acceptance route for Planning (`accept-plan`); keep `--direct` for Backlog.
- Collapse the three-way `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED` repair to "the Host asks the user and reruns".
- About 8 to 10 files.

### Phase 3: Host-proactive guidance (independent of the deletion; highest perceived value)

- (a) A direct-mode Host is exempt from writing its own worker and answer envelopes. Open (Q5): full exemption or a
  lightweight record for context-loss recovery.
- (b) The Host answers worker questions it can judge (`by: host`) and escalates to the user only for scope, contract
  or acceptance-criteria changes.
- (c) Allow inline Planning by the Host in orchestrated mode instead of always a planning-worker. Open (Q6).
- (d) The accept, land and handoff sequence is restated in about 5 places (`spec-orchestrate` step 4,
  `spec-review-proposal` step 4 and closing, `spec/references/worktree.md.jinja` §1, `spec-next`
  workflow-signals, `sdd-proposal` gate rules). Make `spec-review-proposal` its single owner and link from the
  others; the Host decides the timing; the `needs_recovery`/no-rerun rule stays with the owner.
- (e) Worker question `context` is written for the Host and kept brief.
- (f) Relax the UI-shaped request contract (`CAP-DLV-human-interaction` title of at most 40 characters, the
  one-renderer clause).

### Phase 4: workflow engine (deferred; likely not worth it)

- Fold the `exception` and `merge` stages and the runner-class checks in the workflow engine
  (`packages/devkit/src/devkit_agt/features/workflow/` `evaluate.py`, `checks.py`, `definition.py`, `validation.py`;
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

- Sibling repositories or autohub depending on a removed flag or receipt field break unless Q3 is answered with a
  compatible path.
- autohub's Codex dispatch, if it continues, loses its cloud-specific guidance until its prompt changes (Q2).
- Dropping invariants in section 3.6 would make a later pipeline costly to restore.
- Phase 3 changes Host behavior, not only text; it needs its own evaluation.
- Phase 4 is a rewrite with broad test impact.

## 5. Open Decisions

- Whether to proceed at all (Q1).
- Whether autohub's Codex dispatch continues (Q2), which decides the autohub-side follow-up.
- The compatibility policy for removed flags, config keys and the receipt field (Q3).
- The new mode name (Q4).
- Phase 3(a) and 3(c) (Q5, Q6).
- Phase grouping: recommended Phases 1, 1b and 2 together, Phase 3 separately, Phase 4 deferred.

## 6. Lifecycle & Retirement Criteria

- On Acceptance: recorded with `devkit spec proposal accept` after Planning, or `--direct` for an eligible draft in
  Backlog; handed off to a spec bundle on `dev-host-only-delivery-model`; the proposal is deleted there and its
  decisions become ADRs.
- On Rejection: one base commit deletes the proposal and keeps what is still useful, with the user's decision and
  reason in its message; `plan-host-only-delivery-model`, if created, is discarded unmerged.
