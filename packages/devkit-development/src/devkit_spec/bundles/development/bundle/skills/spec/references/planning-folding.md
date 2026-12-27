# Planning: folding answers

Read before step 2 of [Planning](planning.md) folds answers into `proposal.md`, any Intent drafts in `target-docs.md` and applicable PADRs.

- For each answer covering later cases, even without a recorded question or PADR, put the complete Intent draft
     and destination in `target-docs.md` per step 3. Follow “Answer and keep the answer” in
     `.devkit/managed/development/context/settled-decisions.md`. Include the draft when returning for decomposition.
- After folding an answer, reverify the original challenger round with `devkit workflow envelope reverify --unit <proposal dir> --stage spike --summary "<judgment>" --from envelopes/challenger-NN.yaml --resolve <N>` for each still-open `Decision needed:` finding fully settled by the answer; leave partially settled or pending findings open.
- To add a PADR that step 2 admits, run `devkit spec proposal padr <slug> "<title>" --slug <decision-slug> --summary "<compact Y-statement, at most 300 characters>"` with a short decision slug; handoff keeps it in the ADR ID. Read the scaffold before writing its body.
- Withdraw a PADR the answers dropped by deleting its file in the fold commit (handoff promotes every PADR left in `decisions/`); name it and the reason in the proposal's Planning decisions and remove references to it.
