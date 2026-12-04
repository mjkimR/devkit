---
id: PROP-unmerged-proposal-rejection-target
title: Unmerged proposal rejection target blueprint
summary: "Plans the Living Spec, spec bundle and devkit-spec message changes that replace the merged status-only rejection with a base commit and an unmerged, discarded Planning branch."
status: draft
proposal: PROP-unmerged-proposal-rejection
created_at: 2026-12-03
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-authoring.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-acceptance.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md
  - file: docs/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/proposals/README.md
---

# [PROP-unmerged-proposal-rejection-target] Unmerged proposal rejection target blueprint

The future contract for `PROP-unmerged-proposal-rejection`; owner documents stay unchanged during Planning. The
decision is `PADR-discard-rejected-planning` (points 1-7 below cite it as "P<n>"). Line numbers are those of the
Planning base `460a097c5`.

## 1. Living Spec

| Document | Change | Source |
| --- | --- | --- |
| `CAP-DLV-proposal-planning` | Rule 9 renamed **Rejection discards the Planning branch** and rewritten to P1, P2 and P4: no worker runs; one Backlog commit on the base from the base checkout carries the ADR when lasting, kept research, open feedback, the prerequisite disposition, the draft's deletion and the decision sentence; then the pull request and remote branch are closed and `devkit worktree finish plan-<slug> --discard` runs; a draft without a Planning branch takes the same commit. The rule's last part keeps the tools' hold on a `rejected` proposal as the legacy case of P3 (never resumed, accepted or handed off; attach refuses it; `SPEC_PROPOSAL_REJECTED_PENDING` reports it until the same procedure removes it). The sentence on `choice: null` answers is dropped. Rule 9 also carries the remote-only branch, the blocked rejection (status committed on the unmerged branch only) and the branch-tip recovery point (PADR 1). Rule 13 (lines 133-141) gains the exception: the rejection procedure of rule 9 deletes the draft while `plan-<slug>` exists, because it discards that branch. Scope Excluded "archives" (line 54) unchanged. The feedback paragraph (line 208) says a rejection moves open feedback in its own commit and only a decomposition return keeps it in place until deletion. The `status` row (line 265): `rejected` is a legacy terminal value the procedure never writes. | P1-P4 |
| `CAP-DLV-proposal-authoring` | In-Scope "rejected-proposal hygiene warning" kept; the `SPEC_PROPOSAL_REJECTED_PENDING` row (line 121): a proposal with `status: rejected` is on the base (merged before this change or by mistake); `[FIX]` applies the rejection procedure of `CAP-DLV-proposal-planning` rule 9 (ADR when lasting, reason from the commit that set the status) and reverts what the merged Planning branch changed outside the proposal directory, planned rules included. The `check` row (line 122) names the rule 9 exception. | P1, P3, P5 |
| `CAP-DLV-proposal-acceptance` | `SPEC_PROPOSAL_ACCEPT_REFUSED` row (line 107): "a rejected one" becomes "a legacy rejected one"; no behavior change. | P3 |
| `CAP-DLV-delivery-workflows` | `collect-feedback` paragraph (lines 304-308): rejection starts no new agent and its commit carries the open feedback; drop "A rejected proposal may show an unmet collect-feedback check" and the "like a rejection's cleanup" comparison (a reclassified draft preserves open feedback in its deletion commit). `plan-accept` line 342: "or a rejected proposal" becomes "a rejected (legacy) proposal". Line 432 attach row unchanged. | P1, P3 |
| `CAP-DLV-workflow-envelopes` | Line 144: closing open questions with `choice: null` answers is how a return for decomposition ends a Planning; a rejection writes none (its records go with the branch). | P4 |
| `CAP-DOCS-document-model` | Line 106: "Proposal-local feedback also stays current while a rejected proposal awaits cleanup" becomes "while a proposal returned for decomposition awaits deletion". Rule 8 keeps proposal `rejected` terminal. | P3 |
| `CAP-HARN-agent-guidance` | Line 323: "Rejected/decomposition-return feedback stays with the proposal until deletion" becomes decomposition-return only; a rejection moves it in the rejection commit. Lines 458 and 467 (rejected prerequisite, retained rejected anchors) unchanged: legacy. | P1, P3 |
| `UC-plan-and-hand-off-a-proposal` | Extension 2d (line 103): Backlog changes are refused while the Planning branch exists, except a rejection (5a). Extension 5a rewritten to P1: the agent commits the rejection on the base (ADR when lasting, kept research, open feedback, prerequisite disposition, deletion, decision sentence) and discards the Planning branch unmerged; the use case ends. Minimal guarantee (line 170) unchanged in meaning. Scenario 7 Given keeps "rejected". Scenario 9 replaced by "A rejected proposal never reaches the base": Given a proposal in review that the user rejects; When the agent follows the rejection; Then one base commit deletes the draft and carries what is kept, `plan-<slug>` is discarded with `devkit worktree finish --discard`, and no `status: rejected` appears on the base. | P1, P2 |
| `docs/proposals/README.md` | Line 11: "Rejection: the Planning branch is discarded unmerged; a lasting rejection becomes an ADR, and the draft is deleted on the base." | P1 |
| Open proposals (`docs/proposals/PROP-*/proposal.md`) | Each proposal open on the Development base (eight at the Planning head: `PROP-capability-rule-ids`, `PROP-contract-evidence-docs`, `PROP-contract-evidence-platform`, `PROP-contract-evidence-spec`, `PROP-contract-test-marker`, `PROP-planned-rule-markers`, `PROP-reconcile-rule-evidence`, `PROP-rule-status-lookup`): the Lifecycle "On rejection" line is rewritten to the wording `templates/proposal.md` then emits; nothing else in those proposals changes (user, q1). | P1 |

Checked and unchanged: `CAP-DOCS-document-lookup` (proposal `rejected` stays terminal), `CAP-GOV-spec-rules` lines 478
and 504 (the hygiene module and milestone exclusion still apply to legacy proposals), `ARCH-04-1-ecosystem-boundaries`
line 83, `DOMAIN-feedback-lifecycle` line 82 (generic "rejected" destination), `UC-resolve-stale-activity-branches`
Scenario 10 (a `dev-` abandon, P7), the devkit-viewer roadmap filter (legacy status still excluded).

## 2. Spec bundle (`packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/`)

| File | Change |
| --- | --- |
| `workflows/sdd-proposal.md` | Gate rule "Rejection changes the status only" (line 114) replaced by "Rejection discards the Planning branch" with the P1 steps and P4 reason record; the `plan-accept` comment (lines 55-56) and the status table row (line 102: `rejected` is legacy, never written); the feedback paragraph (line 122): the rejection commit moves feedback per `feedback-retirement.md`. |
| `templates/proposal.md` | Status comment `draft \| reviewing \| accepted`; the On Rejection line names the procedure (Planning branch discarded unmerged, ADR when lasting). |
| `skills/spec/references/proposals-catalog.md` | Line 12: `rejected` is a legacy status; a rejection now deletes the draft on the base and discards the branch (`sdd-proposal` Gate rules). |
| `skills/spec/references/backlog.md.jinja` | Requests: the rejection procedure is the one draft deletion that proceeds while `SPEC_PROPOSAL_IN_PLANNING` holds; Prerequisite disposition unchanged. |
| `skills/spec/references/feedback-retirement.md` | Opening line: "rejection" instead of "rejected-proposal cleanup"; for a rejection, steps 1-2 read branch files with `git show <ref>:<path>` (local or fetched `plan-<slug>`), the branch copy wins over the base copy, and step 3 cites the rejection commit for branch-only documents. |
| `skills/spec/references/worker-records.md` | §2: "When a return to Backlog ends the Planning, close every open question ..."; a rejection closes none, its records go with the branch and the reason is in the rejection commit (P4). |
| `skills/spec-next/SKILL.md`, `skills/spec-next/references/next-work.md` | Line 19 and the `rejected` row (line 37): a legacy `rejected` proposal on the base gets the rejection procedure the `SPEC_PROPOSAL_REJECTED_PENDING` `[FIX]` names. next-work line 36 unchanged. |
| `playbooks/feedback-hygiene/SKILL.md` | Step 4 `SPEC_PROPOSAL_REJECTED_PENDING`: a legacy or mistakenly merged rejected proposal; once the user agrees apply the rejection procedure (ADR when lasting) with the reason from the status commit, reverting what the merged Planning branch changed outside the proposal directory. Completion condition unchanged. |

Unchanged on purpose: `depth-and-close.md` (P7), `milestone-completion.md` (legacy rejected members), the
`planning-worker` contract's denied `rejected` write, `rules/proposal_boundaries/guide.md`, `spec-feedback`.

## 3. devkit-spec code (`packages/devkit-spec/src/devkit_spec/`)

Text and tests only; no behavior, no new code, no new feature edge (no `.devkit/architecture.toml` change).

| Module | Change |
| --- | --- |
| `base/errors.py` | `ProposalRejectedPendingWarning` docstring: a legacy or mistakenly merged rejected proposal. |
| `features/governance/usecases/hygiene.py` | Module docstring and the warning's message and `[FIX]`: the rejection procedure (ADR when lasting from the status commit's reason, feedback retirement, prerequisite disposition, revert of the merged Planning changes outside the proposal directory, deletion in one base commit), code `SPEC_PROPOSAL_REJECTED_PENDING` unchanged. |
| `features/proposals/usecases/accept.py` | Refusal fix: "A rejected proposal is never accepted; remove it with the rejection procedure". |
| `features/delivery/usecases/attach.py` | Docstring and reason: "never resumed; remove it with the rejection procedure". |
| `features/proposals/usecases/backlog.py` | `SPEC_PROPOSAL_IN_PLANNING` fix (line 79): "Leave it to its Planning or Development; a rejection discards the Planning branch (sdd-proposal Gate rules)". |
| `features/proposals/usecases/scaffold.py` | Supersede fix (line 188): a rejected one is removed with the rejection procedure; scaffolded status comment (line 332) and On rejection line (lines 367-368) as in the template. |

`features/scope/services/collection.py` and `observation.py` keep `rejected` as a terminal status (legacy).
