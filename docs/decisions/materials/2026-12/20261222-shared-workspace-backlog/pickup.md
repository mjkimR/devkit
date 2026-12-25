# Pickup evidence and alternatives

Planning checked the draft against `3bcc2fde0aa21d02a93d190cf55fa5613aacefcd`.
The two scout records identify inbound readers and their coverage limits. The following
source observations supplement their document searches.

| Question | Evidence at the base | Consequence |
| --- | --- | --- |
| Does no binding mean neutral? | `packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py:623` permits an unbound proposal. `CAP-DLV-proposal-planning#approval-is-explicit-and-recorded` retains legacy forms. | Require a positive pair and a clean history before pickup. |
| Does a spec path imply an unfinished Unit? | `packages/devkit-spec/src/devkit_spec/features/scope/services/active_work.py:14` reads non-completed specs. Its sibling `blockers.py:110` checks completion. | Exclude returned history and invalid claims from actionable work. Preserve exact-path overlays. |
| Can history alone implement return? | `packages/devkit-docs/src/devkit_docs/features/documents/repositories/index.py:280` describes completed bundles. `services/dependencies.py:25` in the same feature treats only completed specs as terminal. | Exclude returned sources from the live graph and keep returned targets unsatisfied. Preserve open feedback. |
| Does the minimal header already pass? | `packages/devkit-docs/src/devkit_docs/features/governance/usecases/document_summary.py:6` and `packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/rules/spec_lifecycle/tests/test_rule.py:124` cover missing summary and reconcile. | Test checks and fixes on valid, damaged and contradictory examples. |
| Can a pointer replace In flight? | `packages/devkit-adaptive/src/devkit_adaptive/features/context/services/record.py:25` reads structure. `CAP-DLV-adaptive-development#unfinished-task-evidence` requires the task inline. | Keep inline facts and verify added links independently. |

## Planning worker comparison

| Option | Immediate cost | Later cost and reversibility |
| --- | --- | --- |
| Minimal change, classify in each entry guide and reuse the checkpoint for pickup | Fewer reader edits | Duplicates the discriminator and loses the old task when context rotates. A deleted source then needs manual reconstruction. |
| Shared document classification and per-transfer evidence, selected | Update readers, writers and validation together | One classification to maintain. A published transfer carries an evidence format, recoverable from the source commit. |
| Dedicated queue and claim registry | A new store, migration and readers | Duplicates repository ownership and introduces reconciliation after every edit. |

The fresh-checkout outcome rules out checkpoint-only evidence. The shared layout and
single-owner requirement favor the middle option. Keeping recovery facts inline avoids
a reader migration until extensions can recover from pointers. No external tracker,
independent workflow engine or changes to package selection are needed.

## Development checks

Exercise a real temporary repository with two clones preparing from one base. Publish
one pickup and lose its acknowledgment. Reject the competing publication, retry the
winner and compare the resulting IDs, evidence and file contents. Interrupt before
retirement and verify the prior owner remains recoverable. Repeat with a changed incoming
edge and an existing destination. Use fresh checkouts for checkpoint rotation, open
feedback, explicit return and completion, asset removal and restoration. Test both
installed approaches and an Adaptive-only installation. Label simulated decisions
separately from actual Git effects.
