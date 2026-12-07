# Planning options for PROP-decouple-planned-rule-markers

Planning head: the first Planning commit on `plan-decouple-planned-rule-markers` (base 6862c59bb). Facts below are
read on that head; scout inventories are in historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-01.yaml` and historical Git `4cd1d314181b9f6827f165cbe196ee51d827a100:docs/proposals/PROP-decouple-planned-rule-markers/envelopes/scout-02.yaml`.

## O1. Where a proposal's direction lives during Planning

| Option | What Planning writes | Parallel Planning on one capability | Rejection | Abandoned accepted proposal | Milestone exit fit |
| --- | --- | --- | --- | --- | --- |
| A. Keep placement, bare marker: Planning writes `[planned]` rules in owner capability files on `plan-<slug>` | proposal dir + capability files | Serialized: the files are `current` scope evidence and merges conflict | Must stay unmerged (a merge lands rejected direction) | Bare markers no longer name the work; the close commit must find them by name | Keeps the `planned-rules` worker scope and the unmerged rule the exit retires |
| B. (selected) Planning writes the proposal's new and replacing rules as rule drafts in `target-docs.md`; capability files stay untouched until Development | proposal dir only | Parallel: no shared file changes; the active-work overlay shows the proposal on the documents its `targets` name | A Planning branch holds nothing outside the proposal dir, so no merge can land rejected direction | Nothing to clean in capability files | Retires the derived scope and the PROP-to-SPEC marker rewrite |
| C. Planning drafts in `target-docs.md`; handoff writes them as bare `[planned]` rules on `dev-<slug>` | proposal dir; handoff edits capability files | Parallel Planning; Development branches conflict on capability files | As B | The close must remove untraceable bare markers | Adds a new handoff write path |

B returns the proposal's rule direction to the blueprint (`ADR-planned-direction-placement` options table, option
"Development after handoff" for writing, without its objection: the base still shows accepted direction, through the
active-work overlay of `SPEC-active-work-cli-overlay` and the accepted proposal's `target-docs.md`). Bare `[planned]`
rules on the base then come only from Doc-first authoring (session depth, or a spec that defers part of its scope),
which needs no work ID.

## O2. `devkit spec proposal settle-conflicts`

The command settles merge conflicts whose only change on one side is a handoff rewrite of a handed-off `PROP-<slug>`
to `SPEC-<slug>` (`CAP-DLV-proposal-handoff` rules 3-5). Handoff rewrites every live reference to the proposal,
including sibling drafts' `depends_on` and citations on their `plan-` branches (`CAP-DLV-proposal-handoff` 4.3), not
only planned markers. Its origin, `SPEC-handoff-conflict-resolution`, counted 4 of 15 integrations of a nine-proposal
milestone stopping on `docs/proposals/PROP-*/proposal.md` modify/delete and one-line ID conflicts, none on a planned
marker (planned markers did not exist yet).

| Option | Effect | Cost |
| --- | --- | --- |
| K. (decided, q2 a) Keep the command; drop only planned-marker wording | Sibling `depends_on`/citation rewrite conflicts stay mechanical | None beyond text |
| R. Retire the command | The 4-in-15 manual merges return for every multi-proposal milestone (this milestone has a `depends_on` chain of four) | Regression; the milestone exit wording must change anyway or the regression is accepted |
| S. Retire it by stopping handoff's sibling rewrite and resolving `PROP-<slug>` to `SPEC-<slug>` implicitly | Removes the conflict source | A new resolution rule in devkit-docs that knows the PROP/SPEC handoff mapping (workflow knowledge in the workflow-neutral layer) and a change to `RULE-document-reference`; outside this proposal's question |

## O3. Rejection procedure (`ADR-discard-rejected-planning`)

Under O1-B a Planning branch changes only its proposal directory (and any new follow-up draft). The procedure's
steps (lasting-rejection ADR, research copy, feedback retirement, prerequisite disposition, deletion, decision
sentence, then closing the PR, the remote branch and `devkit worktree finish --discard`) preserve content and
dispose of edges; only clause 6 and the legacy-revert clause mention planned rules.

| Option | Effect | Cost |
| --- | --- | --- |
| D. (decided, q3 a) Keep the unmerged discard; drop the planned-rule clauses | One base commit, no pending state; nothing to implement | Branch-only records still need `git show` reads |
| M. Merge `plan-<slug>`, then delete the proposal on the base | Files are read from the working tree; the branch tip stays in history | Two commits; rejected records enter base history; a pending-cleanup window reappears if the second commit is skipped; implemented code and guidance change again |
| L. Return to the pre-ADR rule (merge with `status: rejected`, later hygiene cleanup) | Simplest write | Reintroduces the pending-cleanup state the ADR removed |

## O4. Where the `status: planned` + live `entrypoints:` signal is reported

| Option | Layer | Note |
| --- | --- | --- |
| H. (selected) The devkit-spec hygiene extension that replaces `spec-planned-rules` | consumer | Non-blocking, whole-workspace run; no devkit-docs change |
| E. `devkit docs evidence` / `show` notice | devkit-docs | Planned documents other than capabilities are outside evidence; `status` vocabulary belongs to `SPEC-living-spec-status-unification` |
| T. `RULE-code-entrypoints` warning | devkit-docs governance | Status-aware exemptions are `SPEC-living-spec-status-unification`'s; a second concern on one rule |

## O5. A legacy `[planned: <ID>]` after this proposal lands

| Option | Effect |
| --- | --- |
| G. (selected) Still a `planned` marker, flagged malformed; the hygiene extension reports `SPEC_PLANNED_MALFORMED` with a fix that drops the argument unless it names open work, whose `spec-sync` or close settles it | Other repositories keep reading the rule as not built; nothing blocks |
| V. A second valid form | Two ways to write one thing; the work ID would keep looking meaningful |
| X. Plain rule text (no marker) | A not-built rule silently reads as current behavior |
