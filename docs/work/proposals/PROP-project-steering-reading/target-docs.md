---
id: PROP-project-steering-reading-target
title: Target Living Spec Structure for PROP-project-steering-reading
status: draft
proposal: PROP-project-steering-reading
created_at: 2026-12-26
targets:
  - file: docs/system/architecture/ARCH-04-delivery-strategy.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/behavior/usecases/delivery/UC-drive-development-to-integration.md
  - file: docs/behavior/usecases/delivery/UC-advance-an-idea.md
  - file: docs/direction/intents/delivery/adaptive-delegation.md
  - file: docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md
  - file: docs/decisions/records/2026-12/20261226-decision-context.md
---

# [Blueprint] PROP-project-steering-reading

## 1. Capabilities

### `CAP-DOCS-document-model`

1. **Project Steering topics**: Authors MUST keep project-wide direction as short, ID-free
   Markdown topics directly in `docs/direction/steering/` at the project root, with no
   required header, section structure or declaration.
2. **Scoped values retained**: WHEN adding a project topic, authors MUST preserve the owners
   and scope of existing declared values under `CAP-DOCS-document-model#direction-placement`
   and `CAP-DOCS-document-model#direction-identity`.

Keep `CAP-DOCS-document-model#steering-documents` as the background contract. Explain in
the surrounding prose why package and area files remain local. Keep familiar terms and
the choice declaration syntax. Show a literal `Choice:` example inside a fenced block.
A goal can point to an Intent without adopting its scope. Governing priorities still need
`CAP-DOCS-documentation-ownership#steering-values`.

### `CAP-HARN-agent-guidance`

1. **SDD design reading**: WHEN proposal Planning starts or a direct specification or
   Development task opens or revisits a design choice, the person or agent responsible
   for direction MUST read project Steering in full before framing options.
2. **Project reading scope**: WHEN reading project Steering in full, the reader MUST cover
   every regular Markdown topic directly in the project directory, including undeclared
   prose, without selecting by summary, package or declared applicability.
3. **Reading reuse**: WHEN reusing a complete read in the same context, the reader MUST
   check the current inventory and contents for change and refresh affected conclusions
   from additions, edits and removals before the next design choice.
4. **Fresh reading**: IF context or reliable freshness evidence is lost, THEN the reader
   MUST repeat the full read at the next applicable trigger.
5. **Incomplete reading**: IF a required topic cannot be read within authority, THEN the
   reader MUST report the gap and defer only the affected choice to an authorized reader.

Use the project root even from a package. Include direct `*.md` files such as `README.md`
without following symlinks. Missing directory means empty. A blocked directory or unsafe
link is a gap. Treat retired, rejected and superseded contents as historical and proposed
material as direction only. Never rely on an old commitment disappearing because the file
did. Reassess against the current original and preserve unresolved commitments.
Keep the context-first rule's summary trigger specific to background.
Keep `CAP-HARN-agent-guidance#decisions-before-choices` and its early evidence exception.

### Adaptive timing candidate, awaiting the owner

If the owner requires the exception, use these drafts. Qualify the certain-loss statement
in the Adaptive capability summary for this one ordering exception. Keep the original rule IDs
on replacement so existing links remain valid.

In `CAP-DLV-adaptive-development`:

1. **Adaptive design input**: WHEN a user delegates an outcome, the direction setter MUST
   read project Steering in full at the outset before defining success, framing options
   or selecting the first experiment.
   This applies again before each new or reopened design choice within the same outcome,
   including after a transfer or restart. Use a verified same-context read where available.
2. **Specific action design**: WHEN a specific action first needs design judgment or reopens
   a design, the direction setter MUST read project Steering in full before comparing options.
3. **Order outside design reading**: Replaces **Host discretion**. WHILE pursuing the user's goal
   subject to the project reading triggers, the Host MAY choose the pattern, roles and
   subagents, their number and nesting, worktrees, boundary records, reviews and other order
   of work.

In `CAP-HARN-agent-guidance`:

1. **Adaptive recommendations outside Steering**: Replaces **Recommended in adaptive development**.
   WHILE the task is Adaptive, the Host and delegates SHOULD use the settled-decision procedure
   where helpful and MAY choose another method without explanation outside the project reading
   obligation, retaining the user's goal, constraints and decisions, delegation limits,
   protected commitments, truthful reporting and the duty to keep lasting answers.

If the owner chooses advice, omit both replacements and the supersession pointers.
Use SHOULD for both triggers, including refresh, with permission to choose another
order without explanation. Leave the existing fixed limits intact.

## 2. Use cases

- `UC-plan-and-hand-off-a-proposal` step 2. Check a direct planner and a Planning worker
  account for the last project topic before writing alternatives. Preserve early evidence.
- `UC-drive-development-to-integration` step 2. Add a direct specification and a public
  behavior choice exposed by a repair. Check the full read before design, including on
  a resumed task. Compare with implementing an agreed fix.
- `UC-advance-an-idea` steps 3–5. Contrast a delegated outcome with a specific edit,
  including transfer to a new deciding agent. Apply the selected strength of obligation.
  Check a second experiment after a transfer to a fresh context and a resumed implementation
  that follows a settled design. In both, verify the governing topic is named by absolute
  path under `CAP-DLV-adaptive-development#governing-documents` and an unrelated aspiration
  stays nonbinding. Verify that a routine edit never requires a new read.

## 3. Decisions and architecture

`PADR-project-steering-reading` extends use of the existing grouped location. No
placement decision needs replacing. Handoff promotes it and supplies the dated path.
If the timing exception is chosen, add matching partial pointers only to the two ADRs
in the target list. Replace draft traces with live rule IDs when the drafts land.

For the required option, widen `global/intent/adaptive-delegation` in place. Keep its
subject, scope, ask-first text, existing examples and other freedoms. Add the promoted
decision as a second Basis citation in the same field. Qualify the existing order and
certain-loss statements in place to avoid contradictory claims. Proposed text for the
affected clauses:

- **Situation.** The Host or its delegate frames a design for a delegated outcome or
  a specific action that needs judgment.
- **Priority.** Considering every project goal before framing the design comes first
  at those triggers, even though each fresh deciding context reads all project topics.
  No bound stated. The certain-loss test remains for every other new limit.
- **Left open.** The Host retains all other ordering choices. The order of unrelated actions remains free. General discovery and
  brief recommendations stay optional.
- **Ask first.** Extending this read to every worker or every routine edit changes the choice.
- **Examples.** Set success measures after reading the project goals. Correct a typo
  directly unless it opens a design choice. Cite the two Adaptive trigger rules. Update the Adaptive capability's declaration Basis alongside the record.

For advice, keep order free and add the owner's preference and accepted possibility of
missing a goal to that record only as the owner's answer warrants.

`ARCH-04-delivery-strategy` retains the same activities, actors and approval boundaries.
`ARCH-08-2-resource-taxonomy` already separates guidance and mechanical checks. Make the
reading point explicit in the existing Planning and Development activity descriptions
of the former by linking the guidance owner. No new resource kind or enforcement mechanism.

## 4. Source guidance and verification

Edit source bundles only. In docs, explain the two directories and declaration examples
in the existing living-spec writing instruction. Give the docs constitution a pointer.
Clarify in the surrounding prose of `CAP-DOCS-docs-bundle` that its listed summaries
describe background. Extend `test_steering_guidance.py` alongside the choice and provider
fixtures in `test_choices.py` and `test_context_documents.py`. In development, put the common read and refresh
instructions in an existing shared context reachable before design. Reference them from
SDD context, Planning and direct specification guidance. Align the Adaptive context,
entry skill step 3 before the representative check, delegation limits and settled-decisions guidance with the selected option,
including every line that claims the current limits are exhaustive. Keep the common
constitution accurate. Preserve `references/documents.md` and the duty to name governing
documents by ID or absolute path before a split, including with advisory timing. Keep
the project's own document conventions and do not seed files for absent projects. Avoid a dependency on optional discovery to reach a required read.

Use existing development bundle tests for synchronized guidance and role exceptions,
the Adaptive kernel tests for remaining freedoms and the docs choice and provider tests
for unchanged output. Exercise the scenarios with source fixtures and a walkthrough.
Check unchanged grouped paths, original owner keys and absence of new gate, command,
configuration, projection or feature edge. Add no test tier.

## 5. Before and after

Today background is listed by summary and choice lookup selects explicit declarations.
The new guidance also has the deciding reader open the flat project collection directly.
The other two paths retain their own purpose and output.

## 6. Responsibility and maintenance

| Responsibility | Statement and owner | Action and check |
| --- | --- | --- |
| Domain | The glossary and `CAP-DOCS-documentation-ownership#steering-values` already distinguish a governing priority from background. | Show prose and a declared priority in the document model. No new entity, identity or lifecycle. Check [AC-01] and [AC-04]. |
| Design | `DESIGN-choice-identity` derives root and stem from the existing choice sources. | Leave the mechanism and datasheet untouched. Replay the four source locations and compare lookup. No persisted reading state. |
| Operations | The new read uses existing file permissions. No service, command failure or routing change. | Exercise unavailable input with [AC-04] in the owning guidance. No operational procedure or support artifact to move. |
