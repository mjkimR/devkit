---
name: spec-review
description: Verify the diff, acceptance criteria and test results before declaring a task or feature complete.
---

# spec-review: Pre-Completion Verification Workflow

Use at the `review-refine` stage (all tasks checked) or before submitting a pull request. Review committed content
so the envelope's `--head` names it; state any included uncommitted changes in `assumptions`.

## Constraints

- Never weaken, delete or rewrite tests or acceptance criteria to make a check pass; record the limitation as a
  finding, and a needed contract change as a problem for the Host.
- At `activity-effort` medium and high the `code-reviewer` role runs this skill through `spec-delegate`; at low, the
  Developer does unless concurrent emulated-host leaf writes contributed. In that case commission an independent
  whole-spec `code-reviewer` over the actual range. Keep reconciliation under its own effort policy. Each finding carries `evidence`, a `failure_condition` and a `severity` of `P1`, `P2` or `P3` at every
  effort. Rounds and re-verification: the `spec` skill's `references/effort.md` and `references/review-loop.md`.
- A pass may run as concurrent lens leaves, each owning named Steps below; the orchestrator merges their returns into one
  envelope by the `spec` skill's `references/lens-fan-out.md`.
- Zero findings is a valid PASS.

## Steps

### Step 1: Diff

`git diff` against the base. Findings: unexplained boundary changes, implemented non-goals or unrequested features,
stray files and debug leftovers.

If a task's `_Boundary:` gained entries after the initial payload or the diff writes outside it, review the
extension by [scope extension](references/scope-extension.md).

### Step 2: Acceptance criteria and plan completeness

This Step applies to every review at `review-refine`, the `low`-effort self-review included. Its plan parts (2-4)
apply only to a Unit with `plan.md` and `tasks.md`; a `session` task reviews items 1 and 6 only.

1. Every `[AC-NN]` scenario in `spec.md`, edge and error cases included, is tested and passing; no non-goal is
   implemented. A bugfix has its Red and Green envelopes and keeps the regression test.
2. Before reading `## Wave handoffs`, list the commitments from `plan.md` and the checked tasks as written before
   implementation started: in a wave run, at the first wave's recorded starting HEAD; otherwise at the last commit
   before the first change outside the Unit directory.
   Commitments are the components and interfaces, storage and state, error and edge handling, migration or cleanup,
   the verification and test plan, and each checked task's deliverable. An edit to either file inside the range is a
   deviation to verify, not a new commitment.
3. Each commitment is delivered in the diff or covered by a reason recorded in `plan.md`, a wave handoff's item 2 or
   an envelope's `assumptions`. Apply the purpose test: a purpose is an `[AC-NN]`, a Living Spec contract or ADR, or
   a rationale sentence written in `plan.md`, `tasks.md` or the proposal, never the commitment's own aim. A change
   whose purpose is still met by other means is an in-intent implementation choice (section "Development runs on
   the agreed intent" of the `sdd-spec-feature` workflow), not an omission. Report an
   omission by quoting the purpose it leaves unmet; a deferral still carried at final review needs no quoted purpose.
   Grade it by section 3 of the `spec` skill's
   `references/review-loop.md`.
4. Read items 2, 4 and 5 of every `## Wave handoffs` attempt as claims to verify, never as evidence: each recorded
   deviation, deferral and remaining issue is resolved in the final state or disposed of by a record that section
   names.
5. If the problem statement in `spec.md` carries a `**Purpose.**` paragraph, compare the delivered result as a whole
   with it: would the people it names get the stated improvement? Report a result that meets every criterion and misses
   the purpose, graded by the same section.
6. If the change newly requires, forbids, allows or stops delivering something, compare the result as a whole with the
   human decision behind it by "Check a change" in `.devkit/managed/development/context/settled-decisions.md`. A plan or
   a rule text that agrees with the result does not settle it.
   Also run "Check a change" for rule-based exclusions even when behavior stays unchanged, including after fixes.

### Step 3: Checks

Run the repository's test policy on the reviewed content (e.g. `just test-affected`, keeping selector fallbacks and
named frontend checks), the linters, and `devkit rules check --staged` (staged) or
`devkit rules check --ci --base <ref>` (committed branch). A delegated reviewer reruns only missing or stale checks.

If the diff loosens a check (a raised limit, a new exclusion, a disabled or downgraded rule, a suppression, a removed,
skipped or weakened test), verify its reason against the code or contract. Name the change in the summary, or in the
report of a `session`, also when its reason holds. Report a loosening whose reason you cannot verify as a finding.

### Step 4: Drift

Compare the design/domain/operations impact assessment with the actual diff and source identity. Check affected
statements, sole ownership, detail/artifact destinations and regeneration against their actual source. Require a
bounded reason for each unaffected responsibility; invalidate affected evidence when its source changes.
Each persisted format, identity derivation, ordering and code the diff introduces needs a statement in its owner by
the fact-type table in `living-spec-writing`; a missing one is a finding.

Each requirement, API change or constraint the implementation revealed is a finding; one that changes the agreed
contract is a problem for the Host.

## Report

For a spec Unit, record all findings:

```bash
devkit workflow envelope review --unit <dir> --stage review-refine \
  --status completed --summary "<scenarios confirmed and by what>; <each loosened check and its reason, if any>" \
  --check tests="PASS <command and count>" --check lint="PASS devkit rules check --staged" \
  --base <ref> --head $(git rev-parse HEAD) --findings-file - <<'EOF'
- issue: "<what was found>"
  evidence: "path:line"
  failure_condition: "<under which input or state it fails>"
  suggested_action: "<recommended next step>"
  severity: "P2"
EOF
```

- Commit the authored review/reverify envelope with `devkit workflow envelope commit` by section 5 of the `spec` skill's `references/envelope.md`.
- For a pass, omit `--findings-file`. After fixes, compare each fix as Step 2 item 6 says and close the round with
  `devkit workflow envelope reverify --unit <dir> --stage review-refine --from latest --resolve <N|all> --waive <N>=<reason> --summary "<judgment>"`;
  `--summary` is required.
- A `session`-depth task gives the same content in the final response or PR body.
- Feedback after a passed review that changes the implementation returns to build/reverify; a direction change is a
  close.
- After `devkit workflow return`, the earlier review no longer passes `review-refine`: a `reverify` of it closes its
  findings only, and the stage needs a fresh independent review envelope of the fixed range.

## Completion

- [ ] The user has the verdict: PASS (no open findings), REVISE (findings) or `needs_input` (verification blocked).
- [ ] For a spec Unit with a PASS, `devkit workflow next --unit <dir>` no longer lists `envelope-review-passed` as
  unmet.
