---
name: review-triage
description: >-
  Reviews code or supplied findings, fixes verified P1 and P2 issues, and
  suggests P3 improvements. Use only when the user explicitly invokes review-triage.
---

# Review Triage

Run only when the user explicitly invokes this skill.
Keep reviewers and verifiers read-only. Apply fixes only within the authorized
workspace and task scope. If the user requests a report only, skip all edits
and automatic follow-up.

## Input

Text after the invocation names the review target (existing review findings in
the conversation, or a diff, commit range, PR, or file set to review) and
optional context (change intent, non-goals, trust boundaries, or round mode).

- If un-triaged review findings are already in the conversation and no new
  review target is named, triage them directly and skip step 2.
- Otherwise, collect candidate findings on the named review target (defaulting
  to the working-tree diff under discussion), then triage them.
- If there are no findings and no change to review, state that there is nothing
  to review and stop.

Set the round mode: `round 1` for an initial review, or `re-review` for a
follow-up pass after fixes to an earlier round.

## Guardrails

Severity rubric:

- `P1` (Must-fix): real bug, regression, data loss, security or auth-boundary
  breach, or broken contract (including stated intent) reachable via a realistic caller or input.
  Requires `file:line` and a concrete trigger path in this codebase. High impact
  on an unrealistic, impossible, or unreachable scenario is not `P1`.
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

Zero findings is a valid result; do not pad output to show effort.

## Procedure

1. Frame the target, intent, non-goals and trust boundaries from the request
   and diff. Retain the reviewed state and finding identities for comparison.

2. **Collect candidate findings.** Skip only the initial collection for
   supplied un-triaged findings. Always collect on the follow-up pass.
   - If your session instructions designate you as an orchestrator or the
     change spans multiple files or components, delegate to `reviewer`
     subagents. Otherwise, review the target directly, applying `## Guardrails`
     and the active round-mode rules below (use a host review command only if
     it accepts those rules as custom instructions).
   - If the `reviewer` subagent is not available on the host, stop that
     delegation, tell the user the `reviewer` subagent is missing, and review
     the target directly; do not substitute another subagent type.
   - When delegating, use a fresh reviewer independent of the author.
     Pass each reviewer:
     - The absolute working directory, the exact review target (diff, commit
       range, PR, or file set), and—when running parallel reviewers—each
       reviewer's disjoint absolute file scope within that target.
     - Change intent, non-goals, trust boundaries, and round mode (with the
       prior findings list when in `re-review`).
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
         Check the fix diff for regressions. Grade from evidence before filtering.
         Return only fix-introduced `[P1]` regressions or `none` alongside the
         statuses. Exclude new `P2` and `P3` and unrelated findings on untouched code.
     - Withhold your own hypotheses or expected verdict.
   - Done when every review pass or reviewer returns its candidate list (or
     `none`, or `re-review` statuses).

3. **Triage and re-process.** Treat every candidate finding and proposed
   severity as an unverified claim, not final output. Rewrite the findings
   yourself rather than forwarding raw review reports.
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
     only grade present. Leave `P3` for the user.
   - Preserve unrelated edits. If a fix exceeds scope or the target does not
     match the local checkout, leave it open and explain the blocker.
   - If orchestrating, give each `implementer` the verified findings, minimal
     fix, disjoint write scope and local checks. Serialize overlapping edits.
     If the role is missing, report the blocked fixes.
   - When working solo, apply the minimal fixes directly.
   - Check the resulting diff against each trigger or cited use and run relevant
     tests. Mark a fix resolved only with evidence. Keep failed or unverified
     fixes open with the check result or limitation.

5. Decide whether to repeat after verification.
   - If this pass found no `P1`, stop reviewing after the fixes and checks.
     A `P2` alone never starts another round.
   - If round 1 found a verified `P1` and edits were made, repeat steps 2–4
     once in `re-review` mode. Pass all prior findings and the diff since
     round 1, even when the local checks passed. Collect fresh evidence
     even if round 1 used supplied findings.
   - Stop after two rounds at most. An explicit `re-review` starts in the
     final round. If no edits were possible, report the open issues directly.

6. Report in chat, in the conversation's language, then stop. Do not write
   the report to a file unless requested. Done when the report matches the
   Output contract.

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
