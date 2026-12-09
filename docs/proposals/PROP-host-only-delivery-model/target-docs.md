---
id: PROP-host-only-delivery-model-target
title: Target Living Spec Structure for PROP-host-only-delivery-model
status: draft
proposal: PROP-host-only-delivery-model
created_at: 2026-12-09
targets:
  - file: docs/architecture/ARCH-04-delivery-strategy.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-04-2-delivery-policy.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-performance-pass.md
  - file: docs/capabilities/delivery/CAP-DLV-backlog-and-milestones.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
  - file: docs/capabilities/delivery/CAP-DLV-review-refactor.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-definitions.md
  - file: docs/capabilities/distribution/CAP-DIST-agent-projections.md
  - file: docs/capabilities/distribution/CAP-DIST-content-packages.md
  - file: docs/capabilities/distribution/CAP-DIST-sync-and-transactions.md
  - file: docs/capabilities/distribution/CAP-DIST-manifest-spec.md
  - file: docs/capabilities/distribution/CAP-DIST-context-and-playbooks.md
  - file: docs/capabilities/distribution/CAP-DIST-workspace-ownership.md
  - file: docs/steering/glossary.md
  - file: docs/decisions/2026-10/20261022-configuration-language-and-rendering.md
  - file: docs/development/reference/distribution.md
  - file: docs/decisions/2026-11/20261102-orchestration-workers.md
  - file: docs/decisions/2026-10/20261022-proposal-acceptance.md
  - file: docs/decisions/2026-11/20261102-delivery-classification.md
  - file: docs/decisions/2026-11/20261110-verification-execution-ownership.md
  - file: docs/decisions/2026-11/20261102-mcp-runtime-and-shared-artifacts.md
  - file: docs/usecases/governance/UC-review-and-refactor-accumulated-slop.md
  - file: docs/usecases/governance/UC-speed-up-selected-slow-operations.md
---

# [Blueprint] PROP-host-only-delivery-model: Target Living Spec Structure

Planning turn 2 writes the targets of the settled scope (`proposal.md` section 7): Phase 1 (retire `cloud-pr`, the
Cloud Agent and runner text, with the `ARCH-04-1-ecosystem-boundaries` correction) and Phase 1b (remove the render
dimension). Section 5 lists the targets only the plain `accept` fold adds (the turn 2 Direction tradeoff); they are
drafted if that answer folds. Line numbers are at HEAD `ec554604f`; cite rules by name, not number. If the user
renames `local-orchestrated` (turn 2 question), Development applies the new name to every draft below.

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-HARN-agent-guidance`

4. **Host-mode classification**: Replaces **Classification**. WHILE the approach is SDD, the `spec` skill MUST classify work on `task-kind`, then `planning-depth`, then per activity
   the mode and `activity-effort`, after reading `devkit spec policy`, propose the classification for the user to
   state at intake (for `proposal` depth, scaffolding `planning_effort` and provisional `dev_effort` hints on
   `proposal.md`, refining `dev_effort` before `plan-accept`, and using `dev_effort` from `handoff` as the default
   Development start hint while recording confirmed run effort only on `worker-NN.yaml` envelopes), and drive the one
   workflow `sdd-<planning-depth>[-<task-kind>]` (`CAP-DLV-delivery-workflows`). `planning-depth` follows what must be
   settled before implementation, not size.
   Unit depths write `spec.md`, `plan.md` and `tasks.md` before production code; a `session` task writes no Unit,
   envelope, gate record file or reconcile document. The Host raises the depth on its own judgment (`[tool.spec]
   depth_escalation = "ask"`: after the user's confirmation), never lowers it except through a proposal's handoff or,
   on the user's explicit decision at pickup, the session reclassification of a queued draft
   (`ADR-delivery-classification`), and a `session` → `spec` raise keeps
   the work by adding a spec Unit; Development never returns to Planning, and a wrong direction is a close (depth
   escalation, supersede or abandon) under a new slug. The mode is chosen per activity: `direct` by default,
   `local-orchestrated` only on the user's instruction. Explicit user instructions take precedence.

Only the last sentence changes (`cloud-pr` dropped); on landing the rule keeps the name **Classification**, so its
rule ID stays.

### `CAP-DLV-project-policy`

6. **Host-mode Git policy levels**: Replaces **Git policy levels**. `[tool.spec] worktree` applies to `direct` mode only (`local-orchestrated` always runs each
   worker in a worktree): `"required"` runs every `spec` and `proposal`
   activity on its activity branch in a separate worktree; `session` depth is never required to. `"auto"` leaves the choice to the agent: a worktree when the
   checkout holds changes unrelated to the task (the user's uncommitted work must stay put), another task is in flight
   in the checkout, or the user asks; otherwise the current checkout, on the activity branch started with
   `devkit worktree start <branch> --no-worktree`.
   Switching branches in that checkout changes the branch seen by every session using its directory; another
   session can commit to the checked-out task branch. The direct user coordinates shared sessions and may choose
   a separate worktree for a session task. The local orchestration Host coordinates workers, which still run
   in their own worktrees.
   `pull_request = "required"` integrates every task, `session` depth included, through a pull request (local
   integration, `IntegrationService.prepare`, is refused with `WORKTREE_PR_POLICY`); `"auto"` uses one when the task needs platform review or CI, the base branch refuses
   direct pushes, or the user asks, otherwise a local merge. The integration path does not choose the worktree: a task integrating
   through a pull request may run on its branch in the current checkout. Each `auto` choice and its reason are reported in the final change report's
   assumptions; an explicit user request naming the checkout or the integration path overrides the policy for that
   task only, recorded there too.

Only "`cloud-pr` uses the runner's checkout" is dropped; on landing the rule keeps the name **Git policy levels**. Non-rule edit in "Feedback capture policy"
(line 262): "starts no new worker/Cloud Agent" becomes "starts no new worker".

### `CAP-DLV-performance-pass`

1. **Confirmed entry**: Replaces **Entry**. The playbook MUST run only when the user invoked or confirmed it; invocation, a scheduled trigger naming it and a clean measurement MUST NOT authorize a change, and IF the run is unattended, THEN it MUST stop at the decision round with nothing applied.

On landing the rule keeps the name **Entry**; "an external runner naming it" becomes "a scheduled trigger naming it"; the unattended boundary stays.
The Out-of-scope bullet "a scheduler or trigger (external runners, `ADR-playbook-retrieval`)" drops "external
runners".

### Non-rule capability edits

- `CAP-DLV-delivery-roles` §4.1.2 (lines 245-246): drop "Local and cloud share these obligations;" and "promises no
  Hub invocation or"; keep "optional inspect promises no automatic semantic ownership enforcement".
- `CAP-DLV-delivery-workflows` §2 Non-Goals, "Scope Excluded: a runner" (lines 55-57): becomes "Scope Excluded:
  runner evaluation. The executor declares `lint-ci-clean` and `merged` with `--given` and integrates each unit
  through the integration procedure; `class: runner` checks are declared, never evaluated." No new Host obligation
  is added. The "Planning runner" wording of `CAP-DLV-proposal-planning` (the Planning
  executor) is unrelated and stays.
- `CAP-DLV-workflow-definitions` check-class table (line 143): the `runner` row's evaluator "an external runner (CI);
  declared only" becomes "the executor; declared only".
- `CAP-DLV-review-refactor` Out of scope (line 35): drop "external runners" as in `CAP-DLV-performance-pass`.
- `CAP-DLV-backlog-and-milestones` (line 43): drop the "autohub dependency" wording from the Backlog routing line.
- `CAP-DLV-proposal-acceptance` (lines 53, 156): drop the "`cloud-pr` route (autohub)" labels. Under the Direction
  tradeoff option b (keep), plain `accept` is described as the primitive that records acceptance on the current
  proposal checkout without integration; under option a (fold) section 5 applies.

### Render removal (`PADR-remove-execution-render-dimension`; prose, no numbered rule changes)

- `CAP-DIST-content-packages` §1 paragraph **Execution-aware bundle text** (lines 68-71): removed.
- `CAP-DIST-sync-and-transactions`:
  - receipt field bullet (line 97): becomes "`execution_environment`: no longer written; a receipt that carries it
    with `local` or `cloud` is read and the value ignored. It is the one key the strict reader tolerates beyond the
    current schema.";
  - strict reader paragraph (line 107): "unknown keys" gains "other than the tolerated `execution_environment`";
  - "Checkout-local configuration and execution" (lines 572-606): drop `[execution] environment` from the accepted
    local keys and `execution` from the shared keys (a present `[execution]` table becomes
    `CONFIG_LOCAL_KEY_FORBIDDEN` or `CONFIG_INVALID` like any unknown key); drop `execution_environment` from the
    `config show` object and `resolve_execution_environment`; drop "Cloud means interactive approval is
    unavailable ..."; drop the `sync --cloud`/`--local` paragraph, `--no-save --cloud` and the local-cloud-local round
    trip; keep `--no-save` for shared selection; retitle the section "Checkout-local configuration";
  - "Personal rendering and evidence": drop "Both use the same selected execution environment, so this dimension
    cannot bypass personal-output restrictions."; the `local-render.json` paragraph (line 617) binds the digest to
    the canonical receipt digest, effective bundle variables and presentation preferences only, and drops "Context
    validates this digest using the canonical receipt mode ..." and "personal evidence requiring that mode is stale
    until sync".
- `CAP-DIST-manifest-spec` (line 265): templates receive only the resolved `vars` mapping; drop the reserved
  `execution.environment` sentences and "Projectless planning uses `local`".
- `CAP-DIST-workspace-ownership`: the `local-render.json` tree comment (line 37) drops "render mode"; line 263 drops
  "Canonical execution mode is not a personal preference: ordinary sync may rewrite tracked managed/projection files
  when switching local/cloud." and "The receipt records actual render mode; no-save rendering MUST leave persisted
  runtime settings unchanged."
- `CAP-DLV-proposal-acceptance` (line 177): "environment" leaves the list of what the invocation binds.
- `docs/steering/glossary.md` (line 58): "excludes clone-local execution environment and publication authority"
  becomes "excludes publication authority".
- `CAP-DIST-agent-projections` (line 51): "render with resolved bundle variables and the canonical execution
  environment" becomes "render with resolved bundle variables".
- `CAP-DIST-context-and-playbooks` (line 103): drop the recorded render mode paragraph; context validates rendered
  bytes against the receipt without a render mode.
- `CAP-DLV-delivery-workflows` (lines 563-564): the "Rendered local/cloud" regression-test pointer becomes
  "Rendered guidance".

## 2. Use Cases Plan (docs/usecases/)

- `UC-review-and-refactor-accumulated-slop` (line 132) and `UC-speed-up-selected-slow-operations` (line 144): keep
  the "unattended run stops at the decision round" step; drop external-runner wording only.
- `UC-plan-and-hand-off-a-proposal`: changes only under the plain `accept` fold (section 5).

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

### Architecture (statement owner of the mode taxonomy and ecosystem boundaries)

- `ARCH-04-delivery-strategy`: Planning and Development rows (lines 54-55) and the Execution Mode node (line 75) name
  `direct · local-orchestrated` only.
- `ARCH-04-2-delivery-policy`: §1 principle 2 (line 22) lists `direct` and `local-orchestrated`; the worktree
  flowchart drops the `cloud-pr` branch (line 60); §4 drops the "Mode is cloud-pr?" decision (lines 85-87) so
  integration goes to the `pull_request` policy directly.
- `ARCH-04-1-ecosystem-boundaries` (correctness repair included in every scope):
  - summary and §1: autohub stays only as a sibling consumer that pins wheels and runs `devkit sync --locked`,
    `devkit run`, `devkit rules check` and `devkit.advisory` (runtime pinning point 2 stays); drop "cloud execution
    layer" and the `AH` node's "cloud execution & ops" label;
  - §2 autohub row (line 69): drop the PR runner dispatch and conversational approval role;
  - §3 Shared Data Contracts: remove the autohub Role column, including the false claims that autohub parses PR head
    envelopes (line 77) and blocks merging on problem envelopes (line 80);
  - §4: remove the Cloud Agent actor (line 96) and the `cloud-pr` column of the role-to-actor mapping (lines
    116-123);
  - §5: remove the `autohub` column (lines 129-134, including the web UI cards and approval webhooks row);
  - §6: drop "Cloud runner dispatch" from the Proposal handoff row (line 144).
  Source identity: `envelopes/scout-04.yaml` (autohub does not run devkit at runtime) and the settled answer that
  devkit does not support autohub's headless runs (`envelopes/answer-01.yaml`). Verification: no row of the document
  names autohub as a delivery actor; `devkit rules check` passes.

### Decisions

- New ADR from `PADR-retire-host-less-topology`; it supersedes `ADR-orchestration-workers` and
  `ADR-proposal-acceptance` in part (clauses in the PADR).
- New ADR from `PADR-remove-execution-render-dimension`; it supersedes `ADR-configuration-language-and-rendering` in
  part (the Execution-aware rendering clauses named in the PADR).
- Development adds the "Superseded in part by" pointer line to each superseded ADR.
- `ADR-verification-execution-ownership` (line 58): the local/cloud routing test pointer becomes a local-only
  guidance pointer (reference repair).
- In-place wording repairs (no decision change): `ADR-proposal-acceptance` context line 35 ("shared by the local Host
  and autohub" becomes "shared by every Host route"); `ADR-delivery-classification` line 186 ("Workers and Cloud
  Agents never do it" becomes "Workers never do it"); `ADR-mcp-runtime-and-shared-artifacts` cloud wording at lines
  144-145, 170 and 215 is historical context and gets a one-line note naming the new ADR instead of a rewrite. No
  edit to `ADR-orchestration-workers` line 247 or `ADR-verification-execution-ownership` line 40: they name only
  `local-orchestrated` or the execution environment (turn 2 recheck), unless the mode is renamed.
- Unchanged: `CAP-DLV-test-management` rule 14 ("Cloud example", consumer CI without a Host) and its
  `ADR-verification-execution-ownership` mapping.

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `docs/development/reference/distribution.md` (lines 61, 87, 108, 342-345): drop the execution environment, the
  flags and the `[execution]` key.
- Outside `docs/` (named for Development, no Living Spec target): `guides/INSTALL_GUIDE.md` "Cloud setup" (lines
  242-246) is removed and its links in `guides/install/new-repository.md:93` and
  `guides/install/existing-repository.md:226` are dropped (a cloud Host session follows the ordinary setup);
  `packages/devkit-dist/src/devkit_dist/bundles/devkit/bundle/instructions/consumption.md:42` drops the
  `execution` table sentence.

## 5. Option-dependent targets (drafted if the fold is chosen)

### Plain `accept` fold (turn 2 Direction tradeoff, option a)

- `CAP-DLV-proposal-acceptance`, `CAP-DLV-delivery-workflows` (line 519), `CAP-DLV-proposal-planning` (lines 73-74),
  `CAP-DLV-proposal-handoff` (error row), `UC-plan-and-hand-off-a-proposal`, `docs/steering/glossary.md`,
  `docs/development/reference/integration.md`; the new ADR supersedes the plain-route clauses of
  `ADR-proposal-acceptance` in part; the `--direct` repair form stays.
