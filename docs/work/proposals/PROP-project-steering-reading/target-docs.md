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
   every active Markdown topic directly in the project Steering directory, including
   undeclared prose, without selecting by summary, package or declared applicability.
3. **Reading reuse**: WHEN reusing a complete read in the same context, the reader MUST
   check the current inventory and contents for change and refresh affected conclusions
   from additions, edits and removals before the next design choice.
4. **Fresh reading**: IF context or reliable freshness evidence is lost, THEN the reader
   MUST repeat the full read at the next applicable trigger.
5. **Incomplete reading**: IF a required topic cannot be read within authority, THEN the
   reader MUST report the gap and defer only the affected choice to an authorized reader.

Use the project root even from a package. Include direct regular `*.md` files such
as `README.md`. Treat topics without a status as active. Do not follow symlinks. Missing directory means empty. A blocked directory or unsafe
link is a gap. Treat retired, rejected and superseded contents as historical and proposed
material as direction only. Never rely on an old commitment disappearing because the file
did. Reassess against the current original and preserve unresolved commitments.
Keep the context-first rule's summary trigger specific to background.
Keep `CAP-HARN-agent-guidance#decisions-before-choices` and its early evidence exception.

### Adaptive design reading

In the summary of `CAP-DLV-adaptive-development`, qualify the certain-loss test.
The owner made one exception for reading project Steering before design. A possible
loss still cannot justify another fixed limit. Preserve the original IDs of replaced
rules and their evidence links.

In `CAP-DLV-adaptive-development`:

1. **Adaptive design input**: WHEN a user delegates an outcome, the direction setter MUST
   read active project Steering in full at the outset before defining success, framing
   options or selecting the first experiment.
   This applies again before each new or reopened design choice within the same outcome,
   including after a transfer or restart. Use a verified same-context read where available.
2. **Specific action design**: WHEN a specific action first needs design judgment or reopens
   a design, the direction setter MUST read active project Steering in full before framing
   options.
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

Apply the shared reading scope, reuse, freshness and incomplete-input rules at both
Adaptive triggers. Routine work and implementation of a settled design require no
full read. Preserve the existing rule references for delegation limits, authority,
truthful reports and lasting answers.

## 2. Use cases

- `UC-plan-and-hand-off-a-proposal` step 2. Check a direct planner and a Planning worker
  account for the last project topic before writing alternatives. Preserve early evidence.
- `UC-drive-development-to-integration` step 2. Add a direct specification and a public
  behavior choice exposed by a repair. Check the full read before design, including on
  a resumed task. Compare with implementing an agreed fix.
- `UC-advance-an-idea` steps 3–5. Contrast a delegated outcome with a specific edit,
  including transfer to a new deciding agent. Check reading before success criteria and the first experiment.
  Check a second experiment after a transfer to a fresh context and a resumed implementation
  that follows a settled design. In both, verify the governing topic is named by absolute
  path under `CAP-DLV-adaptive-development#governing-documents` and an unrelated aspiration
  stays nonbinding. Verify that a routine edit never requires a new read.

## 3. Decisions and architecture

`PADR-project-steering-reading` extends use of the existing grouped location. No
placement decision needs replacing. Handoff promotes it and supplies the dated path.
Keep both earlier ADRs accepted. Add a partial supersession pointer to each using the
matching clause from §4 of the promoted decision verbatim. Retain the earlier pointer
to `ADR-direct-scout-discovery`. Replace draft traces with rule IDs on delivery.

Widen `global/intent/adaptive-delegation` in place. Preserve the subject, scope,
explicit orchestration exception, source references, examples and fixed Ask first
sentence. In the existing Basis field of the Intent and the capability declaration,
keep `ADR-adaptive-host-discretion` and cite the promoted decision §4 for the reading
exception. Keep the existing adoption. Use the following text for the affected parts.

- **Situation.** Include a Host or delegate setting direction for an Adaptive outcome
  or facing a design choice during a specific action, including on transfer or resume.
- **Priority.** Reaching the goal freely comes before a uniform procedure. The owner
  accepts less uniform runs, no bound stated. For design decisions, seeing every
  active project goal takes priority over freedom to schedule that read.
  Each fresh deciding context reads all active project Steering and refreshes changed
  sources before reuse, no bound stated. Every other fixed limit still requires a
  decision naming the waste or loss certain to follow from breaking it.
- **Left open.** The Host keeps every other choice of work order, pattern, roles,
  nesting, worktrees, boundary records and reviews. General decision lookup and
  briefing methods remain recommendations. Keep the existing limits on authority.
- **Ask first.** Extending the read to routine work or every worker changes this choice.
- **Examples.** For a delegated outcome, read before defining success or choosing
  the first experiment. Correct a typo directly. If it exposes a design choice,
  read before framing alternatives. Cite the two Adaptive trigger rules on delivery.

Run `uv run devkit docs choices --subject delegation --namespace global --text`.
Check both Basis citations, the unchanged scope and the resolved rule references.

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
entry skill step 3 before the representative check, delegation limits and settled-decisions guidance with the required reading order,
including every line that claims the current limits are exhaustive. Keep the common
constitution accurate. Preserve `references/documents.md` and the duty to name governing
documents by ID or absolute path before a split. Keep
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
