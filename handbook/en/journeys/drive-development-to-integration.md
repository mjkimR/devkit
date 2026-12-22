---
sources:
  CAP-DLV-delivery-workflows: add4b30e63c2da9de4df0668b2708e8b7dd952ca
  CAP-DLV-project-policy: e0b778c37877dfb38c658fcb38676995fb698db2
  CAP-DLV-workflow-envelopes: 02b74f19afef4c57f968db5301b55d3fecbe6ea2
  CAP-INT-mcp-services: 4495a216b4144fc961d4ea878ca0d7c3808dd314
  UC-drive-development-to-integration: 2c259d0af89df462022bb26dfaf2d81c20135a28
title: Drive development to integration
---

# Drive development to integration

<!-- handbook:provenance -->
> Snapshot of devkit `v0.2.2` at source commit `334f10096f62`, generated 2026-12-22. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

A change reaches completion when the project checks pass on the landed revision. Keep the branch results,
Git outcome and final verification separate so you can tell what still needs attention.

## 1. Follow the source workflow

On the activity branch, run `uv run devkit workflow next --unit <dir>` with the spec directory.
State the effort and why it fits. Write the spec, plan and task boundaries before implementation.
For a bugfix, characterize existing behavior and reproduce the failure before verifying the fix.

If the task list defines waves, assign disjoint writes, then check the combined tree before releasing dependents.
Only admitted test failures can cross a non-final wave boundary. The last wave needs a current `green` handoff.
Preserve unexpected edits and pause dependent work until the discrepancy is resolved.

## 2. Review and report

At `medium`, an independent reviewer checks the whole change. Fix and verify the findings, update the Living Spec
and resolve `reconcile.md`. A documented self-check can replace the initial reconciliation review only when
all affected contracts agree with the diff and no cross-component impact or interpretation remains open.
At `high`, use bounded independent review rounds. At `low`, self-review is usually enough,
but concurrent edits under emulated host controls still require independent code review.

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

- [UC-drive-development-to-integration](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/usecases/delivery/UC-drive-development-to-integration.md)
- [CAP-DLV-delivery-workflows](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-delivery-workflows.md)
- [CAP-DLV-project-policy](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-project-policy.md)
- [CAP-DLV-workflow-envelopes](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/delivery/CAP-DLV-workflow-envelopes.md)
- [CAP-INT-mcp-services](https://github.com/mjkimR/devkit/blob/v0.2.2/docs/capabilities/integration/CAP-INT-mcp-services.md)
