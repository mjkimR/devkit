# Unreviewed working notes for decomposition

Historical design candidate only. The owner selected the split, leaving the design to each child.

````markdown
---
id: PROP-steering-and-intent-hierarchy-target
title: Target Living Spec Structure for PROP-steering-and-intent-hierarchy
status: draft
proposal: PROP-steering-and-intent-hierarchy
created_at: 2026-12-26
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-model.md
  - file: docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
  - file: docs/behavior/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/behavior/usecases/documents/UC-find-the-right-documents.md
  - file: docs/behavior/usecases/delivery/UC-advance-an-idea.md
  - file: docs/behavior/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
  - file: docs/system/designs/documents/DESIGN-choice-identity/design.md
  - file: docs/system/domain/documents/DOMAIN-direction.md
  - file: docs/reference/development/reference/docs.md
  - file: docs/reference/development/reference/adaptive.md
  - file: docs/reference/development/reference/spec.md
  - file: docs/reference/background/glossary.md
  - file: docs/direction/intents/delivery/adaptive-delegation.md
  - file: docs/decisions/records/2026-12/20261224-adaptive-host-discretion.md
  - file: docs/decisions/records/2026-12/20261226-decision-context.md
  - file: docs/decisions/records/2026-12/20261225-purpose-grouped-docs.md
---

# [Blueprint] PROP-steering-and-intent-hierarchy

## 1. System Capabilities Plan

Rule drafts below use the existing subject owners. Preserve stable rule names when installing
replacements. No change to the ownership state machine in `INV-request-ownership`.

### `CAP-DOCS-document-model`

1. **Project topics and scoped values**: Replaces **Direction placement**. Authors MUST keep project-wide Steering as direct Markdown topics in `docs/direction/steering/`, scoped values in their existing grouped project-area or package homes and Intent under the owning root's `direction/intents/<area>/`.
2. **Direction topic form**: Authors MAY write free-form ID-free project direction without a heading, metadata or a choice declaration.
3. **Intent path declarations**: Authors MAY declare a nonempty `paths` list of positive workspace-relative globs in Intent frontmatter independently of the declaration's `Scope`.
4. **Declared purposes**: WHEN declaring a broader purpose, authors MUST link to a distinct qualified Intent record in an acyclic set of sourced `Advances` lines directly under `## Purpose`.

Clarify the prose beside `CAP-DOCS-document-model#steering-documents` to identify its historical
“steering” references as background only. Keep the fields, caps and provider unchanged.
Keep `CAP-DOCS-document-model#intent-record-form`, its subject and five required sections.
Use one `Advances: <root>/intent/<key>` line per parent outside fences and comments.
Keep the source for the relationship in Basis. Do not parse quoted examples or ordinary mentions.
Reject fragments, duplicate edges and unqualified keys. Resolve by root and stem across areas.
Cross-area and package-to-global purposes are valid. Keep cross-package adoptions forbidden.
A purpose edge between registered roots can be inspected with `--all-namespaces`. A filtered
endpoint yields a gap and a wider-scope retry, without disclosing its contents.

### `CAP-HARN-agent-guidance`

1. **SDD direction reading**: WHEN SDD Planning starts or a direct specification or Development task first sets or revisits direction, the agent responsible MUST read every project topic in full before framing options.
2. **Direction reuse**: WHILE a direction setter retains the reading in context, the agent MUST refresh only added or changed topics and discard removed topics at the next trigger.
3. **Reading gap**: IF a project topic cannot be read in full, THEN the direction setter MUST report its path and the potentially affected choice before proceeding on that choice.
4. **Adaptive method choice**: Replaces **Recommended in adaptive development**. Outside the specific reading in `CAP-DLV-adaptive-development` the **Adaptive design input** draft, the Adaptive Host and delegates SHOULD use the settled-decision procedure where helpful and MAY choose another method without justification.

Retain all existing binding limits in the replacement's explanation, including goal, constraints,
decisions, permissions, protected freedoms, truthful reports, verification and lasting answers.
After context loss refresh all topics before the next direction choice. Use direct regular
non-symlink `*.md` topics in the non-symlinked project directory, excluding `README.md`,
hidden files and template files. Treat unsafe entries that purport to be topics as unreadable.
Do not read links outside the workspace. Decode UTF-8 without a header-only limit. Discovery
of other evidence follows `CAP-HARN-agent-guidance#supplementary-search`.

### `CAP-DLV-adaptive-development`

These drafts depend on the owner's decision on Adaptive timing.

1. **Discretion outside direction reading**: Replaces **Host discretion**. Except for the timing of project direction input, the Host MAY choose the orchestration pattern, roles, subagents, number and nesting, worktrees, boundary records, reviews and order of work.
2. **Adaptive design input**: WHEN the user delegates an outcome or a specific action first requires design judgment, the Adaptive direction setter MUST read all project topics before defining success, choosing the first experiment or comparing designs, whichever comes first.
3. **Settled work**: WHILE carrying out a specific action requiring no design judgment, an Adaptive agent MAY proceed without a project Steering read.

Apply the same reuse and gap rules. Keep `Subject: delegation`, `Scope: adaptive`,
the existing choice fragment and `Applies`. If authorized, add the promoted decision to Basis
and narrow `global/intent/adaptive-delegation` at Situation, Priority, Left open and Examples.
Retain every other freedom. State the added reading cost, with no bound stated.
The original basis still governs all other sequencing. Without human authorization leave this source intact.

### `CAP-DOCS-document-lookup`

1. **Combined selection**: Replaces **Choice selection**. WHEN a reader selects a feature, invariant, subject, area, namespace or literal work path, the reader MUST return each declared applicable passage once per application with its owner, source, scope, status, basis and every requested match reason.
2. **File coverage**: WHEN selecting by path, the reader MUST match declarations in the applicable project and registered package against the complete normalized workspace-relative file in each compatible mode.
3. **Purpose explanation**: WHEN an explanation is requested, the reader MUST return every visible valid ancestor and direct purpose edge reachable from selected Intent records independently of the optional graph engine.
4. **Independent relations**: The reader MUST NOT create an adoption, refinement or applicability from a purpose link, citation, shared path between records or matching subject name across roots.
5. **Scope evidence gaps**: IF a selector declaration, parent, link or route is invalid, unavailable or ambiguous, THEN the reader MUST report `DOCS_CHOICES_INCOMPLETE` with location, reason and repair while preserving independent rows and valid branches.

#### Interface and evidence

- Extend `devkit docs choices` with repeatable `--path FILE`, `--mode KEY` and `--explain`.
  A path is a literal file selector. Use it alone or alongside one `--owner` feature to union the
  feature route with path routes. Keep the existing selector rules without paths. Require a mode
  with paths. Accept mode as a filter without paths. Use existing scope-key grammar, reserving `all`
  for shared declarations. Invalid combinations, syntax or path arguments give `ARGUMENT_INVALID`,
  exit 2. Preserve existing invocations, outputs and `docs list --file` exactly.
- Resolve all file inputs against registered source roots before filtering. Use each file's application
  root by default. Reject input outside an explicit selection, including a package feature paired with
  another package's file. Split multi-package path-only work by application. Never broaden a local grant.
  Project choices can apply in multiple roots. Keep `Refines` dependent on an exact project adoption
  in that mode with stated discretion. Check each explicit consumer independently.
- Match `all` and the requested mode. Merge repeated files, patterns and compatible adoption routes
  before paging using `DESIGN-choice-identity`, including physical extent, subject, source scope and
  applicable root and mode. Keep distinct bases, consumers and route locations. Only matching `paths`
  create path reasons. Existing adoption is independent of mismatched or absent patterns. Without paths,
  retain current owner, area, subject and namespace discovery. Show unconfirmed path conditions separately
  on matching inventory records. An explanation reports declared coverage only. Situation and authority
  require inspection of the governing passages.
- `--explain` adds sorted `reasons` on each JSON choice (route kind, source path and line, applicable
  mode and root, optional pattern and input file or consumer). Add `purposes` with unique nodes by
  qualified key (status and source path), edges by child and parent (authored line), and the originating
  row's record key. Text emits equivalent `MATCH` and `PURPOSE` rows. Order reasons by route kind,
  source, line, pattern and file. Sort nodes by key and edges by child then parent. Compute the closure
  for each returned page after deduplicating choices. Union pages by key and edge. Preserve `--text`
  for exact selected passages only. Use current `--offset` and `--limit` conventions.
- Diagnose missing, filtered, retired, conflicting and cyclic endpoints. Omit invalid edges including
  every edge internal to a cycle. Keep unrelated routes, current evidence and separately labelled
  planned sources. A planned ancestor is explanatory only. Warnings retain exit 0 or 1 under `--strict`.
  No hop cap on this reader. Do not change the meaning of `refs`, `graph` or the indexed kind list.

## 2. Use Cases Plan

- `UC-plan-and-hand-off-a-proposal` adds the Planning trigger and unchanged-design reuse in the
  existing agent path. Verify AC-01. Cite the guidance owner and keep capability backlinks paired.
- `UC-advance-an-idea` exercises a delegated outcome before step 4 and both paths through a specific
  action. Verify AC-02 without a phase or record.
- `UC-find-the-right-documents` adds extensions before the agent acts in step 5. Exercise lookup by
  owner before paths, overlap, source checks, pending facts and a separate explanation through a
  shared ancestor. Verify AC-03 through AC-06. This is an agent CLI interaction with no viewer change.

## 3. Architecture & Decision Impact

`PADR-steering-before-design` proposes limited supersessions. At promotion add reciprocal partial
pointers in `ADR-purpose-grouped-docs`, `ADR-adaptive-host-discretion` and `ADR-decision-context`.
`PADR-intent-coverage-and-purpose` extends the existing reader. Keep `ARCH-05-2-components`' document
feature and use case entry, `ARCH-08-1-agent-output` channels and `ARCH-01-introduction-and-goals`
milestone citations. Existing package values remain valid citation targets. No new dependency edge,
provider, index kind or distribution component.

## 4. Development Conventions & Governance

Align the development bundle's SDD and Adaptive contexts and entry guidance, Planning, direct specification,
settled-decision references and Adaptive delegation limits. Update the docs bundle's living-spec and
Intent instructions, template and examples. Explain background versus direction in both package guides,
the glossary and the named command references. Keep all glossary and UX registration contracts.
Apply authoring guidance to source assets, sync projections and test both installed and source guidance.
Exercise `ChoicesUseCase` in the existing documents feature, using shared parsing, paths, paging and
advisories under `CAP-CLI-agent-cli-toolkit` and `CAP-ADV-agent-advisory-protocol`.

## 5. Before and After

Background summaries still select detailed reading. Direction setters also consult the flat collection
before design. Explicit-only feature lookup gains a path union and a separate explanation on request.
Reproduce the in-memory fixture in the spike material against the built command and compare the same
checkout with the trigger disabled. Verify all six scenarios and run the project's affected checks.

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | Owner and action | Source and verification |
| --- | --- | --- |
| Domain | Create DOMAIN-direction for project goals, scoped values, declared coverage, actual applicability and explanatory ancestry. | Compare the cart and sibling example with the document model and choice output. The domain table owns distinctions only. |
| Design | Extend `DESIGN-choice-identity` with route merging, pattern grammar, parent resolution, cycle isolation and the per-page evidence shape. | Compare the current choice reader's text snapshot, extents and sorted results with AC-04 and AC-06 after a move. |
| Operations | No new incident route. | Argument errors and incomplete sources already point the caller to input or source repair. No persistent state, recovery command or operator handoff changes. |

No support artifact changes owner. Keep permission rules in `CAP-DOCS-documentation-ownership`.

````
