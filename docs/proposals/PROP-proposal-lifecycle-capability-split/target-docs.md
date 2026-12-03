---
id: PROP-proposal-lifecycle-capability-split-target
title: Target Living Spec Structure for PROP-proposal-lifecycle-capability-split
status: draft
proposal: PROP-proposal-lifecycle-capability-split
created_at: 2026-12-03
targets:
  - file: docs/capabilities/delivery/CAP-DLV-proposal-lifecycle.md
  - file: docs/capabilities/delivery/CAP-DLV-delivery-workflows.md
  - file: docs/capabilities/delivery/CAP-DLV-project-policy.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/capabilities/delivery/CAP-DLV-spec-bundles.md
  - file: docs/capabilities/harness/CAP-HARN-command-mount.md
  - file: docs/designs/delivery/DESIGN-proposal-handoff/design.md
  - file: docs/domain/delivery/DOMAIN-delivery-relationships.md
  - file: docs/usecases/delivery/UC-plan-and-hand-off-a-proposal.md
---

# [Blueprint] PROP-proposal-lifecycle-capability-split: Target Living Spec Structure for Split CAP-DLV-proposal-lifecycle into single-capability documents

This blueprint states how the Living Spec changes if the proposal is accepted. IDs this proposal creates are written
as plain text. Upon handoff it is copied into the spec as the baseline for `plan.md` boundaries and `reconcile.md`
targets.

The split below is the recommended option (q1, option `a`) of the open Planning question; option `b` changes only
section 1 as noted there.

---

## 1. System Capabilities Plan (docs/capabilities/)

The split moves existing text; it changes no rule, interface or code meaning. Wording changes only where a sentence
names a section that now lives in another document or where a shared paragraph needs its subject narrowed to the
commands of one successor.

### 1.1 Successors

| Successor (plain text: new or renamed) | Title | Holds from `CAP-DLV-proposal-lifecycle` | `aliases` |
| --- | --- | --- | --- |
| CAP-DLV-proposal-handoff (file renamed from `CAP-DLV-proposal-lifecycle.md`) | Proposal handoff | §4.1 Handoff Steps, §4.2 Carrying the Proposal Body, §4.3 Rewriting Links and References, §4.4 Prune; the `handoff` and `prune` parts of §4.5 to §4.8; the composed `devkit spec proposal handoff <slug> --effort` paragraphs, its sentinels, recovery and policy read from "Host-authorized proposal lifecycle CLI" | `CAP-DLV-proposal-lifecycle` |
| CAP-DLV-proposal-acceptance | Proposal acceptance | `accept` (planning, `--direct`, repair, `--check`) parts of §4.5 to §4.8; the `accept-plan` paragraphs of "Host-authorized proposal lifecycle CLI"; all of "Proposal review briefings and combined acceptance", including `proposal report` and its codes; "Policy-aware decision boundaries" | none |
| CAP-DLV-proposal-authoring | Proposal and PADR authoring | `new`, `padr` and `check` parts of §4.5 to §4.8 (options, output, library, codes) | none |

The "Approach precondition" section is deleted without a successor document: `CAP-DLV-delivery-workflows`
"Adaptive development applicability" already states the same MUST for creation, acceptance and handoff and names its
test. Each successor's Out-of-Scope names that section instead.

### 1.2 Placement rules for shared text

- **Section numbers**: CAP-DLV-proposal-handoff keeps §4.1 to §4.8 with their current titles and adds the composed
  handoff as §4.9, so every inbound `§4.1`, `§4.3` or `§4.8` citation that lands on it stays exact. The other two
  successors number their own sections from §4.1.
- **Business rules (§3)**: "Planning policy" is stated in each successor; "Verification boundary" in
  CAP-DLV-proposal-acceptance and CAP-DLV-proposal-handoff, each pointing to its own composed-command section.
- **Common options and exit codes** (§4.5 first sentence, §4.8 first paragraph): restated in each successor for its
  commands, citing `CAP-HARN-command-mount`.
- **Code tables**: a code row moves to the successor whose command raises it. A code raised by commands of two
  successors (for example `SPEC_PROPOSAL_NOT_FOUND`, `SPEC_PROPOSAL_INVALID`, `SPEC_PROPOSAL_ACCEPTANCE_UNRECORDED`,
  `ARGUMENT_INVALID`, `DOCS_CONFIG_INVALID`) appears in each such successor with only that successor's condition.
  The rejected-proposal hygiene warning `SPEC_PROPOSAL_REJECTED_PENDING` goes to CAP-DLV-proposal-authoring with
  the Backlog `check`.
- **Host authority paragraph** (the opening of "Host-authorized proposal lifecycle CLI": conversational decision,
  no proof or token, revalidation before each mutation, `auto` only from the retained base policy, no worker dispatch
  or pull request): stated once in CAP-DLV-proposal-acceptance and cited by CAP-DLV-proposal-handoff §4.9.
- **Library example (§4.7)**: split per use case; `carry_proposal_body`, `ensure_ac_ids`, `RelocationPlan`,
  `Rewritten` and `Unresolved` stay with CAP-DLV-proposal-handoff.
- **Frontmatter**: each successor lists `usecases: [UC-plan-and-hand-off-a-proposal]` and `entrypoints` from the
  current three: `features/delivery/cli/proposals.py` in all three; `features/proposals/usecases/handoff.py` in
  CAP-DLV-proposal-handoff; `features/proposals/usecases/accept.py` in CAP-DLV-proposal-acceptance;
  `features/proposals/usecases/scaffold.py` in CAP-DLV-proposal-authoring (all under
  `packages/devkit-spec/src/devkit_spec/`).
- **Summaries**: each successor gets its own English summary of at most two sentences; Scope & Boundary names the
  other two successors and `CAP-DLV-proposal-planning` as Out-of-Scope owners.

### 1.3 Inbound references to repoint

From `uv run devkit docs refs CAP-DLV-proposal-lifecycle --direction in -n 0` at the Planning head (48 sources).
Every reference in a current document must name a canonical ID afterwards (`RULE-document-reference` reports alias
references); `devkit rules fix` rewrites each one to the alias holder CAP-DLV-proposal-handoff, so the table lists
only where the right successor is another one or plain text needs a manual edit.

| Source | Reference | Target after the split |
| --- | --- | --- |
| `CAP-DLV-proposal-planning` | summary text, Scope Out-of-Scope line 42 | CAP-DLV-proposal-authoring, CAP-DLV-proposal-acceptance and CAP-DLV-proposal-handoff (summary is plain text: manual edit) |
| `CAP-DLV-proposal-planning` | rules at lines 76, 78, 87, 102 (§4.1 steps) | CAP-DLV-proposal-handoff §4.1 (rules fix) |
| `CAP-DLV-proposal-planning` | pointer stubs §4.5 to §4.8 (handoff steps, body, rewriting, prune) | CAP-DLV-proposal-handoff §4.1 to §4.4 |
| `CAP-DLV-proposal-planning` | pointer stubs §4.9 to §4.12 (commands, output, library, codes) | each stub names all three successors |
| `CAP-DLV-proposal-planning` | stubs "Host-authorized proposal lifecycle CLI", "Proposal review briefings and combined acceptance", "Policy-aware decision boundaries" | CAP-DLV-proposal-acceptance (the first also CAP-DLV-proposal-handoff §4.9) |
| `CAP-DLV-proposal-planning` | stub "Approach precondition" | `CAP-DLV-delivery-workflows` Adaptive development applicability |
| `CAP-DLV-delivery-workflows` | line 425, `accept-plan` row | CAP-DLV-proposal-acceptance |
| `CAP-DLV-project-policy` | rule 4, `accept-plan --mode accept_and_handoff` and `handoff --effort` read `proposal-handoff` | CAP-DLV-proposal-acceptance and CAP-DLV-proposal-handoff |
| `CAP-DLV-spec-bundles` | lines 25 and 32, handoff | CAP-DLV-proposal-handoff (rules fix) |
| `CAP-HARN-command-mount` | command table row `devkit spec proposal ...` | three rows: `new\|padr\|check` CAP-DLV-proposal-authoring; `accept\|accept-plan\|report` CAP-DLV-proposal-acceptance; `handoff\|prune` CAP-DLV-proposal-handoff |
| `DESIGN-proposal-handoff` | `related_capabilities` and body §4.1 to §4.3 citations | CAP-DLV-proposal-handoff (rules fix); line 36 "Host-authorized proposal lifecycle CLI" becomes §4.9 |
| `DOMAIN-delivery-relationships` | `related_capabilities` and body §4.1 citations | CAP-DLV-proposal-handoff (rules fix) |
| `UC-plan-and-hand-off-a-proposal` | `capabilities` | CAP-DLV-proposal-handoff, CAP-DLV-proposal-acceptance, CAP-DLV-proposal-authoring (`RULE-traceability-link`) |
| `ADR-namespace-milestone-roots` | `→ CAP-DLV-proposal-lifecycle §4.5 (--milestone)` | CAP-DLV-proposal-authoring at the section holding `--milestone` (reference repair after rules fix) |
| `ADR-frontmatter-only-decision-status`, `ADR-partial-supersession-statements`, `ADR-proposal-handoff`, `ADR-document-id-aliases` | §4.1 step 4, handoff merge rules, composed handoff, alias translation | CAP-DLV-proposal-handoff (rules fix; reference repair only, no decision change) |
| 5 feedback files under `specs/**/feedback/` (`FB-integration-prune-without-proposal`, `FB-handoff-skeleton-keeps-proposal-boundary`, `FB-refs-rewritten-notice-docstring`, `FB-proposal-lifecycle-capability-holds-mechanism-detail`, `FB-handoff-leaves-stale-sibling-proposal-aliases`) | prune, handoff, §4.1, §4.3, §4.8 code row, `target` field | CAP-DLV-proposal-handoff (rules fix rewrites code spans; the `target` field by the manual sweep); plain-text quotes stay |

Not rewritten, resolving through the alias: completed spec bundles outside `feedback/` (`SPEC-*`, `PLAN-*`, `REC-*`,
the two completed-bundle `target-docs.md`) and materials under `docs/materials/` (`CAP-DOCS-document-model` §3.5
rule 5). No package source, test, guide or agent asset names the ID (`rg` over `packages`, `tools`, `guides`,
`.devkit`, `.claude`, `README.md`, `AGENTS.md`).

---

## 2. Use Cases Plan (docs/usecases/)

`UC-plan-and-hand-off-a-proposal`: `capabilities` replaces `CAP-DLV-proposal-lifecycle` with the three successors.
No scenario, step or extension changes.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

No ARCH document cites the ID. No PADR: the split is document structure under existing rules, not a lasting policy
(`decision-writing` admission). ADR files change only by the alias reference repair in section 1.3, which the spec
constitution §2 permits without a new ADR.

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

None. No rule, workflow, skill or CLI changes.

---

## 5. System Before & After Comparison (Before & After)

Before: one 567-line document, `CAP-DLV-proposal-lifecycle`, holds authoring, acceptance, briefing, handoff, prune
and a duplicate approach precondition.

After: CAP-DLV-proposal-authoring (`new`, `padr`, `check`), CAP-DLV-proposal-acceptance (`accept`, `accept-plan`,
`report`, decision boundaries) and CAP-DLV-proposal-handoff (`handoff`, composed handoff, `prune`; declares
`CAP-DLV-proposal-lifecycle` as alias). The approach precondition lives only in `CAP-DLV-delivery-workflows`.

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Domain | `DOMAIN-delivery-relationships`: only the owner ID of the handoff transformation changes (lines 7, 18, 31, 41, 46 cite §4.1); no relationship, cardinality or example changes. | Owner of the transformation statements: CAP-DLV-proposal-handoff §4.1. | Rules fix rewrites the ID; `devkit rules check docs/domain/delivery/` passes. |
| Design | `DESIGN-proposal-handoff`: only cited owner IDs change; §4.1 to §4.3 numbers stay; line 36 names §4.9 for the composed handoff; the walk-through and its source order are unchanged. | Owner: CAP-DLV-proposal-handoff §4.1 to §4.3 and §4.9. | Rules fix plus the line 36 edit; `devkit rules check docs/designs/delivery/DESIGN-proposal-handoff/` passes. |
| Operations | Unaffected: no operations document cites `CAP-DLV-proposal-lifecycle` (inbound refs list no `OPS-` source) and no symptom, route or action changes. | - | none |
