---
id: PLAN-human-decision-authority
spec: SPEC-human-decision-authority
---

# Technical plan for `SPEC-human-decision-authority`

## 1. Constitution & Invariant Review

No conflicts. At `060c586440e422fa716b966292f697db568c2376` the premises still hold.
`CAP-DOCS-document-model#steering-documents` describes background. A reference from
background can locate an explicit decision without creating a second owner.
`PROP-invariant-documents` supplies a transfer exercise only. `ADR-human-decision-authority`
covers the choice. Development uses medium effort because the authoring contract changes.

## 2. Architecture Overview & Impact

Give authors one short set of criteria in the docs bundle's `living-spec-writing` instruction.
For US-1, distinguish a controlling clause from a consequence and carry each basis on transfer
(AC-02, AC-06). For US-2, compare package and project grants, cumulative effects and the duration
of any departure (AC-01, AC-03 through AC-05). Use the existing link when clear to avoid a
duplicate register. Reconcile the nine rules in the target blueprint with
`CAP-DOCS-documentation-ownership` and repair the accepted decision's traces.

Searching architecture for Steering, authority, delegation of choices and gate policy found
no change to mission citations, bundle ownership, execution roles, recovery, publication
or evidence. `ARCH-04-2-delivery-policy` separates gate policy from human consent.
The instruction adds no dependencies or executable mechanism.

| Responsibility | Source and check |
| --- | --- |
| Design | Compare the instruction with `CAP-DOCS-document-model`. No discovery or format changes, so `DESIGN-proposal-handoff` keeps its pickup evidence. |
| Domain | Compare the examples with `CAP-DLV-adaptive-development`. No lifecycle or identity change in `DOMAIN-delivery-relationships`. |
| Operations | Check that inferring an end grants no repair rights. `CAP-DOCS-documentation-ownership#operational-authority` keeps action owners intact. |

## 6. Verification & Test Plan

Use the owner-link comparison recorded in `MAT-authority-cases` as the baseline.
Apply the delivered guidance to the six scenarios and compare the author's answers with
an independent reader's. The measure is whether each reading distinguishes the protected
choice and the inference under both owners while allowing independent work. This is review
evidence. Matching prose fragments would not test those judgments.

Check the delivered copy with `uv run devkit sync --check` and the existing docs bundle
integration tests. Run `uv run devkit rules check`, `just lint-check`, `just check` and
`just test-affected --base 21cc0853ff34be869074d91f9ae23621a1ee2b6d`, including any
relevant selected E2E. Compare each restatement and trace with the instruction at reconciliation.

## Implementation notes

The existing 12,288-byte instruction budget required tightening the surrounding guidance.
Kept the routing table, retirement, reference and glossary contracts and checked the result
with all 61 docs bundle integration tests. The delivered file measures 12,017 bytes.

The first reader followed the owner link for pause and return. A matching owning task
can resume a pause after checking its evidence, a conflicting checkpoint blocks it and a
published return requires fresh pickup. The trial adds publication before work and qualifies
the checkpoint check if one survives. With either owner, a validated successor leaves no
room for another open owner. Without decisive evidence, refer the dispute and preserve the
records. Neither the inference nor a passing model permits repair or removing confirmation.

The package can choose 20 MiB within 30 MiB, but 40 MiB exceeds its grant. A local preference
cannot justify a subscription. Retain the free option while referring payment, renewal and
cancellation to the project owner. A capped, nonrenewing exception expires with one recovery.
Only explicit lasting authority can change later defaults or remove the direct option after
two delegations. Independent reversible work can continue in all cases.
