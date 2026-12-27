# Planning

Use the assigned `plan-<slug>` worktree toward `plan-accept`. Never merge or emulate a command.
A missing document ID or CLI feature is a problem for the Host to refresh the branch, except a dependency still in Planning (step 3).

At the start of each turn, as runner (`direct` Host or `planning-worker`), read project Steering in full before framing options
by `.devkit/managed/development/context/project-steering.md`.

## Evidence recheck

- On the first turn and after the Host refreshes the branch from the base, recheck the bundle's head-pinned evidence before the first Planning decision or folding answers: counts, inventories, cited IDs and existence claims. Update facts for this HEAD. Make no claim about base commits absent here.
  - If the branch holds legacy `[planned: PROP-<slug>]` rules of this proposal in capability documents, move each into a rule draft in `target-docs.md` and restore those capability files to their content at the branch's merge base on the first turn after the refresh; the Host's payload names those files as explicit write scope beside the proposal directory for that turn, and `devkit spec worker inspect` runs with `--scope` naming both.
  - For each proposal the draft names as following it, or whose state its cost depends on, run `git branch -a --list 'dev-<slug>' '*/dev-<slug>'`: a base or HEAD read shows a handed-off proposal as `accepted` until its Development integrates. If a branch contains the corresponding spec, cite its revision and update the stale premise. If it is still `accepted` with no handoff evidence and the draft states no order, use a declared prerequisite or a user decision in force, else ask the user in the question round.

## Steps

1. On the first turn, set `status: reviewing` in `proposal.md` and commit.
   - If the proposal has no purpose, write it by [purpose](proposals-catalog.md#purpose). Ask the user only if two readings would lead to different designs.
   - If the proposal must be split (separate goals or task kinds) or has `needs_decompose: true`, return it: set `status: draft` and `needs_decompose: true`, keep what you learned in `materials/`, record any split decision per step 2, close remaining open questions with an `answer` envelope (`choice: null`, "Planning ended: returned to Backlog for decomposition"), skip to step 6 to finish the turn. The return changes no capability or invariant document; if the branch still holds legacy `[planned: PROP-<slug>]` rules, restore each capability file holding them to its merge-base content before that commit. A `size` value never triggers a return. The Host continues with the [Backlog return procedure](decomposition-return.md).
   - If splitting depends on an option the user has not chosen, ask the option first; apply the return above in the turn that folds an answer selecting a split. Existing `needs_decompose` checks still apply.
2. For any answers, record them first per [worker records](worker-records.md) §2, then fold per [folding answers](planning-folding.md) for Intent, `reverify` and PADRs.
   - If the user settles a `Decision needed:` finding that no worker question carried, write no `answer` envelope: fold the decision into the documents, name it in the summary of the `reverify` that resolves the finding and in the next `worker` summary.
   - New PADR: only for a decision meeting the `decision-writing` admission criteria (When to Write); keep local choices in the proposal's Planning decisions.
3. Assess design, domain and operations against the actual change. For each responsibility record affected IDs
   or a prospective canonical destination, changed statements, source identity, one statement owner, maintenance
   action and verification; give a bounded source-based reason when unaffected.
   - Back each unaffected-architecture claim, here or in `target-docs.md`, by searching `docs/system/architecture/` for the
     changed mechanism's terms and checking every normative line found, not only the one you cite.
   - Select only useful owner/detail links, with no fixed layer order or empty document requirement.
   - Before authoring, read the `design-writing`, `domain-writing` and `operations-writing` instructions; they own
     identity, relations, artifacts and entrypoint eligibility.
   - Write each rule of a capability or invariant document being added or revised as a rule draft
     (`capability-writing`, `invariant-writing`) under its owner in `target-docs.md`.
     Add a missing file with `devkit spec proposal new <slug> --with-target-docs` alone.
     For a revision use a different bold name and open with `Replaces **<current name>**.`
     List every Living Spec file the proposal changes in `target-docs.md` `targets`, including removals and non-rule changes.
     Change no file outside the proposal directory except a new follow-up draft proposal.
     Development writes delivered drafts into their owners.
   - Cite only IDs on this branch. Use `<document ID>#<slug>` for existing rules, including `[planned]` rules.
     Never cite numbers, which shift. For a draft use its owner and bold name
     ("`CAP-<AREA>-<slug>` the **Archive placement** draft"). Its ID resolves only after Development writes it.
   - If direction you cite exists only as a rule draft or a PADR on a `depends_on` proposal's own `plan-<slug>` branch, cite it in your rule drafts only, by that proposal's `PROP-<slug>` ID with a short description of the decision ("the rule-ID decision of `PROP-<slug>`"), not the PADR ID, until that proposal hands off; a branch refresh cannot bring it, so this is no problem for the Host. Its handoff rewrites `PROP-<slug>` to `SPEC-<slug>`.
   - Keep the current purpose. To change it, ask the user in step 4 with the old one, the new one and the reason.
   - Discover decisions by “Find what bears on the work” in `.devkit/managed/development/context/settled-decisions.md`.
     Where effort allows, use the `spec-delegate` early Scout brief before completing lookup.
     Before excluding an option by rule, use “Assess an alternative” there.
     Use “Carry a decision into a Unit” there for Acceptance Criteria. Recheck when folding answers.
   Review the proposal at the Planning `activity-effort` ([effort](effort.md); `high` rounds follow the [review loop](review-loop.md)).
   - At `medium` or `high` effort, spawn the `moonshot` subagent on your own judgment when the proposal's direction is open, and always when the user asks for it; continue your own Planning while it runs. A `low` turn runs questions only. If `moonshot` is missing or `unsupported` on the host, name that in the turn's `worker` summary; never write its designs or ideas yourself.
     - Follow `.devkit/managed/essential/moonshot.md` for one design call.
       Restate the proposal's goal and success outcomes in your own words.
       Give only hard invariants (secrets, destructive operations, published compatibility contracts) and the user's settled decisions and sizing as constraints without rationale.
       Withhold steering, decisions, capabilities, invariant documents, architecture, conventions and source code.
     - Before that turn's `challenger` pass, classify each divergence between each returned design or idea and the Planning design and route it:
       - rule-forced (an existing rule produced the difference), or better ([direction axes](direction-axes.md)) but blocked by a rule: a question in the step 4 round with the options keep the rule, a one-off exception stated in the review or final report, or an ADR revision candidate (a PADR with `supersedes` in this proposal, or a follow-up draft proposal);
       - better and blocked by no rule: a Planning decision in `proposal.md`, unless the tradeoff question below applies;
       - lacked context, or no better (it had the facts and no rule forced the choice): the moonshot material only. When a lacked-context divergence rests on a fact the Living Spec does not hold, record feedback in the turn's feedback sweep.
     - Save its return and the classification as one material, `materials/<YYYYMMDD>-<proposal-slug>-moonshot.md` (`-NN` appended for a repeat run), noting `isolation: brief only` when the host status is not `native`.
   - If two viable options that no rule forces or blocks, a `moonshot` divergence included, diverge so that the one cheaper now is worse on a direction axis with evidence: when the proposal's stated drivers or the user's settled decisions rank them, record a Planning decision naming the deciding driver or decision; otherwise ask the user in the step 4 round a question titled `Direction tradeoff: <subject>` with each option's immediate cost, later cost, reversibility and affected rules and one recommendation. Only the user answers it ([worker records](worker-records.md) §2).
   - If you compare options at `high`, or run without `moonshot` at `medium` or `high`, and a direction axis is at stake with evidence, include the minimal change and the target-structure option among your own compared options, labelled as yours, never as `moonshot` designs.
   - Record each `scout` or `challenger` return with `devkit workflow envelope new --unit <proposal dir> --kind scout|challenger --stage spike --findings-file -`; comparisons and evidence go into `materials/`, created with its first file (the scaffold writes no empty directory, and a worktree holds none).
   - After folding a `challenger` round, close it with `devkit workflow envelope reverify --unit <proposal dir> --stage spike --summary "<judgment>" --from envelopes/challenger-NN.yaml`: `--resolve <N>` per folded finding, `--waive "<N>=<reason>"` for a P2 or P3 not taken; leave `Decision needed:` findings open for `plan-accept` until an answer or the user's decision fully settles them as in step 2. A later reverify of the same round starts from its last reverify: pass only the findings that turn closes; a number naming a finding already closed is refused (`ENVELOPE_FINDING_CLOSED`).
   - Wait for every support role you start before relying on it; a failed role is a problem.
   - When the proposal drafts screens (a Screens section of `target-docs.md`, `ux-writing`), offer the optional `ux-reviewer` (`spec-ux-review`), each round recorded as `ux-review-NN.yaml` at `spike`; its open findings go into the `plan-accept` request beside the `challenger` and `scout` envelopes. Choose among open screen alternatives here, before implementation.
   - `devkit workflow next` may list `spike` as done before any review ran; only the recorded `scout`, `challenger` and `reverify` envelopes are Planning evidence.
4. Collect every question in one round for the Host to answer or ask the user ([worker records](worker-records.md) §1-§2), after all work that no answer affects.
5. Before the final work commit, at every effort, compare the finished proposal with its purpose and by "Check a change" in `.devkit/managed/development/context/settled-decisions.md`, and fix each departure. Update `dev_effort` in `proposal.md` if the design changed Development thoroughness. Run `devkit rules check <proposal dir>/proposal.md` and clear every `RULE-proposal-boundaries` report; name a path to be created by its nearest existing parent.
   - For a before/after outcome against the base (a timing or a count), name a baseline a development worker can produce in its worktree: the head with the change disabled, or a measurement Planning takes on the same machine and records in `materials/`. Otherwise state that the Host takes the base measurement: a worker never checks out another commit.
6. End the turn as the [planning run coverage](../../spec-feedback/references/sweep.md#planning-run-coverage) and [worker records](worker-records.md) §1 define: sweep the run, then write one `worker` envelope with `--stage`, `--effort`, `--head <last work commit>` and the questions via `--questions-file -`, committed with the turn's last changes.
   - Write a `feedback` envelope before the `worker` envelope on the first return, when the sweep records an observation or incomplete coverage, and when the latest `feedback` envelope is not PASS.
   - Otherwise a later enabled sweep with no observation writes none; record `--check "swept=PASS recorded=0"` on the `worker` envelope.
