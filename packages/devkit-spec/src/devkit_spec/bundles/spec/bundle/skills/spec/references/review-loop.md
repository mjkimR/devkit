# Review loop at `high` and lens fan-out

Sections 1-5 cover code review (`code-reviewer`), reconcile verification (`reconcile-reviewer`) and Planning criticism (`challenger`) at `activity-effort` `high`; section 6 (lens fan-out) applies to those roles at every effort. Neither changes a stage, check or gate.

## 1. Rounds

| Item | Rule |
| --- | --- |
| Round | A fresh reviewer instance, never a continued one. Round 1 reviews the whole change; each later round reviews every fix since the previous round and what it affects, given the earlier rounds' findings and its diff scope ([payload](../../spec-delegate/references/payload.md)). |
| Fixing | Fix every finding of the round together (waive a P2 or P3 only with a reason), then close the round: `reverify` for code, a new `reconcile-check` for reconcile, `reverify --from envelopes/challenger-NN.yaml` for Planning. A P1 you hold invalid stays open in that record with counter-evidence (tests or output). |
| Next round | Runs on the whole batch when any fix fails section 2 or a contested P1 stays open. |
| End | The round returns no finding, or every fix of the batch meets section 2. |
| Count | Each round's summary starts with `round <N>;` (round 1 is the initial review); a reconcile check closing an earlier one adds `closes reconcile-check-<NN>;`. Each kind counts separately. An unmarked round counts only when it precedes the first marked round and the segment's `worker` envelope records `activity_effort: high`; when counts disagree, the higher holds. A `reverify` is never a round; `devkit workflow return` does not reset the count. |

Round 1 is never replaced by a self-check. A finding whose `evidence` path is outside the round's diff is fixed with the batch and never counts as a recurrence.

### Reconcile finding closure

For reconcile closure at any effort, verify the whole reflection again and write a new `reconcile-check` at
`living-spec-draft`; `reverify --from` does not accept a reconcile-check. Name the earlier record in the summary
and repeat each earlier finding with its outcome. Keep any newly discovered finding open in the same check.
A required contract mismatch cannot be waived; fix it before closure. Preserve the effort's reviewer and round
rules above; the example's self-verification applies only when those rules permit it.

```bash
devkit workflow envelope new --unit <dir> --kind reconcile-check --stage living-spec-draft \
  --summary "round 1; closes reconcile-check-01; implementer rechecked the whole reflection after wording fixes" \
  --base <base-sha> --head <checked-sha> --findings-file - <<'YAML'
- issue: "The capability omits the documented empty result"
  evidence: "docs/capabilities/<area>/CAP-<AREA>-<slug>.md:42"
  failure_condition: "The reader follows the empty-result path"
  suggested_action: "Restate the existing empty-result contract"
  severity: P2
  resolution: resolved
- issue: "The example could also show a second optional arrangement"
  evidence: "docs/capabilities/<area>/CAP-<AREA>-<slug>.md:55"
  failure_condition: "The reader seeks another illustrative arrangement"
  suggested_action: "Add another non-normative example"
  severity: P3
  resolution: waived
  waiver: "The existing example covers the contract; a second arrangement is optional illustration."
YAML
```

## 2. Minor-fix self-verification

A batch MAY skip the next round only when every fix meets all four conditions:

| Condition | Code review | Reconcile | Planning |
| --- | --- | --- | --- |
| Location | Only the location the finding's `evidence` names | Only the document or entry the finding names | Only the proposal section the finding names |
| Nature | Typo, comment, formatting, in-scope rename, test-only addition, or a concrete `suggested_action` applied as written | Wording only, or a concrete `suggested_action` applied as written | Wording only, or a concrete `suggested_action` applied as written |
| Contract | No public API, schema, error code, CLI output or other package touched | The contract's meaning is unchanged | No decision changed |
| Evidence | Behavior fixes: a test reproducing the `failure_condition` passes (for a P1, it failed before the fix). Text-only: the diff is limited to the named location | The edited text and the actual diff agree | The edited text agrees with the finding |

If any condition is uncertain for any fix, run the next round for the whole batch. Record the reason and evidence in the record that closes the round. A recurring finding cannot be self-verified.

## 3. Severity

| Level | Code review | Reconcile | Planning |
| --- | --- | --- | --- |
| `P1` | Violates an acceptance criterion or contract; a correctness defect, data loss or a security issue | A missing target for a changed behavior or contract, or a reflection that contradicts the implementation or contract | The design fails, or conflicts with an accepted ADR or capability |
| `P2` | A defect with a workaround | An incomplete or imprecise reflection with no contradiction | A defect in how a decision is specified, with a workaround |
| `P3` | An improvement | An improvement | An improvement |

Every `review`, `reconcile-check` and `challenger` finding carries one level, at every effort. The reviewer sets it; the implementer never relabels it. Severity changes no check: stage exits count every open finding.

A reviewer marks a finding that repeats an earlier one by starting its `issue` with `recurs: <envelope> #<n>;` (the earlier file and the finding's 1-based position). Recurrence means the same failure condition survives an attempted fix or returns; a shared file or topic is not enough, and a defect the fix introduced is a new finding.

## 4. Bounded recovery

| Cause | Unit path (worker or Host) | Session |
| --- | --- | --- |
| The cap round, the third after the initial review, ends with a batch that fails section 2 | `problem` in the `worker` envelope naming the open findings | Report the open findings; do not integrate |
| The same P1 recurs after its fix | `problem` in the `worker` envelope | Report the recurrence; do not integrate |
| A contested P1 is still asserted after one more round with your counter-evidence | `problem` with the disagreement and evidence | The Host resolves it against the agreed contract |

- The Host owns recovery within the authorized goal, scope and constraints; recovery adds no user approval gate. Preserve the failed range, head, open findings and attempted remedies; never reset the count.
- Close a contested P1 only with evidence that its failure condition does not apply under the agreed contract. Changing an acceptance criterion or waiving an agreed constraint needs the user's decision.
- A Host-directed recovery gets one further fresh round outside the cap, named by its `resolution` envelope (for a Planning fold of answers, by the `answer` envelope). If it fails, choose another remedy or report a blocker. Never integrate while required findings remain open.
- Ask the user only for information the Host cannot obtain, a change to the agreed goal, scope or constraints, or a main boundary whose policy is `ask`.
- A Planning turn that folds answers into a reviewed proposal continues the same loop with a new batch; a new worker or session resets nothing.
- `Decision needed:` findings of a `challenger` stay out of the loop and go to `plan-accept`.

## 5. Planning at `high`

Compare two or more options and run `scout` before the first `challenger`, starting from `devkit docs refs <ID> --direction in` for each capability and ADR the proposal touches; the `challenger` input cites the list. Each round is a new `challenger-NN` envelope, closed after its fold as in [planning](planning.md) step 3.

## 6. Lens fan-out (every effort)

This section applies at every effort, not only `high`. A `code-reviewer` pass at `review-refine`, a `reconcile-reviewer` check at `living-spec-draft` or a `challenger` pass at Planning `spike` may run as concurrent read-only leaves of the same role, each assigned one lens. Apply the stage and effort policy first; a split changes only how one pass runs.

- Split on your own judgment, including how many leaves run at once: no size or scope threshold requires or forbids a split, and one whole-scope reviewer is always a valid pass. Keep one reviewer for a localized change; a split helps for a range crossing packages or capability areas, many reconcile target kinds, or a proposal spanning several architectural boundaries.
- Name for each lens the procedure items it owns; the lenses together own every item of the role's procedure. Choose lenses from the work under review, not from a size label. Start from these sets:

| Role | Lens: items it owns |
| --- | --- |
| `code-reviewer` | `contract`: `spec-review` Steps 1-2, tracing producer-to-consumer behavior against the acceptance criteria. `edge`: Step 3 (failures, safety, scope extensions, tests that could pass incorrectly), and Step 4 unless `drift` runs. `drift`: Step 4 (architecture, bundle, agent-output and responsibility-assessment drift), split out when package boundaries, projected assets or machine-readable output change. |
| `reconcile-reviewer` | `contracts`: procedure step 2 findings that compare changed behavior with capabilities, use cases, architecture and accepted ADRs (a contradicting reflection, a contradicted no-impact). `formal`: designs, domain models, operations, the glossary, entrypoints, links, reimplementability, planned markers and every target or waiver in `reconcile.md` (a missing target, a waived required mismatch). |
| `challenger` | `feasibility`: items 3-5 (failure conditions, contract conflicts including the exact clauses a `Replaces` draft or ADR supersession would change, unverifiable claims), tested against actual entrypoints, supported hosts and recovery paths. `necessity`: items 1, 2 and 6 (necessity against the project's guardrails, simpler alternatives, independent deliverability, choices the human has not made). |

- Brief every leaf by [payload](../../spec-delegate/references/payload.md) (Lens leaves) and dispatch the batch inside one snapshot pair by `spec-delegate` steps 2 and 4.
- Merge the returns: combine reports only when they describe the same violated contract, trigger and failure condition. Keep the highest severity a leaf assigned and every leaf's evidence, each item tagged `(lens: <name>)`.
- Keep distinct failure conditions as separate findings, also at one location. A lens that reports nothing cancels no finding. Keep conflicting evidence on the finding for the contested-P1 handling of section 4.
- Keep `recurs:` at the start of `issue` and `Decision needed:` at the start of `suggested_action`; put the lens tag only on `evidence`. A combined finding is in the round's scope when any of its evidence paths is in the round's diff.
- Record one `review`, `reconcile-check` or `challenger` envelope for the pass. List in its `assumptions` every lens with the items it owned, a lens without findings included:

  ```text
  lenses: contract = spec-review Steps 1-2; edge = Step 3; drift = Step 4 (0 findings)
  ```

- The split is one pass and one round: lens count never advances the `round <N>;` marker, a cap, recurrence or recovery. At `high`, a later round's fresh lens leaves together cover every fix of the batch and what it affects, as one fresh reviewer would. Close the pass as section 1 says: `reverify --from` for code and Planning, a new whole-reflection `reconcile-check` for reconcile.
- A leaf that fails, times out, returns nothing or whose termination cannot be confirmed, a changed `diff_scope`, or a failed batch snapshot comparison leaves the pass incomplete: record no subset of lenses as the pass. Then rerun the missing lens on the identical verified input, rerun the whole pass on a newly pinned range, or run one whole-scope reviewer; run them sequentially when concurrency is unavailable. Where independent review is required and none can run, hold as the effort policy requires.
