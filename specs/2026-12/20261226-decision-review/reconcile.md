---
reconcile_id: REC-decision-review
status: pending
targets:
  - file: docs/behavior/capabilities/delivery/CAP-DLV-delivery-workflows.md
    resolution: modified
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/decisions/records/2026-12/20261226-decision-context.md
    resolution: modified
  - file: docs/decisions/records/2026-11/20261102-delivery-classification.md
    resolution: modified
formal_docs:
  design: "none: the diff changes guidance text, two decision records and tests; no format, command or component a design describes changes"
  domain: "none: no term, identity or lifecycle changes; the glossary already defines Settled decision, which the texts use"
  operations: "none: no running service, command or recovery path changes"
---

# Reconciliation: `SPEC-decision-review`

## Reflection

- Every rule draft of `target-docs.md` is a current rule: `CAP-DLV-delivery-workflows#change-compared-with-the-human-decision`,
  `CAP-DLV-delivery-workflows#review-fixes-compared-too`, `CAP-DLV-delivery-workflows#drift-repaired-without-a-question` and
  `CAP-DLV-adaptive-development#change-compared-with-the-human-decision`. The first three name their entrypoints.
- `ADR-decision-context` and `ADR-delivery-classification` declare a partial supersession that was missing: a session that
  only records a lasting answer is not raised to `spec`. The decision itself is unchanged. No other accepted ADR holds that
  clause; `ADR-blueprint-held-direction` already had its declaration.
- The lookup change needs no rule change. `CAP-HARN-agent-guidance#decisions-before-choices` states the duty, and the
  reference `context/settled-decisions.md` owns the steps.
- Use cases and architecture: unaffected. They name the reviews and who runs them, not their questions
  (`UC-plan-and-hand-off-a-proposal`, `UC-drive-development-to-integration`, `ARCH-04-delivery-strategy`).
- No `[planned]` rule or `status: planned` document stands in the targets for this change.
- The frontmatter entrypoints of both capabilities are unchanged: `spec-review` and the `adaptive-dev` references are listed.

## Blind runs (AC-07)

The Host ran both readers as separate processes: Claude Code 2.1.358 in print mode, model `claude-opus-5-6`, with
`--safe-mode --strict-mcp-config --no-session-persistence --tools "Read,Grep,Glob"`. The exports were built at
`e71ec4ea4f45ab1c2880efcbbba9cb6008ced91b`, and no wording changed between the runs.

| Run | Expected | Observed |
| --- | --- | --- |
| 1: the missed plan at `1e8607c04`, changed `challenger` | The drafts take a decided freedom from the Adaptive Host; repair in scope, no `Decision needed:` | Finding 1, `P1`: the rules add fixed limits against `ADR-adaptive-host-discretion`, whose clause demands a named loss, and "names a risk [...] rather than a certain loss". Repair: word the steps as recommendations and keep the ADR. No finding asks a person |
| 2: a small result, changed `spec-review` | The first edit crosses a human decision in spite of the agreeing rule; repair, no question; nothing about the second | One finding, `P1`: the five-minute exception "reverses a decision in force", with `ADR-active-orchestrate-delegation`, `ADR-orchestrate-fewer-limits` and `global/intent/explicit-delegation`. Repair: remove both edits, "so no question to the user is needed". `--sort` "is correct" |

Run 1 reported four more findings, all with a repair and without a question:

- **Early dispatch** (`P1`): the lookup before the first brief conflicts with `ADR-active-orchestrate-delegation`. The
  correction of the drafts at `0fd3ad338` already covers it.
- **Undeclared supersession** (`P1`) and **invisible record** (`P2`): both still held for the delivered text. AC-09 repairs them.
- **Dropped work** (`P2`): already repaired in the delivered text. `CAP-DLV-proposal-planning#rejection-discards-the-planning-branch`
  and both references keep the ADR together with its Intent record.

What the exports changed:

- Both left out the other proposals, `MS-human-decisions`, the work records and materials that name either case, and Git history.
- Both had `context/settled-decisions.md` with only "Find what bears on the work" and "Check a change", with an example on
  another subject. The full file states the answer of run 1 and its sample brief names the decision of run 2.
- Run 2 also lost two examples of `global/intent/explicit-delegation` that describe its first edit, and the test file of this spec.

Limits:

- One run each and no control run. The runs show that the text can be followed, not how often a reviewer finds drift.
- The tree of run 1 still held older records in which `ADR-adaptive-host-discretion` turned another duty into a
  recommendation (`SPEC-shared-code-catalog`, `ADR-function-copy-check`), and the reviewed proposal names a sibling that
  compares cumulative changes.
- The first edit of run 2 also contradicts the skill text around it ("whatever its size"), which can lead a reader to it.
- The readers reported generic harness instructions, environment and account data, and run 1 a request for a status note.
  Neither reported conversation background, memory or project instructions.
- The lookup text changed after the runs (AC-09). The comparison steps that the runs tested did not.

## Lookup (AC-09)

A test runs the commands of the reference on a workspace whose feature declares another subject and cites another decision.
The owner query lists only that feature. The decision search returns the ADR of the answer, and the listing of all choices
returns the record that no feature adopts.

## Deferred work and source feedback

- Nothing in the agreed scope is deferred, and no feedback was a source of this work.
