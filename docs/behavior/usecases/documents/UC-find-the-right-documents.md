---
id: UC-find-the-right-documents
title: Find the Right Documents
summary: "An AI coding agent finds the Living Spec documents relevant to a task, by ID, declared choice, purpose, reference, code path or independent search queries, within the right monorepo package, before it changes anything."
area: documents
primary_actor: AI coding agent
supporting_actors: []
status: active
capabilities:
  - CAP-DOCS-document-model
  - CAP-DOCS-document-lookup
  - CAP-DOCS-document-search
  - CAP-DOCS-namespaces
entrypoints:
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/knowledge.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/choices.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/search.py
  - packages/devkit-docs/src/devkit_docs/features/documents/cli/graph.py
created_at: 2026-10-13
---

# [UC-find-the-right-documents] Find the Right Documents

## 1. Goal

- **Goal**: find the capabilities, use cases, decisions and specs that govern the code and intent, plus the relevant
  design, domain and operations explanations in front of the
  agent, and follow their references, without reading the whole `docs/` tree, so that the agent changes code against
  the current contract, cites documents by their exact IDs and spends its context budget only on documents that
  matter
- **Scope**: `devkit docs resolve`, `refs` (with `--supersedes` for decisions), `graph`, `list`, `knowledge`, `terms`, `choices` and `search` over the document index
- **Trigger**: the agent starts or continues development work holding one handle: an ID quoted in a task or a review,
  a feature, subject, area, package, code path, a free-text description of the intent, or a document it already has open
- **Preconditions**: the project has devkit-docs installed and the `docs` bundle selected; the Living Spec documents may be
  written in any language and spread over several packages of a monorepo

---

## 2. Main Success Scenario

1. The agent resolves the cited ID (`CAP-DOCS-document-lookup`).
2. The system reports the document's kind, status and workspace-relative path, resolving the ID repository-wide
   whatever namespace is selected and an alias to its canonical document (`CAP-DOCS-document-lookup`,
   `CAP-DOCS-namespaces`).
3. The agent asks for the documents that reference the document, or that it references (`CAP-DOCS-document-lookup`).
4. The system lists each document on the other side with the fields that hold the references, one page at a time
   (`CAP-DOCS-document-lookup`, `CAP-DOCS-document-model`).
5. The agent reads the documents it needs and changes code against them, citing each by its exact ID
   (`CAP-DOCS-document-model`).

---

## 3. Extensions

- **1a.** The agent knows a symptom or intent. It can search by meaning and add technical rewrites.
  For default or mixed searches the system ranks whole documents by ID and English summary, using title, area and body for
  lexical matches. The agent can narrow the search to designs, domain models or operations guides.
  Exact ID, alias, path and file-name matches come first. The agent can trace a chosen hit to
  the matching input and resumes at step 3 (`CAP-DOCS-document-search`).
- **1b.** The agent holds a code path it is about to change: it lists the documents whose `entrypoints` equal the
  path, lie under it or contain it, which works for a deleted file too; resumes at step 3 with the listed document
  (`CAP-DOCS-document-lookup`).
- **1c.** The code path in 1b is absolute, a glob or has a `..` segment: the system refuses with
  `DOCS_ENTRYPOINTS_PATH_INVALID` before reading any document; the agent passes the workspace-relative path; resumes
  at 1b.
- **1d.** The agent works inside a registered package of a monorepo and browses: the system lists the current
  directory's namespace plus the global documents, each line with its namespace; resumes at step 1 with an ID from
  the listing (`CAP-DOCS-namespaces`).
- **1e.** The agent names a namespace that is not registered, or combines a namespace with all namespaces: the system
  refuses with `ARGUMENT_INVALID`, listing the valid names; resumes at 1d.
- **1f.** The desired Living Spec document is retired: the agent includes history or selects its retired status when
  browsing; its direct ID and aliases still resolve; resumes at step 2 (`CAP-DOCS-document-lookup`).
- **1g.** The agent knows a feature, subject, area or package. It asks for the choices that apply.
  When it knows the files, it can compare coverage with the feature's adoptions for one mode.
  A planner can compare the same owner in two modes and an area in one batch.
  Each position retains its own reasons and sources (`CAP-DOCS-document-lookup#independent-choices`).
  The system lists the applicable passages separately from consumers and broader purposes.
  The agent checks Situation and Basis against the original clauses and exceptions, then resumes
  at step 5 (`CAP-DOCS-document-lookup#choice-selection`, `CAP-DOCS-document-lookup#match-evidence`).
- **1h.** A source or relationship in 1g cannot be verified. The system reports
  `DOCS_CHOICES_INCOMPLETE` and returns the usable passages. The agent checks the reported
  declaration before relying on it and retries just the affected selections at 1g (`CAP-DOCS-document-lookup#partial-selection`).
  For conflicting priorities without precedence, the agent refers only the unresolved effect
  to the responsible person and continues independent work
  (`CAP-DOCS-documentation-ownership#unresolved-authority`).
- **1i.** The agent needs an explanation of a symptom from internal or external evidence. It first
  searches Knowledge with two distinct English formulations of the same question. It can add a permitted
  original fragment when exact wording helps. It compares meanings before narrowing by topic.
  It opens the exact address and resolves any cited Materials alongside it.
  The agent checks the citation, source passage and limits, then resumes at step 3. Project choices still follow 1g.
- **1j.** An invalid topic or a topic used with mixed search kinds gives `ARGUMENT_INVALID`.
  The agent corrects the selection and resumes at 1i. An empty result succeeds and permits another query.
- **2a.** No document declares the ID: the system reports the resolved IDs first, then fails with
  `DOCS_ID_UNRESOLVED`; the agent searches by meaning; resumes at 1a.
- **2b.** Several documents declare the ID: the system fails with `DOCS_ID_DUPLICATE` and lists them; the use case
  ends, because a duplicate ID is fixed by hand.
- **2c.** The ID is a rule ID whose document resolves but whose slug is invalid or names no rule (a rule
  renamed since it was cited): the system fails with `DOCS_RULE_UNRESOLVED`; the agent resolves the document ID
  alone and reads its rule names; resumes at step 2 (`CAP-DOCS-document-lookup`).
- **2d.** Several rules of the document share the slug: the system fails with `DOCS_RULE_DUPLICATE` and lists their
  lines; the use case ends, because a duplicate rule name is fixed by hand (`RULE-capability-rule-ids`).

- **3c.** A single hop leaves the review scope unclear. The agent traces paths to or from the seed, expands
  a relationship to verify the passages and resumes at step 5. A Scout can ask for both directions
  together. If a seed fails with `DOCS_ID_UNRESOLVED`, the Scout corrects just that request.
  It can page one traversal and open a handle from another. If evidence changes, the Scout repeats
  the affected traversal (`CAP-DOCS-document-lookup#batch-continuation`).
  If a custom query cannot load the engine, it can still trace and inspect paths
  (`CAP-DOCS-document-lookup`).
- **3b.** A role document links a needed source or parent-owned artifact: the agent follows only that ordinary
  destination or selected related full ID, then resumes at step 5 (`CAP-DOCS-document-model`).
- **3d.** The document is a capability whose behavior the agent will change: `devkit docs show` names each invariant
  document it follows with its path and number of rules; the agent reads the ones that concern the change, because the
  behavior rules stand there and not in the capability; resumes at step 5
  (`CAP-DOCS-contract-evidence#followed-invariants-in-the-lookup`).
- **3a.** The document is a decision and the agent needs its replacements: it requests its supersession pairs; the system lists
  the earlier and later decisions with whole or partial scope and the replaced clauses; resumes at step 5
  (`CAP-DOCS-document-lookup`).

---

## 4. Postconditions

- **Success guarantee**: the agent holds the exact IDs and workspace-relative paths of the governing documents and of
  the documents linked to them; historical documents (completed spec bundles, done or dropped milestones and
  terminal-status feedback, decisions, proposals and role documents) stayed out of the results unless the agent asked for history or
  named their status, and `list` reported how many it left out (`hidden=` with a `[HISTORY_CMD: ...]` line).
- In 1i the agent can open the exact page or entry and check its meaning in context.
- For scoped choices, the agent can distinguish project commitments from package refinements and
  planned direction. It can trace each match and its declared purposes separately. A partial selection identifies the gap and preserves independently usable results.
- In a batch, each result stays attributable even when an adjacent lookup fails.
- **Minimal guarantee**: lookups leave source documents unchanged. An ordinary workspace scan with the
  default reader can update the derived parse memo only when entries change
  (`CAP-DOCS-document-model#memo-writes`). Loads with a supplied file list or reader, explicit Knowledge
  lookups and graph reads leave that memo untouched. Active work and blocker providers are read-only.
  The index omits unreadable files with `DOCS_DOCUMENT_INVALID`. A scoped choice lookup reports a visible source problem as
  `DOCS_CHOICES_INCOMPLETE`. Other documents stay usable. The system reports unresolved or
  duplicated IDs by code.

---

## 5. Acceptance Criteria (Given / When / Then)

### Scenario 1: Resolves a cited ID and follows its references
- **Covers**: main success scenario
- **Given**: a review comment cites a capability by its full ID
- **When**: the agent runs `devkit docs resolve <ID>` and then `devkit docs refs <ID> --direction in`
- **Then**: it receives one `[DOCUMENT: ...]` line with the workspace-relative path, then one `[REF: ...]` line per
  document that references the capability, ending with `[PAGE: ...]`, and exits `0`

### Scenario 2: Finds documents by meaning across languages
- **Covers**: 1a
- **Given**: the agent knows only the intent ("keep references between documents valid"), and the documents carry
  English summaries while their titles and bodies are in another language
- **When**: it runs `devkit docs search "<intent>"`
- **Then**: the documents whose ID and summary match the intent rank among the top hits as `[HIT: ...]` lines, and an
  exact ID, path or file name in the query is pinned first with `score=-`

### Scenario 2a. Trace a result to an independent query

- **Covers**: 1a
- **Given**: a symptom describes feet shifting between frames and a possible cause is sprite trimming
- **When**: the agent searches for the symptom and the trim guide's ID as separate inputs,
  requesting one explained hit
- **Then**: the guide appears once, pinned by the second input's ID match, and the agent can follow
  its references

### Scenario 2b. Read the right sense of a term

- **Covers**: 1i, 1j
- **Given**: pivot has animation and equipment meanings, and a sprite jumps after trimming
- **When**: the agent searches with two English descriptions of the symptom, compares both senses and selects animation
- **Then**: the matching page address opens the placement passage and its unrotated, top-left limits.
  A valid topic with no matches exits 0. A reserved topic exits 2 with `ARGUMENT_INVALID`.

### Scenario 3: Finds the documents that own a code path
- **Covers**: 1b
- **Given**: the agent is about to change `src/<package>/engine.py`, and a capability declares `src/<package>/` in
  its `entrypoints`
- **When**: it runs `devkit docs list capability --file src/<package>/engine.py`
- **Then**: the capability is listed, even when the file has since been deleted

### Scenario 4: Refuses a code path outside the path contract
- **Covers**: 1c
- **Given**: any workspace
- **When**: the agent runs `devkit docs list --file '../src/*.py'`
- **Then**: the command fails with `DOCS_ENTRYPOINTS_PATH_INVALID`, exits `2` and prints nothing on stdout

### Scenario 5: Stays within a package without losing cross-package identity
- **Covers**: 1d
- **Given**: a monorepo registers the namespaces `api` and `web`, and the agent works under `services/api`
- **When**: it runs `devkit docs list` and then `devkit docs resolve` on an ID of the `web` package
- **Then**: `list` shows the `api` and global documents only, each line with `namespace=`, while `resolve` finds the
  `web` document, because IDs are repository-wide

### Scenario 6: Refuses an unknown namespace
- **Covers**: 1e
- **Given**: a monorepo that registers the namespaces `api` and `web`
- **When**: the agent runs `devkit docs list --namespace mobile`
- **Then**: the command fails with `ARGUMENT_INVALID` listing the valid names and exits `2`

### Scenario 7: Reports an ID no document declares
- **Covers**: 2a
- **Given**: a task cites one existing capability ID and one ID no document declares
- **When**: the agent runs `devkit docs resolve <existing> <missing>`
- **Then**: it prints the `[DOCUMENT: ...]` line of the existing ID, then fails with `DOCS_ID_UNRESOLVED` for the
  missing one and exits `2`

### Scenario 8: Reports an ID several documents declare
- **Covers**: 2b
- **Given**: two documents declare the same ID
- **When**: the agent runs `devkit docs resolve <ID>`
- **Then**: the command fails with `DOCS_ID_DUPLICATE`, its `[TARGET]` lists both documents, and it exits `2`


### Scenario 9: Finds a decision's replaced clauses
- **Covers**: 3a
- **Given**: an ADR that is superseded in part
- **When**: the agent runs `devkit docs refs <ID> --supersedes --direction in`
- **Then**: it receives a `[REF: ...]` line naming the superseding ADR with `scope=partial` and the statement text and exits `0`

### Scenario 10: Finds a formal role and its useful detail
- **Covers**: 1a, 3b
- **Given**: current DESIGN, DOMAIN and OPS nodes with summaries and selected related IDs or parent-owned artifacts
- **When**: the agent searches its question with the appropriate role filter, resolves the chosen ID and follows the needed detail
- **Then**: search and resolve return the formal kind/ID/path, refs expose declared current relationships, and the ordinary artifact destination exists without requiring whole-layer reading

### Scenario 11: Reaches a retired formal role
- **Covers**: 1f
- **Given**: a retired role node with a same-prefix alias
- **When**: the agent browses its kind with history and resolves the former ID
- **Then**: history includes the node and resolve returns its canonical ID; default browsing omits it

### Scenario 12. Compare delegation scopes

- **Covers** 1g
- **Given** Adaptive development and explicit orchestration cover the same small fix
- **When** the agent asks for delegation choices in the global namespace
- **Then** the result separates Host discretion from the explicit delegation and unit size rules
  and leaves writing rules out of the subject.

### Scenario 13. Check a package refinement

- **Covers** 1g and 1h
- **Given** two features in one package and mode, one adopting a project choice and the other
  adopting only a local refinement of that choice
- **When** the agent requests the subject
- **Then** the project choice remains visible and the result identifies the missing adoption.
  The second feature appears as a local consumer only after it also adopts the project choice.

### Scenario 14. Explain the checkout total

- **Covers** 1g
- **Given** a shop feature adopting the cart placement and three decisions covering the source and test
- **When** the agent compares feature and subject results and then requests both files for checkout
- **Then** it sees the keyboard requirement, the requirement to show the total before payment and
  the placement above the button. Each has two file matches. Only the placement has a feature link.
  It traces that choice to access and price clarity. Staff exports from the same file fall outside
  the customer checkout Situations.

### Scenario 15. Check a broken purpose and a conflict

- **Covers** 1h
- **Given** the price clarity link breaks and two governing decisions require opposite focus orders
- **When** the agent checks the original clauses and finds no precedence
- **Then** the access branch and placement remain visible. Repairing the link clears its warning.
  The conflicting clauses still need the checkout owner's decision. The agent explains the effect
  on keyboard users, review cost and how to restore the prior order, and proceeds with unrelated copy.

### Scenario 16. Compare two modes and an area

- **Covers** 1g, 1h
- **Given** an owner with different adoptions in two modes and an area with an incomplete source
- **When** the planner requests the two modes and the area together
- **Then** the planner can trace each match to its own mode and identify the affected positions
  from the warning. Other passages remain available for verification.

### Scenario 17. Continue a traversal after a failed lookup

- **Covers** 3c
- **Given** an incoming page with more results, a missing seed and a valid outgoing query
- **When** the Scout requests them in that order
- **Then** the second position reports `DOCS_ID_UNRESOLVED`. The first supplies a continuation
  and the third a handle that opens separately. A changed citation requires a fresh traversal.
