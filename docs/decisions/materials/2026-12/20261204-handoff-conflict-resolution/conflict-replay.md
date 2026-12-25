# Conflict replay of the milestone's manual base merges

Measured by Planning at `121a501ea` (base `main` `ffd2db51e`). Each manual "merge main into" commit of 2026-12-03 and
2026-12-04 was replayed with `git merge-tree --write-tree <parent1> <parent2>` (no checkout, no ref change). Three
further merges of `main` into `plan-*` branches (`99910a26b`, `2caf6bc3c`, `94e49b383`) replay with no conflict.

## Frequency

- 15 `dev-*` integrations landed on `main` between 2026-12-03 and 2026-12-04; 4 needed a manual base merge with
  conflicts: `ddd0dc4e6` (`dev-capability-rule-ids`), `8efdcf2cf` (`dev-contract-evidence-spec`), `e1631e2ba`
  (`dev-contract-evidence-platform`), `4beac93d7` (`dev-rule-status-lookup`). The feedback counts plan acceptances
  too ("at least five").
- 10 conflicted files in total: 9 under `docs/proposals/PROP-*/proposal.md`, 1 under `docs/decisions/`.
- Every base-side change to a sibling proposal traced to another proposal's handoff commit (for example
  `82e5d88a4 spec: hand off reconcile-rule-evidence to Development` changed `PROP-rule-status-lookup/proposal.md`).

## Three-way classification

For each conflicted file, each side was compared with the merge base after the same replacement on both texts:
`PROP-<slug>` becomes `SPEC-<slug>` when the committed tree of either merge parent declares `SPEC-<slug>` (an
`id: SPEC-<slug>` line under `specs/`), and `[SPEC-<slug>]` is written `` `SPEC-<slug>` ``. No alias or `PADR-` map
is used, and the working tree is not read. "id-only" means the side changed the file and the change disappears under
the replacement. The probe is `classify_replay.py` (`python3 -I classify_replay.py <repo> <merge>...`); it replaces IDs
anywhere in the text, a superset of the reference positions the command reads, so Development's replay with the real
reader is the binding check. An earlier crude run that mapped every `PROP-` and `PADR-` ID gave the same table.

| Merge | File | Task side | Base side |
| --- | --- | --- | --- |
| `4beac93d7` | `docs/decisions/2026-12/20261203-collected-rule-evidence.md` | id-only | id-only |
| `4beac93d7` | `docs/proposals/PROP-reconcile-rule-evidence/proposal.md` | id-only | deleted |
| `4beac93d7` | `docs/proposals/PROP-rule-status-lookup/proposal.md` | deleted | id-only |
| `e1631e2ba` | `docs/proposals/PROP-contract-evidence-docs/proposal.md` | id-only | deleted |
| `e1631e2ba` | `docs/proposals/PROP-contract-evidence-platform/proposal.md` | deleted | id-only |
| `e1631e2ba` | `docs/proposals/PROP-contract-evidence-spec/proposal.md` | id-only | deleted |
| `8efdcf2cf` | `docs/proposals/PROP-contract-evidence-docs/proposal.md` | id-only | deleted |
| `8efdcf2cf` | `docs/proposals/PROP-contract-evidence-platform/proposal.md` | id-only | content |
| `8efdcf2cf` | `docs/proposals/PROP-contract-evidence-spec/proposal.md` | deleted | id-only |
| `ddd0dc4e6` | `docs/proposals/PROP-planned-rule-markers/proposal.md` | id-only | content |

In every file at least one side's change is id-only. Two shapes matter for the classifier:

- **Crossing rewrites** (`4beac93d7`, the ADR): one line, each side rewrote a different sibling ID
  (`PROP-rule-status-lookup` to `SPEC-...` on the task side, `PROP-reconcile-rule-evidence` to `SPEC-...` on the
  base). Comparing the two sides with each other fails; neither side alone is current. Taking the base side and
  running `devkit rules fix` afterwards is correct.
- **ID rewrite against a real edit** (`ddd0dc4e6`, `8efdcf2cf` platform): the base added a dependency and sequencing
  prose at acceptance, the task side only rewrote an ID. Comparing the two sides fails; comparing the task side with
  the merge base shows it is id-only, so the base side wins and `devkit rules fix` reapplies the rewrite.

So the criterion is three-way: a side whose change against the merge base is only handed-off ID rewrites yields to
the other side (its content, or its deletion), and the ID repair runs afterwards. When neither side is id-only, the
conflict is real and stays with the Host.
