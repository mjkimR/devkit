---
id: PROP-parallel-review-fanout-target
title: Living Spec targets for parallel review and challenge rounds
proposal: PROP-parallel-review-fanout
status: draft
created_at: 2026-12-07
targets:
  - file: docs/capabilities/delivery/CAP-DLV-delivery-roles.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/architecture/ARCH-04-delivery-strategy.md
---

# Living Spec targets for `PROP-parallel-review-fanout`

These Backlog outlines identify the owner and a verification case for each change. Planning will turn them into rule drafts once it has tested lens selection, provenance and recovery.

| Living Spec owner | Sections and proposed change | Verification case |
| --- | --- | --- |
| `CAP-DLV-delivery-roles` | Extend the support-role payload and return contract. Assign each sibling one named lens of the same role, the same full committed range and shared review inputs. The orchestrator owns dispatch, one pre/post tree comparison after writers and leaves quiesce at the respective boundaries, and finding aggregation. Retain the roles' read-only Git authority. | On a cross-package CLI change one code lens follows a value through the producer and caller while another checks the failure path. A changed HEAD, unexpected edit or missing leaf prevents completion. |
| `CAP-DLV-delivery-workflows` | Clarify rule 15's independent pass and high-effort round. A pass can comprise one reviewer or several complementary lenses covering the round together. Preserve the medium reconcile exception, the low-effort independent code review for concurrent emulated-host edits, and the existing caps, stop conditions and closure forms. | Count a three-leaf review once. Keep a P1 visible alongside a passing lens. Verify the whole affected batch on the next required round and close a reconcile round with a whole-reflection check. |
| `CAP-DLV-proposal-planning` | Describe the challenger result available to Planning review before acceptance. Apply the feasibility and scope lenses after scout evidence has been assembled. Present one reconciled set of findings, keeping human decision findings visible at plan-accept. | Two challengers identify the same invalid supersession. The round contains one combined finding with both evidence sources. Check that the normal Planning fold can reference it. |
| `ARCH-04-delivery-strategy` | Clarify sibling dispatch within one activity and one round in the execution-mode and effort descriptions. Preserve the single orchestrator, depth-two limit and the ordering of wave verification, code review and Living Spec verification. | Trace one local-orchestrated invocation and one direct fallback. Check that every role returns to its caller and the next stage waits for its predecessor. |

## Design, domain and operations

- **Design.** The role payload, `spec-delegate` snapshot procedure and `review-loop.md` own the assignment, verification and merge procedure. Exercise the existing envelope fields and summary markers through a saved and reread merged round. Review `ADR-review-loop`'s fresh-reviewer wording in Planning and record a scoped successor decision if broadening a single pass requires it.
- **Domain.** A lens expresses a question within an existing role assignment. The Unit, stage, round and envelope keep their existing identities. Test that multiple leaves at one pinned range produce one logical round and that later findings reference its stable positions.
- **Operations.** The activity orchestrator holds an incomplete round, waits for leaf quiescence, verifies the tree and retries on an identified range. Use the existing Host recovery path if independent review cannot complete. Exercise timeout, mutation and stale-range recovery before accepting the guidance.

The implementation belongs in spec-bundle skill references, reviewer and worker contracts, and bundle procedure tests. The worked cases will establish whether guidance alone supports the shared snapshot and merged-record procedure. The envelope wire format, Git authority and workflow stage order remain the compatibility boundaries.
