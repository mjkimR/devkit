---
id: PLAN-unmerged-proposal-rejection
spec: SPEC-unmerged-proposal-rejection
---

# Technical Plan: `SPEC-unmerged-proposal-rejection` Reject a proposal without merging its Planning branch

## 1. Constitution & Invariant Review

None. The design follows `ADR-discard-rejected-planning` as accepted; no architecture MUST changes. No new feature
edge, module or dependency: the code changes are docstrings, message and `[FIX]` text only, so
`ARCH-05-2-components` and `.devkit/architecture.toml` are untouched. `ARCH-08-1-agent-output` and
`CAP-ADV-agent-advisory-protocol` hold: every code (`SPEC_PROPOSAL_REJECTED_PENDING`, `SPEC_PROPOSAL_ACCEPT_REFUSED`,
`SPEC_PROPOSAL_IN_PLANNING`, `SPEC_PROPOSAL_NOT_APPROVED`) and exit code stays as it is; agents branch on codes, not on
the reworded text.

## 2. Architecture Overview & Impact

- Target Area: capabilities/delivery/
- Target Docs Blueprint: `PROP-unmerged-proposal-rejection-target` (Living Spec targets for this plan and reconcile.md)

| Component | Change | AC |
| --- | --- | --- |
| `base/errors.py` | `ProposalRejectedPendingWarning` docstring: a legacy or mistakenly merged rejected proposal. | AC-04 |
| `features/governance/usecases/hygiene.py` | Module docstring; the warning's message `<path> is rejected and still in the base` and its `[FIX]`: rejection commit lookup, the rejection procedure of the `sdd-proposal` Gate rules (`CAP-DLV-proposal-planning` rule 9, named by the bundle's own workflow because a consumer has no devkit document; ADR when lasting, feedback retirement, prerequisite disposition, deletion in one base commit) and the revert of the merged Planning changes outside the proposal directory. | AC-04 |
| `features/proposals/usecases/accept.py` | Rejected refusal fix: never accepted; remove it with the rejection procedure. | AC-05 |
| `features/delivery/usecases/attach.py` | Docstring and reason: never resumed; remove it with the rejection procedure. | AC-05 |
| `features/proposals/usecases/backlog.py` | `SPEC_PROPOSAL_IN_PLANNING` fix: a rejection discards the Planning branch (`sdd-proposal` Gate rules). | AC-06 |
| `features/proposals/usecases/scaffold.py` | Supersede fix; status comment `draft \| reviewing \| accepted`; the On rejection line. | AC-06, AC-07 |
| Spec bundle (`bundles/spec/bundle/`) | `workflows/sdd-proposal.md`, `templates/proposal.md`, `spec` references `proposals-catalog.md`, `backlog.md.jinja`, `feedback-retirement.md`, `worker-records.md`; `spec-next` `SKILL.md`; `playbooks/feedback-hygiene/SKILL.md`, per section 2 of the blueprint. | AC-03, AC-07 |
| Living Spec | The eight documents of blueprint section 1 and `docs/proposals/README.md`. | AC-01, AC-02 |
| Open proposals | The Lifecycle "On rejection" line of each `docs/proposals/PROP-*/proposal.md` present on the base. | AC-08 |

The scaffolded "On rejection" line (one source, `scaffold.py`, copied into each open proposal with its slug):

```text
- On rejection: no worker runs and status: rejected is never written on the base. One base commit deletes this
  proposal and keeps what is still useful (the rejection ADR when the rejection is lasting, research, open feedback,
  the prerequisite disposition), with the user's decision and reason as a decision sentence in its message (no quote);
  then devkit worktree finish plan-<slug> --discard deletes the Planning branch unmerged.
```

Choice: the rule 9 rename moves its contract slug; the four `contract` markers that cited the old slug in
`test_workflows.py`, `test_attach.py` and `test_hygiene.py` move to the new slug, because the marker plugin fails
collection on an unresolved rule (reason: the rule kept its number and meaning for the legacy refusals).

Design, domain and operations: unaffected. No `DESIGN-`, `DOMAIN-` or `OPS-` document describes the rejection
procedure; `DOMAIN-feedback-lifecycle` names "rejected" only as a generic destination state (source: the blueprint's
"Checked and unchanged" list, re-read at this base).

### Planned Boundaries:
- `docs/capabilities/delivery/`
- `docs/usecases/delivery/`
- `packages/devkit-spec/src/devkit_spec/`
- `packages/devkit-spec/tests/`
- `docs/capabilities/documents/CAP-DOCS-document-model.md`
- `docs/capabilities/harness/CAP-HARN-agent-guidance.md`
- `docs/proposals/`

### Excluded Boundaries:
- `docs/decisions/`
- `docs/materials/`
- `specs/`

## 5. Error Handling & Edge Cases

- Legacy `rejected` proposals keep every refusal and the hygiene warning; only the text changes, so a repository that
  holds one keeps the same exit codes and codes.
- A proposal merged to the base after this Development base keeps its old "On rejection" line; the integrator aligns
  it (spec Assumption 1).

## 6. Verification & Test Plan

- AC-04: `uv run pytest packages/devkit-spec/tests/integration/features/governance/test_hygiene.py` (message and fix
  asserted).
- AC-05: `uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_proposal_accept.py
  packages/devkit-spec/tests/integration/features/delivery/test_attach.py`.
- AC-06, AC-07: `uv run pytest packages/devkit-spec/tests/integration/features/proposals/test_backlog_guard.py
  packages/devkit-spec/tests/integration/features/proposals/test_proposal_scaffold.py`.
- AC-03: `uv run pytest packages/devkit-spec/tests/integration/bundles/spec/test_workflows.py`.
- AC-01, AC-02, AC-08: `uv run devkit rules check --ci --base bd4a544f6`, `git diff bd4a544f6 -- docs/proposals/`
  and review of the documents against the blueprint.
- Gates: lint, type checks, `just test-affected --base bd4a544f6` (full fallback kept), `devkit sync --check`,
  `git diff --check`.
