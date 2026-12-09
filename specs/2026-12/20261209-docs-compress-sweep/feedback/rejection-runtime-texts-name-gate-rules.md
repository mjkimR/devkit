---
id: FB-rejection-runtime-texts-name-gate-rules
title: Runtime advisory texts still send rejections to the sdd-proposal Gate rules
scope: repo
kind: change-request
category: docs-mismatch
target: packages/devkit-spec/src/devkit_spec/features/proposals/usecases/accept.py
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-rejection-runtime-texts-name-gate-rules] Runtime advisory texts still send rejections to the sdd-proposal Gate rules

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: the rejection procedure now lives in the `spec` skill's `references/proposal-rejection.md`;
  the `sdd-proposal` Gate rules keep a pointer. `SPEC_PROPOSAL_REJECTED_PENDING` names the new reference, but the
  texts in `proposals/usecases/accept.py` (accept refusal) and `proposals/usecases/backlog.py` (two Backlog advisories)
  still say "the rejection procedure (sdd-proposal Gate rules)".
- **Proposed Procedure**: name `references/proposal-rejection.md` in those texts and update the pinning test
  `test_backlog_guard.py` to assert the new location.
- **Expected Benefit**: one hop to the procedure; consistent advisory texts.
- **Cost & Risk**: text-only change in advisories and their tests.
- **Attempted**: not attempted; outside the granted write scope.

## Diagnostic Details

- **Reproduction**: `git grep -n "sdd-proposal Gate rules" packages/devkit-spec/src`.
- **Expected / Actual**: the reference path / the Gate rules pointer.
- **Versions**: branch `dev-docs-compress-sweep`.
- **Conditions**: the sweep's write scope admitted only the `hygiene.py` advisory text.
- **Workarounds Attempted**: the Gate rule pointer forwards the reader.
- **Related Assets**: `CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`.

## Evidence

```text
accept.py:131 "remove it with the rejection procedure (sdd-proposal Gate rules)"; backlog.py:70 and :81 the same.
```

## Disposition

Resolved by `SPEC-docs-sweep-follow-ups`. The accept refusal and both Backlog advisories name "the spec skill's
references/proposal-rejection.md"; `git grep "sdd-proposal Gate rules" packages/devkit-spec/src` prints nothing.
Verified by `test_backlog_guard.py`, which asserts the new reference, and `test_proposal_accept.py`.
