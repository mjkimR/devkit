---
sources:
  CAP-DLV-delivery-workflows: 24df8421f884de1af1a703ff3cefd0bb1228eff1
  CAP-DLV-project-policy: 9c1376afd7ba1e0e48731c1b3dc36ab5699bc3e9
  CAP-DLV-workflow-envelopes: 4845dc511b192cae5386746433a5e724475f8075
  CAP-INT-mcp-services: 44f0843cee5cf6b14f2af083b7f233643e230310
  UC-drive-development-to-integration: 503fdd0d052eae1138347237dcb25bda1e41c3f3
title: Drive development to integration
---

# Drive development to integration

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

A change reaches completion when the project checks pass on the landed revision. Keep the branch results,
Git outcome and final verification separate so you can tell what still needs attention.

## 1. Follow the source workflow

On the activity branch, run `uv run devkit workflow next --unit <dir>` with the spec directory.
State the effort and why it fits. Write the spec, plan and task boundaries before implementation.
For a bugfix, characterize existing behavior and reproduce the failure before verifying the fix.

Confirm the cause of a defect with runtime evidence before writing the fix, or report what remains uncertain.
If the faulty state should never exist, repair what produces it instead of guarding against it. When that origin
lies outside the task's boundary, record a scope extension if an adjacent, permitted file is enough and the
characterized scope and contract stay the same. Return to `characterize` if the scope changes. Otherwise report
a problem to the Host. Revert every change made for a hypothesis that the evidence refutes. Search for the same
fault elsewhere, fix matches within the task's scope and report the others.

If the task list defines waves, assign disjoint writes, then check the combined tree before releasing dependents.
Only admitted test failures can cross a non-final wave boundary. The last wave needs a current `green` handoff.
Preserve unexpected edits and pause dependent work until the discrepancy is resolved.

## 2. Review and report

At `medium`, an independent reviewer checks the whole change. Fix and verify the findings, update the Living Spec
and resolve `reconcile.md`. A documented self-check can replace the initial reconciliation review only when
all affected contracts agree with the diff and no cross-component impact or interpretation remains open.
At `high`, use bounded independent review rounds. At `low`, self-review is usually enough,
but concurrent edits under emulated host controls still require independent code review.

At every effort, the reviewer verifies the reason for any loosened check, such as a raised limit or a skipped test,
and names the change in the review result. A reason that cannot be verified becomes a finding.

If reviewers divide the work by lens, every lens must finish on the same revision range for the review to count.
A `needs_input` result puts the review on hold. If the range changes, wait for all reviewers to stop and
restart the full review on the new range.

Sweep feedback when enabled and record the change report. The Host verifies the committed source with the branch
runtime, including tests, lint, types, rules and workflow holds. Resolve [open questions and problems](handle-delivery-problems-and-exceptions.md)
before integration. Session work uses a conversation or PR report in place of Unit records.

## 3. Authorize and land

Save the target SHA before the first merge. Follow [Integration](../areas/integration.md) to inspect the prepared
scope and obtain authority for the selected route. Check `landed_sha` and remaining cleanup.
If a PR is still waiting on checks, the change has yet to land.

## 4. Verify the resulting HEAD

1. Synchronize the landed dependencies. In fresh processes, synchronize assets and run `uv run devkit generated check`.
   Regenerate and commit stale tracked files.
2. Run the project's required checks on the resulting HEAD. Select affected tests against the saved premerge SHA.
   Keep full-suite fallbacks and required frontend checks.
3. Report the checked HEAD, commands and outcomes. If HEAD moved, inspect the added changes and refresh the checks.

In orchestrated work, workers run their assigned checks synchronously. The Host can check a combined batch once
after the selected merges and repairs. Where required E2E tests run independently, the Host can
[run them in isolation](execute-an-isolated-command.md) while other work continues. Keep every landed Unit
pending until the current HEAD has passed all required checks or the complete interval has an explicit empty
selection for that group. An earlier pass covers only its tested revision.

## Sources

- [UC-drive-development-to-integration](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-drive-development-to-integration.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/integration/CAP-INT-mcp-services.md)
