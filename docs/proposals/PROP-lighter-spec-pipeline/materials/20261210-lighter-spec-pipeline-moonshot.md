# Moonshot return and classification: lighter-spec-pipeline

The `moonshot` subagent received only the goal, the success outcomes, the hard invariants and the user's settled
decisions (qualitative light-path criterion; non-goals). It read no repository content. A second section classifies
the alternatives the Host relayed from two further brief-only designers.

## Return (condensed)

- **M1 Main design: "one ledger, two planes, one commit".** One compact change ledger per change on `main` (verdicts,
  reviewer identity, evidence hash); full per-run records on an off-branch ref (`refs/workflow/<id>` or Git notes);
  no per-stage commit on `main`; one squash commit at integration carrying code, docs, ledger and gate trailers.
  Assumes off-branch refs count as "in Git", gates can read a ledger plus refs, contract clauses are identifiable in
  a diff, nothing needs per-stage commits on `main`, and remotes push custom refs.
- **M2 Mechanical light-path router.** Parse the contract-doc diff into clause identities; exactly one contract and
  no new acceptance criterion routes to session automatically.
- **M3 Defaults-plus-deviations record schema.** A clean pass with no findings is one line.
- **B1 In-tree ledger only** (one file per change, about 80-150 lines, no off-branch refs).
- **B2 Commit trailers as records.** No record file; gate results as trailers on the integration commit.
- **B3 Compact at integration.** Keep per-run records on the branch; fold them into one ledger at integration,
  archive the branch tip, squash-merge.
- **B4 Periodic rollup** of old records into period summaries.
- **B5 Change trains.** Several small changes share one planning pass, review round and integration.
- **B6 Hash-referenced evidence** instead of quoted text.
- **B7 One-line answer records** for answers that change nothing.
- **B8 Reconciliation as a diff assertion** when the change already edits the contract document.
- **B9 Router report.** State why a change went to the full path ("2 contracts touched"), so over-routing is visible
  and a change can be split.
- **B10 Generated records.** Derive timestamps, file lists and diff stats on demand instead of storing them.

## Classification against the Planning design

| Item | Divergence | Class | Route |
| --- | --- | --- | --- |
| M1 | Records leave `main`; squash integration | Rule-forced: the constitution's Living Spec and Scope section keeps a completed spec in place as history; `CAP-DLV-delivery-workflows` Rule 18 requires stage commits; the next worker reads only committed records | Question q6 (follow-up proposal or keep the rule) |
| M2 | Deterministic router | Lacked context: depth is chosen at intake, before a diff exists, and a session leaves no marker a post-hoc check could key on; the retro proxy (evidence material) shows the criterion needs judgment about acceptance criteria the diff cannot show | Counted |
| M3 | Compact record schema | Lacked context: envelopes already carry only fields a role returns; a no-finding review is a few lines | Counted |
| B1 | One ledger file per Unit | Rule-forced: `sdd-spec-feature` `specify` exit checks (`file-exists(plan.md)`, `tasks-exists`, `not-skeleton`), `RULE-task-coverage` reads `tasks.md`, the constitution names three files | Question q6 |
| B2 | Trailers as records | Rule-forced as M1 | Question q6 |
| B3 | Compact at integration | Rule-forced as M1 | Question q6 |
| B4 | Periodic rollup | Rule-forced as M1 | Question q6 |
| B5 | Change trains | No better: a train breaks the one-delta criterion and runs the full path; one Unit with several tasks already amortizes | Counted |
| B6 | Hash references | No better: envelopes already cite paths and SHAs | Counted |
| B7 | One-line answers | Lacked context: answer envelopes exist only for recorded questions | Counted |
| B8 | Reconcile as diff assertion in the light path | Converges with the Planning design for A (review confirms the edit) | Not a divergence |
| B9 | Router report | Better, blocked by no rule | Planning decision: the session report names the changed rule ID and the depth reason |
| B10 | Generated records | Lacked context: the stored fields are judgments, not derivable data | Counted |

## Host-relayed alternatives (not counted above)

| Alternative | Repository check | Route |
| --- | --- | --- |
| D Diff-classified path | Retro proxy run: of 286 Units, 45 touched exactly one capability rule and 5 touched nothing else in the Living Spec; 17 changed no Living Spec file. A classifier at intake has no diff; `ARCH-04-2-delivery-policy` §1.3 is about effort, not depth, so A needs no reading of §1.3 at all | Its tier 1 is today's session; tier 2 is A. Adopt only the upward-only escalation (already the Host's authority) and the report line of B9; no classifier |
| C Single evolving UNIT.md | Same blockers as B1; parallel workers in one Unit would share one file, which the orchestration stance forbids for concurrent writers | Question q6 |
| Ephemeral records / ledger ref | Same blockers as M1; the user pushes `origin` manually, so a ref outside `main` is lost unless pushed separately | Question q6 |
| Contracts-as-tests, computed reconcile | Rule IDs (`<CAP ID>#<slug>`, `capability_rule_ids`), the `traceability_link` rule and trace parsing already exist; computing reconcile is a new direction across `devkit-docs` and `devkit-spec` | Question q6 (follow-up draft proposal with a shadow-run experiment) |

divergences 12, raised 5, adopted 1+pending
