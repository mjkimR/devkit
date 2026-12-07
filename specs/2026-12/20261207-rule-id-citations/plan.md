---
id: PLAN-rule-id-citations
spec: SPEC-rule-id-citations
---

# Technical Plan: `SPEC-rule-id-citations` Cite capability rules by rule ID across the Living Spec

## 1. Constitution & Invariant Review

None. The constitution allows a reference repair of an ADR without changing its decision, and `capability-writing`
asks for rule-ID citations. `ADR-capability-rule-ids` defines which numbered items are rules and how slugs derive;
`ADR-rule-references` makes a cited rule ID resolve and `RULE-document-reference` report one that does not. No
architecture invariant or capability rule changes.

## 2. Architecture Overview & Impact

- Target Area: Living Spec prose under `docs/` (capabilities, decisions, use cases, domain, operations, one design).
  No package source, bundle asset, test or generated file changes.
- The inventory search of `SPEC-rule-id-citations` AC-01 found 324 lines at `a825e6b28` in 77 files, plus 3 line-wrapped
  citations. They split into cross-document citations (a capability ID
  before the number) and citations inside a capability of its own rules; spec assumption 1 brings both in.
- Design, domain and operations impact: none beyond the citation text of `DOMAIN-delivery-relationships`,
  `OPS-assignment-attention-routing`, `OPS-search-mode-and-model-routing` and `DESIGN-workflow-stage-evaluation`; no
  relationship, routing row or mechanism changes, because the edit replaces a citation's address and keeps its claim.

## 3. Component & Interface Design

### Mapping procedure (every leaf)

1. Read the citing sentence and, for an ADR trace line, the clause it restates.
2. List the cited capability's numbered items with their rule IDs (the ignored helper `scratch/rules.py <CAP ID>` prints
   section, number, line, rule ID or `not a rule`, and the item's opening text), then read the candidate rules in full.
3. Choose the rule whose text states the cited clause. When the cited number names a different rule, use the content
   match and record a mismatch. When no rule states the clause, or the match is an unnamed numbered item, write the
   capability ID with a short description and no number, and record it as unresolved; never invent a slug.
4. Write `` `<CAP ID>#<slug>` `` in a code span in place of the number (and of a section qualifier that only located the
   rule). Keep the sentence's other words, punctuation and line structure; reflow only the edited paragraph lines when
   a line would exceed the file's existing width. A range or list becomes the rule IDs joined in prose ("`A#x`, `A#y`
   and `A#z`"); a range covering every rule of a section may cite the section (spec assumption 3).
5. Leave non-rule numbers alone: sections, ADR outcome clauses, `RULE-*` rules, workflow gate rules, use case steps,
   handoff items, fenced or example ordinals. Record each in the leaf report as not a capability rule citation.

### Leaf report

Each leaf writes `scratch/inventory-T-NN.md` (ignored) with one Markdown table row per inventory match:
`| file | original citation | replacement | class | note |`, class one of `converted`, `mismatch`, `unresolved`,
`excluded`. A mismatch note names the cited number's rule and the content match; an unresolved note names the clause.
The orchestrator merges the reports into the Unit's `inventory.md`.

### Wave split

Six disjoint file sets run concurrently in Wave 1 (see `TASKS-rule-id-citations`); Wave 2 is the orchestrator's merge
and verification. No shared tool runs in Wave 1, no file is generated, and `devkit sync` has nothing to write because no
bundle source changes.

## 4. Error Handling & Edge Cases

- A citation that spans two lines or names the capability only in a preceding sentence ("rule 7 there") is mapped to
  the capability the sentence names.
- A citation of a rule in a capability that has since been split or renamed resolves through the current document;
  an alias ID stays valid only as the document part (`ADR-capability-rule-ids` clause 9), so write the canonical ID.
- A rule ID inside a capability's own rule text adds an outgoing reference from that rule; that is the intended
  effect and changes no rule ID.

## 6. Verification & Test Plan

- AC-01, AC-05: the inventory search before and after, with the remaining matches compared with `inventory.md`.
- AC-02, AC-03: leaf reports and the `code-reviewer` spot check of the content mapping, mismatches first.
- AC-04: `uv run devkit rules check --ci --base a825e6b28` and `uv run devkit rules check` on each changed directory.
- AC-06: the ignored script `scratch/compare_rules.py` lists the rule IDs of every changed capability at `a825e6b28`
  and at the head and compares changed ADR frontmatter; `git diff --stat a825e6b28` shows only `docs/` and the Unit;
  `git diff --check`.
- Regression: `just test-affected --base a825e6b28`, in case a test pins document text.
