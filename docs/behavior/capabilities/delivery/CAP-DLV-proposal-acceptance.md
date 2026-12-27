---
id: CAP-DLV-proposal-acceptance
title: Proposal acceptance
summary: "Proposal acceptance records an agreed direction with the Host's composed accept-plan, which also commits and integrates Planning, or with accept --direct for an eligible draft or repair. Review briefings and decision-boundary policies bound what each acceptance may do and which effects stay pending."
area: delivery
status: active
created_at: 2026-12-03
usecases:
  - UC-plan-and-hand-off-a-proposal
invariants: [INV-request-ownership]
entrypoints:
  - packages/devkit-development/src/devkit_spec/features/delivery/cli/proposals.py
  - packages/devkit-development/src/devkit_spec/features/proposals/usecases/accept.py
---

# [CAP-DLV-proposal-acceptance] Proposal acceptance

## 1. Summary

Acceptance records that a proposal's direction is agreed: the Host's composed `accept-plan` after Planning, which
also commits the acceptance and integrates Planning under Host-carried authority, and `accept --direct` for an
eligible draft or as a repair. `proposal report` prints the briefing the Host presents first, and the
decision boundaries say what `ask` and `auto` authorize.

## 2. Scope & Boundary

- **In-Scope**: the `accept`, `accept-plan` and `report` command/library/output/error interfaces, Host authority
  for the composed acceptance, review briefings, policy-aware decision boundaries and partial-effect recovery of
  acceptance.
- **Out-of-Scope**:
  - Proposal and PADR creation and the Backlog `check`: `CAP-DLV-proposal-authoring`.
  - Handoff, the composed handoff and prune: `CAP-DLV-proposal-handoff`.
  - Planning, layout, eligibility and preservation policy: `CAP-DLV-proposal-planning`.
  - The SDD approach precondition (`SPEC_LIFECYCLE_INACTIVE`): `CAP-DLV-delivery-workflows`, Adaptive development
    applicability.
  - Workflow evaluation: `CAP-DLV-workflow-orchestration`; generic spec scaffolding: `CAP-DLV-spec-bundles`.
- **Non-Goals**: **Scope Excluded**: inferring approval, dispatching agents or granting publication authority.

## 3. Business Rules & Policies

1. **Planning policy**: Acceptance operations MUST retain the approval, eligibility, preservation and retirement
   policies in `CAP-DLV-proposal-planning` §3; the interfaces below define their execution and recovery.
2. **Verification boundary**: Confirmed Git effects MUST remain distinct from pending landed-head verification,
   as specified in 4.5.

## 4. Interfaces & Data Contracts

Direct eligibility, acceptance and composed Planning acceptance accept the optional library keyword
`task_context: str | None = None`. The CLI takes the same continuation as `--task-context JSON`.
See `CAP-DLV-delivery-workflows`, Adaptive development applicability, for validation and preflight
refusals (`ARGUMENT_INVALID`, `TASK_APPROACH_UNRESOLVED`, `SPEC_LIFECYCLE_INACTIVE`, exit 2).
Omission keeps project behavior. Task selection grants no approval.

### 4.1 Commands and Options

Every command takes `-w/--workspace-root`, `--format text|json`, `-q`, `-v` and `--strict` (`CAP-HARN-command-mount`).

```bash
uv run devkit spec proposal accept-plan fast-engine --by user --mode accept_only   # base checkout, plan-<slug> after review
uv run devkit spec proposal accept small-fix --by user --direct --check --note "<reason>"  # read-only first
uv run devkit spec proposal accept small-fix --by user --direct --note "<reason>"   # base checkout, after the sweep
```

| Option | Command | Meaning |
| --- | --- | --- |
| `--task-context JSON` | `accept`, `accept-plan` | Optional SDD continuation, including eligibility preview. |
| `--by` | `accept`, `accept-plan` | Required: `user` for explicit acceptance or `policy` under owning `plan-accept=auto`; other values are usage errors (exit `2`). |
| `--note` | `accept` | The decision note; with `--direct` the eligibility reason, required (blank: `ARGUMENT_INVALID`, `[TARGET] --note`, before the proposal is read). |
| `--direct` | `accept` | Required for `accept`: accept an eligible draft on the base checkout, or repair an accepted proposal without its record and without a `worker` envelope (`CAP-DLV-proposal-planning#one-writer-of-an-acceptance`). |
| `--check` | `accept` | Run every check of the form and write nothing. |
| `--mode` | `accept-plan` | Required: `accept_only` accepts and integrates `plan-<slug>`; `accept_and_handoff` also prepares the Development handoff, left not started. Other values and a missing `--mode` are usage errors (exit `2`). |
| `--effort` | `accept-plan` | The Development activity-effort `low`, `medium` or `high`; `accept_and_handoff` without it is `SPEC_PROPOSAL_APPROVAL_REPLY_INVALID`. |

`accept` has no `--mode` or `--effort` and `accept-plan` has no `--note`, `--direct` or `--check`: each is a click
usage error (exit `2`); no shim keeps the earlier composed form of `accept`. `accept` without `--direct` writes
nothing and is `SPEC_PROPOSAL_ACCEPT_REFUSED`, its `[FIX]` naming `accept-plan` for a proposal in review and
`accept --direct --note` for a draft. `accept-plan` has no dry run: its
readiness refusals in preparation come before its first write and a later failure returns `needs_recovery` with
`completed_steps`; its help names `devkit spec proposal report <slug>` and `devkit workflow envelope check --unit
docs/work/proposals/PROP-<slug>` for the read-only material the Host presents.

### 4.2 Output

```text
[ACCEPT_CHECK: PROP-small-fix form=direct path=docs/work/proposals/PROP-small-fix/proposal.md eligible=yes pending=-]
[ACCEPTED: PROP-small-fix form=direct path=docs/work/proposals/PROP-small-fix/proposal.md status=accepted decision=docs/work/proposals/PROP-small-fix/decisions/02-gate-plan-accept.yaml]
```

- `accept`: `[ACCEPTED: <id> form=direct|repair path= status=accepted decision=<record>]`; with `--check`
  `[ACCEPT_CHECK: <id> form= path= eligible=yes|no pending=<requests>|-]` and nothing written; the result reports eligibility without a pending-intent condition. JSON: `proposal`, `path`,
  `form`, `status` (the current one under `--check`), `checked`, `eligible`, `decision` (`null` under `--check`),
  `pending`. `accept-plan` reports the acceptance in its composed output, described in 4.5.

### 4.3 Library

```python
from devkit_spec.features.proposals import AcceptProposalUseCase

accepted = AcceptProposalUseCase().execute(root, "small-fix", by="user", note="<reason>", direct=True)  # AcceptResult (check=True: read-only)
```

### 4.4 Codes

`0` success; `1` a negative answer (`accept --check`: `eligible=no`) or a composed acceptance that stopped after
some effects; `2` refused or failed (nothing was accepted).
Warnings and `--strict` follow `ARCH-08-1-agent-output`. Every command an advisory or
`[NEXT_CMD: ...]` names is written as the agent runs it, `uv run devkit ...`.

| Code | Level | Class | Condition |
| --- | --- | --- | --- |
| `SPEC_PROPOSAL_SLUG_INVALID` | `ERROR` (`INPUT_ERROR`) | `ProposalSlugError` | The slug keeps no letter or digit after normalization. |
| `SPEC_PROPOSAL_NOT_FOUND` | `ERROR` (`INPUT_ERROR`) | `ProposalNotFoundError` | No bundle or single-file proposal has the slug. |
| `SPEC_PROPOSAL_INVALID` | `ERROR` (`INPUT_ERROR`) | `ProposalInvalidError` | `[TARGET]` names the file. The proposal, its blueprint or a PADR cannot be read or its frontmatter does not parse; or the composed acceptance finds a `task_kind`, effort, `title` or `summary` it cannot use. |
| `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED` | `ERROR` (`INTERACTION`) | `ProposalAcceptanceUnrecordedError` | The composed `accept-plan` on `plan-<slug>`: a bundle bound to `sdd-proposal` says `accepted` without an effective accepted `gate:plan-accept` (`CAP-DLV-proposal-planning#approval-is-explicit-and-recorded`); nothing written. `[FIX]` names the slug's exact repair command. |
| `SPEC_PROPOSAL_POLICY_NOT_AUTO` | `ERROR` (`BLOCKED`) | `ProposalPolicyNotAutoError` | `accept --by policy` or `accept-plan --by policy` while the owning `plan-accept` policy is not `auto`; nothing written. The composed form checks it before the checkout, and every command a composed refusal names keeps the caller's own `--by`. `[REPORT]` says the user accepts explicitly or changes the policy; no fix suggests `--by user`. |
| `SPEC_PROPOSAL_ACCEPT_REFUSED` | `ERROR` (`INPUT_ERROR`) | `ProposalAcceptRefusedError` | `accept`: no `--direct` (`[FIX]` names `accept-plan` for a proposal in review), or the status does not allow the form (a proposal in review, an accepted proposal whose record exists, a legacy rejected one), or the proposal is single-file or unbound (`CAP-DLV-proposal-planning#one-writer-of-an-acceptance`). |
| `SPEC_PROPOSAL_NOT_ELIGIBLE` | `ERROR` (`INTERACTION`) | `ProposalNotEligibleError` | `accept --direct`: one or more direct-acceptance conditions fail, each a `blocking:` detail; nothing written. `[FIX]` names the exact `worktree start plan-<slug>` command. `accept --check` reports the same conditions under `pending` as `eligible=no` and exits `1`. |
| `SPEC_PROPOSAL_APPROVAL_STALE` | `ERROR` (`INTERACTION`) | `ProposalApprovalStaleError` | The anchor changed before acceptance or rollback. Preserve the newer contents and reconsider the operation from a fresh read (`INV-request-ownership#source-comparison`). |
| `SPEC_PROPOSAL_GATE_NOT_OPEN` | `ERROR` (`INTERACTION`) | `ProposalGateNotOpenError` | `accept --direct`: the workflow did not open `gate:plan-accept` (a missing sweep, a hold); the writer restores its own unchanged status edit, `[DETAIL]` lists the unmet checks and hold reasons and `[TARGET]` the proposal; the user resolves them with the agent before the same command reruns. |
| `SPEC_PROPOSAL_WRONG_WORKTREE` | `ERROR` (`INPUT_ERROR`) | `ProposalWrongWorktreeError` | The acceptance writer's planning form on another branch than `plan-<slug>` (no CLI path reaches it). The composed `accept-plan` off the retained base checkout, with the exact command in `[FIX]`. |
| `ARGUMENT_INVALID` | `ERROR` (`INPUT_ERROR`) | devkit's `ArgumentError` | `accept`: `--direct` with a blank `--note`. |

Codes of the composed acceptance and `proposal report` are listed in 4.6.

### 4.5 Host-authorized proposal lifecycle CLI

The Host presents the proposal's purpose (`CAP-DLV-proposal-planning#purpose-shown-at-acceptance`), findings, source
commit, target branch, worktree path and effects, receives the user's conversational decision under `ask`, then
invokes the CLI. CLI invocation alone does not establish approval;
the CLI does not accept a proof, token or published report and cannot authenticate the conversation. It revalidates
source, base policy, workflow readiness, worktree provenance and cleanup targets before each mutation. `auto`
authority comes only from the retained base policy.

`devkit spec proposal accept-plan <slug> --by user|policy --mode accept_only|accept_and_handoff` (`--effort` selects
the Development effort of `accept_and_handoff`) validates
the reviewed `plan-<slug>`, records `status: accepted` and `gate:plan-accept`, commits the exact acceptance delta,
and executes approved local Planning integration. Both modes return acceptance and merge effects with
`verification=pending`; `accept_and_handoff` MUST leave handoff not started. Its continuation retains requested and
selected mode, activity effort, authorized handoff scope, authority and landed SHA. The Host synchronizes dependencies
and runs final checks in fresh processes, then invokes the existing handoff command under unchanged authority.
For identified work, both the JSON continuation command and text next action carry a shell-quoted
`--task-context` from the validated request. After fresh checks, recover the original task, verify live
ownership again and refresh the argument with any additional matching references. Stop on conflict.
Changed scope/effects require revalidation. `accept_only` completes only after its accepted landing passes final checks.
WHEN a moved target changed the reviewed proposal directory, preparation MUST refuse before the acceptance commit
with `SPEC_PROPOSAL_APPROVAL_NOT_READY`. Git conflicts refuse with `WORKTREE_MERGE_CONFLICT`. No old-runtime merged
content rules or receipt checks run. A conflict-free moved target becomes the first parent and the exact acceptance
commit the second parent (`ADR-post-merge-verification`).

The composed handoff `devkit spec proposal handoff <slug> --effort` runs under the same Host authority
(`CAP-DLV-proposal-handoff` 4.9).

The command prints one outcome (`ARCH-08-1-agent-output`):
`[ACCEPTED: PROP-<slug> status=accepted mode= authority= completed= target_sha= landed_sha= verification=pending handoff=not_started]`
and `[NEXT_ACTION: "..."]` naming synchronization, final checks and the authorized fresh handoff continuation.
Acceptance MUST NOT emit handoff worktree or commit fields before handoff occurs. JSON includes the continuation's
mode, effort, unit, landed SHA, authority and handoff-authorized flag.
Successful Git effects exit `0` (`1` under strict warnings); this is not a final-test pass. A failure after effects
prints the corresponding `_STOPPED` sentinel, completed effects, next action and errors, exiting `1`. A refusal
before effects exits `2` with its errors. JSON returns one result or error document.

`accept-plan --mode accept_and_handoff` and the composed handoff read the `proposal-handoff` policy
(`CAP-DLV-project-policy#decision-boundaries-and-task-intent`).

These operations do not dispatch a worker, create a pull request or authorize final Development integration. A
partial result requires Git/worktree inspection; after an already-landed operation, recovery runs only a guarded
remaining cleanup. `ADR-delivery-approval-and-lifecycle-authority` defines Host authorization and recovery boundaries.

`accept-plan` is the single Planning acceptance route, which the Host runs itself: it already includes the integration and
cleanup, so no git-operator job precedes or follows it, and git-operator has no acceptance operation. WHEN a refusal
comes after the acceptance commit (a Git conflict or a target that moved between preparations), THEN the result is
`needs_recovery` with `completed_steps` and the accepted, unmerged `plan-<slug>` returns to the Host with the
reported code; the Host prepares the source on that branch (a base merge and `devkit rules fix` when the code
calls for them) and only then reruns the same command, which continues from the acceptance commit. A rerun that
would repeat a deterministic refusal is not made.

### 4.6 Proposal review briefings and combined acceptance

`devkit spec proposal report <slug> [--source-sha <sha>]` prints the report template Markdown for the proposal at
that source on stdout (JSON: `proposal`, `source_sha`, `report`), read-only; `--source-sha` defaults to the workspace
`HEAD`, and JSON reports the resolved SHA. The source is a real full commit at clean current `plan-<slug>` HEAD (reviewing or accepted),
or a clean accepted base HEAD for standalone handoff.
Language is the owning workspace preference, normalized to ko/en. The briefing reports three sections for outcome,
decisions and proposed approval effects (identifying the recommended Development effort), plus any boundary impacts,
planning effort/support, open decisions/waivers and unverified areas.
Proposal reports are not stored; acceptance operates directly on the committed proposal files and git HEAD.

`--by user` records decision provenance; it is not an authenticated credential. Required-PR refuses this local route.

The invocation binds exact source/base commits, Git and extension identities, effective configuration
and cleanup targets. The common-directory integration lock covers acceptance and
integration. Only the service-created acceptance record/status delta and its direct-child commit are permitted;
normal commit gates and retained Git/authority checks still run. The base cannot advance during the
invocation; a base that moved before it is merged by the integration itself. Cleanup
revisions equal to the source SHA may follow only that exact verified acceptance child with identical targets.
If the Host conversation is declined, canceled or unavailable, the Host does not invoke the CLI and no lifecycle state
changes.

Partial progress returns completed steps, source/acceptance/landed SHAs, integration progress, worktree results and
a next action. No executable credential survives a return or restart. The Host retains its existing decision for unchanged authorized handoff scope; changed effects need revalidation. Fresh decisions cover only additional effects: accepted Planning commits are never replayed, and strictly matched clean pinned worktrees can retry
setup/handoff. Dirty or mismatched partial state requires inspection; it is never rolled back or treated as completed
merely because a branch exists. When the commit gate refuses an acceptance commit, the service checks
that `HEAD` still points to the reviewed source, both staged entries still match the ones it staged and the
proposal and gate record still contain exactly the bytes it wrote. Only then does it unstage the two paths,
restore the original proposal, remove the gate record and report `SPEC_PROPOSAL_ACCEPT_COMMIT_REFUSED` with the
gate output. On any mismatch it leaves the index and working files untouched and reports
`SPEC_PROPOSAL_APPROVAL_STALE` for inspection before retrying.
See `ADR-proposal-acceptance` and `ADR-delivery-approval-and-lifecycle-authority`.

`proposal report` checks the slug and `--source-sha` before it reads the checkout, so a missing proposal is never
reported as a dirty tree.

| Code | Mode | Meaning | Action |
| --- | --- | --- | --- |
| `SPEC_REPORT_ARGUMENT_INVALID` | `INPUT_ERROR` | `report`: the slug is not a proposal slug or `--source-sha` is not a full lowercase commit SHA; `[TARGET]` is `SLUG` or `--source-sha`. | Correct the argument. |
| `SPEC_REPORT_SOURCE_NOT_HEAD` | `INPUT_ERROR` | `report`: `--source-sha` is not the current commit of this checkout, nor of the proposal's `plan-<slug>` worktree (also when there is none). | Pass the current SHA or omit `--source-sha`. |
| `SPEC_REPORT_SOURCE_DIRTY` | `INTERACTION` | `report`: the source checkout has uncommitted changes, listed in `[TARGET]`; they may be the user's work. | Once the user has decided what happens to them and the checkout is clean, rerun. |
| `SPEC_REPORT_WRONG_CHECKOUT` | `INPUT_ERROR` | `report`: neither `plan-<slug>` with a proposal in review or accepted, nor the retained base with an accepted proposal. | Run it in the `plan-<slug>` worktree. |
| `SPEC_REPORT_SOURCE_INVALID` | `INPUT_ERROR` | `report`: a committed record (`[TARGET]`) is not a regular file, a PADR's ID differs from its file name, an envelope is not a mapping, the proposal declares another ID, or an effort is not `low`, `medium` or `high`. | Correct and commit the record. |
| `SPEC_PROPOSAL_NOT_FOUND` | `INPUT_ERROR` | `report`: the proposal is not in the source commit. | Pass the slug of a committed proposal. |
| `SPEC_PROPOSAL_APPROVAL_NOT_READY` | `INTERACTION` | The composed acceptance: Planning on `plan-<slug>` has unmet checks, problems, open questions or holds, needs decomposition, is not in review at `direction-handoff`, or `plan-<slug>` does not exist; or the moved target changes the reviewed proposal directory; `[DETAIL]` lists each condition and `[TARGET]` the proposal or branch. | After the user agrees, finish Planning there and rerun; for a changed proposal scope, merge the base into `plan-<slug>`, run `devkit rules fix` on the proposal, commit and rerun. |
| `SPEC_PROPOSAL_ACCEPT_COMMIT_REFUSED` | `INPUT_ERROR` | The composed acceptance: the commit gate refused the acceptance commit on `plan-<slug>` (`[TARGET]`); the writes were withdrawn and `[DETAIL]` carries the gate's output. | Run `uv run devkit rules check` there, fix and commit, then rerun. |
| `SPEC_PROPOSAL_APPROVAL_REPLY_INVALID` | `INPUT_ERROR` | The requested or confirmed mode is not `accept_only` or `accept_and_handoff`, `accept_and_handoff` has no `low`, `medium` or `high` effort, or a reply widens `accept_only`; `[TARGET]` is `--mode` and `--effort`, only `--effort` for a missing effort. | The caller corrects the mode or effort and reruns. |
| `SPEC_PROPOSAL_APPROVAL_STALE` | `INTERACTION` | Reviewed scope or exact acceptance delta changed, including a moved `HEAD` or changed staged entries or files before withdrawal. | Report what changed and the completed effects; after the user approves again, rerun for the remaining scope. |
| `SPEC_CONFIG_INVALID` | `INPUT_ERROR` | The composed acceptance: the retained base's integration policy cannot run it (`INTEGRATION_CONFIG_INVALID` in `[DETAIL]`). | Correct `.devkit/config.toml` of the base checkout. |

### 4.7 Policy-aware decision boundaries

The boundaries and their values are `CAP-DLV-project-policy#decision-boundaries-and-task-intent`; work inside the
approved scope follows `CAP-DLV-project-policy#autonomy-between-boundaries`. CLI acceptance binds the source and base
commits, configuration and setup. Owning `plan-accept=auto` authorizes checked acceptance and the
Planning merge regardless of Development's final-result policy. Source-only auto cannot grant authority, and
prospective revocation refuses execution. With handoff auto it returns an authorized continuation using the accepted
`dev_effort`, run only after Host final verification; with handoff ask it leaves the accepted proposal waiting for its
separate start decision. The CLI `mode` is `accept_only` or `accept_and_handoff`; `accept_only` never starts
Development even when both policies are auto, and cannot widen that requested scope. Handoff runs under Host-carried
authority for `ask` or base policy authority for `auto`. Eligibility, Git identity and partial-effect recovery apply
under either authority.
