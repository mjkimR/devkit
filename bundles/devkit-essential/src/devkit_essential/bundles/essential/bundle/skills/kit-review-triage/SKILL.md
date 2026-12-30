---
name: kit-review-triage
description: >-
  Reviews code or supplied findings, fixes verified P1 and P2 issues and trivial
  P3 ones, and suggests the other P3 improvements. Use only when the user
  explicitly invokes /kit-review-triage or $kit-review-triage.
---

# Review Triage

Run only when the user explicitly invokes this skill.
Keep reviewers and verifiers read-only. Apply fixes only within the authorized
workspace and task scope. If the user requests a report only, skip all edits
and automatic follow-up.

## Input

Use the named target (findings, diff, commit range, PR or files) and any
supplied intent, non-goals and trust boundaries.

- Use `round 1` for initial review and `re-review` for follow-up after fixes.
- In `round 1` only, if the conversation contains un-triaged findings and
  no new target is named, use those findings and skip step 2.
- Otherwise, review the named target or default to the working-tree diff
  under discussion. In `re-review`, always collect fresh evidence.
- If there are no findings and no change to review, say so and stop.

## Guardrails

Severity rubric:

- `P1` (Must-fix): real bug, regression, data loss, security or auth-boundary
  breach, or broken contract (including stated intent) reachable via a realistic caller or input.
  Require `file:line` and a concrete trigger path in this codebase, even for high-impact claims.
- `P2` (Should-fix): concrete correctness hazard or maintainability issue with
  a clear payoff and a low-complexity fix.
- If neither applies, grade optional `P3` only for a reachable use at `file:line`
  with code evidence of a local ambiguity or unnecessary step and a low-risk,
  behavior-preserving local fix. Beside seconds inputs, rename `timeout` to
  `timeout_ms` if only the call reveals its units. Passing the wrong units is
  `P1`. Drop a preference for `delay` alone.

Drop vs. simplify:

- Drop candidates outside these three grades, including:
  - Speculative edge cases relying on violated internal invariants, impossible
    states, or unrequested future scale.
  - Defensive guards on trusted internal paths, or wrappers, factories, flags,
    or abstractions for single-use code.
  - Style preferences, taste renames, reordering, or checks enforced by the
    repository's formatter or linter.
  - Issues where even the minimal fix's added complexity outweighs the
    practical risk.
- If the underlying issue qualifies at any grade but the proposed fix is
  over-engineered, keep the finding and simplify the recommendation to the
  minimal proportionate fix.

Zero findings is a valid result. Do not pad the report.

## Procedure

1. Frame the target, intent, non-goals and trust boundaries from the request
   and diff. Retain the reviewed state and finding identities for comparison.
   For an explicit `re-review`, recover the prior findings and pre-fix baseline
   from the conversation or named target.

2. Collect candidate findings.
   - If you orchestrate the task or the change spans multiple files or components,
     delegate to `reviewer` subagents.
     If `reviewer` is unavailable, report the missing role and review directly without substitution.
   - Otherwise, review the target directly. For all direct reviews, apply `## Guardrails`
     and the active round-mode rules.
     Use a host review command only if it accepts these instructions.
   - When delegating, use a fresh reviewer independent of the author.
     Pass each reviewer:
     - Absolute working directory, exact target, intent, non-goals, trust boundaries and round mode.
     - For parallel reviews, disjoint absolute file scopes within the target.
     - For `re-review`, the fix diff and prior findings in scope, including untouched items.
       Include failed checks and verification limits with each affected finding.
       Assign each prior identity to one reviewer whose scope covers its evidence.
     - The entire `## Guardrails` section verbatim.
     - These shared reviewer rules verbatim:
       - Edit nothing and ask the user nothing.
       - Format each qualifying finding as one compact entry:
         `[P1|P2|P3] <file:line>`, problem, concrete trigger path for correctness
         or code evidence for maintainability and optional improvements, and
         minimal proportionate fix.
     - Pass only the active round mode's rules verbatim:
       - If `round 1`: Review every change in scope and return all qualifying
         findings or `none`.
       - If `re-review`: Return one status per prior finding (`resolved` or
         `unresolved` with `file:line` evidence), including untouched open items.
         Keep failed or unverified fixes open until verification succeeds.
         Check the fix diff for regressions. Grade from evidence before filtering.
         Return only fix-introduced `[P1]` regressions or `none` alongside the
         statuses. Exclude new `P2` and `P3` and unrelated findings on untouched code.
     - Withhold your own hypotheses or expected verdict.
   - Collect every result, including `none`. On `re-review`, check the combined
     results for a status and evidence for every prior identity.

3. **Triage and re-process.** Verify claims and grades before reporting.
   Rewrite the findings yourself instead of forwarding raw reports.
   1. Deduplicate by root cause, retaining the evidence and each prior identity.
   2. Verify every candidate against the cited code and actual callers,
      including missing guards, broken contracts and prior fix claims.
      Reconstruct missing locations, triggers and evidence from the code.
      Verify directly by default. For multiple cross-file call chains, delegate
      to one fresh `reviewer` subagent as verifier. If unavailable, report the
      missing `reviewer` and verify directly without substitution.
      When delegating, pass the absolute working directory, target revision,
      absolute cited `file:line` paths, change intent and trust boundaries.
      Pass each numbered factual claim and its trigger, local use or prior fix.
      Strip all proposed grades (`P1`, `P2`, `P3`) and your verdict.
      Apply these rules directly and pass them verbatim to a delegated verifier:
      - Edit nothing and ask the user nothing. Inspect the cited lines, callers,
        types and invariants across the stated trust boundaries.
      - Confirm a defect only if the code matches and the trigger is reachable.
        Refute claims prevented by callers, types or invariants.
      - For a local improvement, check the cited use in context. Confirm a
        reachable ambiguity or unnecessary step with code evidence, or refute
        it if unsupported. Correct behavior alone cannot refute ambiguity.
      - For a prior fix, confirm resolution only if the issue is gone.
      - Return one line per claim with no grade:
        `<id>: confirmed | refuted — <file:line and evidence>`.
   3. Mark each prior finding `resolved` or `unresolved` with `file:line`
      evidence. Keep a refuted resolution of a prior defect open as `P1`.
   4. Independently grade every open candidate from all sources using Guardrails,
      regardless of incoming label. Apply drop vs. simplify and assign `P1`,
      `P2`, `P3` or `dropped`. Drop unsupported claims.
   5. After grading, in `re-review` keep only unresolved prior findings and
      fix-introduced `P1` regressions. Drop new `P2` and `P3` and unrelated
      findings on untouched code.
   - Done when each candidate has a final grade (`P1`, `P2` or `P3`), a
     one-line drop reason or a verified resolution, and each prior finding
     has a status with evidence.

4. For a report-only request, go to step 6. Otherwise, fix and verify.
   Record whether this pass found a verified `P1` before edits.
   - If no fixes qualify, go to step 6.
   - Fix confirmed `P1` and `P2` issues in that order, even when `P2` is the
     only grade present.
   - Then fix a confirmed `P3`, also when it is the only grade present, if the
     edit takes a few lines inside the target and alters no behavior, public
     name, contract, documented rule or test expectation. If a check fails
     because of it or nothing can verify it, revert it. Leave every other `P3`
     for the user.
   - Preserve unrelated edits. If a fix exceeds scope or the target does not
     match the local checkout, leave it open and explain the blocker.
   - If orchestrating, give each `implementer` the absolute working directory, verified
     findings, minimal fix, disjoint write scope and local checks. Serialize overlapping edits.
     Tell each writer to preserve unrelated edits and return changed paths, check results
     and blockers for each finding. If the role is missing, report the blocked fixes.
   - When working solo, apply the minimal fixes directly.
   - Check the resulting diff against each trigger or cited use and run relevant
     tests. Mark a fix resolved only with evidence. Keep failed or unverified
     fixes open with the check result or limitation.

5. Decide whether to repeat after verification.
   - If this pass found no `P1`, stop reviewing after the fixes and checks.
     A `P2` or `P3` alone never starts another round.
   - If round 1 found a verified `P1` and edits were made for a `P1` or `P2`,
     repeat steps 2–4 once in `re-review` mode. Pass all prior findings and the diff since
     round 1 through the scopes in step 2, even if checks passed or round 1 used supplied findings.
   - Stop after two rounds at most. An explicit `re-review` starts in the
     final round. If no `P1` or `P2` could be edited, report the
     open issues directly.

6. Report in chat using the Output format and the conversation's language.
   Write a report file only if requested, then stop.

## Output

Recheck suggestions against the final diff. Show each surviving `P3` once
across rounds and drop suggestions invalidated by fixes.
Count only surviving open findings, including zeros. Open with one status line:

- `Summary: P1: <n>, P2: <m>, P3: <k> — <verdict>`
- If `P1` is `0`, use `No further review round needed`.
- If `P1` is greater than `0`, use `Unresolved P1` and explain the stopping
  condition with evidence for the caller to decide.

Report applied changes, checks and limits separately from open findings.
List surviving findings under `P1 (Must-fix)`, `P2 (Should-fix)` then
`P3 (Optional)`. Omit empty sections. On re-review list each open prior identity as
`unresolved` with location evidence. Use `Trigger:` for `P1` and correctness
hazards, and `Evidence:` for maintainability and optional improvements.

```
- `<file:line>` — <concise problem>
  - Trigger: <concrete caller, input, or code path>
  - Minimal fix: <smallest proportionate change>
```

```
- `<file:line>` — <maintenance issue or optional improvement>
  - Evidence: <code evidence of maintenance payoff or reachable local impediment>
  - Minimal fix: <smallest proportionate change>
```

If no findings survive, state that right after the summary line.

Use the latest verified status for each identity. List reopened findings only
as unresolved. If any findings remain resolved, add a compact
`Resolved prior findings` section with one line per item and `file:line` fix evidence.

If triage dropped any candidates, end with one compact line grouping excluded
counts by reason (counting only `dropped` candidates, not `resolved` prior
findings; for example, `Filtered out: 3 unreachable/speculative cases, 2
over-engineered abstractions, 1 duplicate`) without repeating their details.
