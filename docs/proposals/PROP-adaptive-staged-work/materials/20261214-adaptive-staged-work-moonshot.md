# Moonshot return and divergence classification (Planning turn 1)

isolation: brief only (host status native; the brief carried the goal, success outcomes, hard invariants and the
user's settled decisions without rationale, and no repository paths, rules or code).

## Return (condensed)

- **Design A, "the tree is the handoff"**: staging is triggered by one test (a worker would need another worker's
  output before it can start). Stage 1 is a contract stage that lands interfaces as stubs and skipped contract tests;
  later stages fill them in. Every stage lands to the target as its own green batch with the full suite; no working
  branch, no lighter tier. The committed context file's in-flight section holds one compact block, overwritten at each
  landing and deleted at the end: goal, run base commit, stage list with the next stage, one to three durable open
  issues. Per stage: replan the remaining stages, plan in the scratchpad, run the batch, land green, then run a review
  subagent on the stage diff and fold findings into the next plan. A final cold reviewer receives only the goal, the
  context file and `git diff <base>..HEAD`, checks completeness against the goal (no stubs or skips left) and doubles as
  a resume test; fixes land as one more batch, then the pointer block is removed. Scratchpad: one free-form ignored
  directory per run, deleted by the Host after the final review lands; a stale one is discarded.
- **Variant B, walking skeleton**: stage 1 lands a thin working end-to-end path; later stages thicken segments.
- **Variant C, accumulating working branch** (evaluated, not recommended): lighter intermediate checks, one final full
  check; adds a second check tier, failures arrive at the end, recovery must know which branch.
- **Smaller ideas**: plan review before dispatch; one stage is at most one batch (split otherwise); durable-fact
  promotion test at each landing ("would a future unrelated task need this?"); success outcomes written as testable
  statements at decomposition and checked by the final review; a scratchpad without a pointer means the run never
  landed anything, so decomposition restarts from the goal.

## Divergences from the Planning design and their routing

| # | Divergence | Class | Routing |
| --- | --- | --- | --- |
| 1 | Single trigger test: a worker needs another worker's output | lacked context | Material only. A batch already sequences dependent tasks (`CAP-DLV-adaptive-development#shared-interface`, `references/delegation.md` partitioning), so dependency alone does not force a second batch. The Planning trigger is Host judgment with signals (later work depends on what earlier work settles; more writers or diff than one batch tier can integrate and review well). |
| 2 | Stage 1 lands interfaces as stubs plus skipped contract tests | no better | Material only. A domain-specific technique; kernel text stays domain-neutral (`CAP-DLV-adaptive-development#kernel-text-boundary`), and interfaces that outlive a task already go to planned capability rules or `status: planned` documents (`#interface-identity`). The Host may still order stages this way. |
| 3 | In-flight pointer block with run base commit, stage list and next stage, overwritten at each landing | same direction, better on the base commit | Planning decision D3: the In flight entry carries the run base commit (needed by the whole-run review) and the remaining stages, rewritten in place, removed when the run ends. |
| 4 | Per-stage review after landing | rule-forced, no better | Material only. The batch tier's reviewer pass already runs before landing (`#batch-check-tier`); a post-landing review adds a pass without new evidence. |
| 5 | Final cold reviewer over the diff from the run base, checking completeness against the goal and doubling as a resume test | better (meets the completeness outcome), blocked by no rule | Planning decision D4: the last batch's reviewer pass covers the diff from the sequence base against the decomposition's success outcomes, adding no extra pass or landing (the moonshot's post-landing timing is not better: it adds a landing). |
| 6 | Success outcomes written as testable statements at decomposition | better (completeness), blocked by no rule | Planning decision D4: the decomposition writes the run's success outcomes; the whole-run review checks each. |
| 7 | Scratchpad deleted by the Host after the final review | conflicts with precedent (`CAP-DLV-deep-research` and `CAP-DLV-pilot-debrief` delete no scratch automatically) | Question q2 of this turn. |
| 8 | Variant C accumulating branch | no better | Material only; agrees with Planning decision D1. |
| 9 | Variant B walking skeleton, plan review before dispatch, durable-fact promotion test | no better (Host technique) | Material only; the guidance leaves stage ordering and plan critique to Host judgment. |
| 10 | Scratchpad without pointer restarts decomposition | same direction | Covered by Planning decision D5 (recovery never depends on the scratchpad). |
