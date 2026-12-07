---
id: SPEC-rule-id-citations
title: Cite capability rules by rule ID across the Living Spec
summary: Replace capability rule citations by number in ADRs and other Living Spec documents with rule IDs, matched by the cited clause, so inserted rules no longer break citations.
status: in-progress
created: 2026-12-07
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-rule-id-citations] Cite capability rules by rule ID across the Living Spec

## 1. Problem Statement & Motivation

`ADR-capability-rule-ids` gives every named capability rule a stable ID `<CAP ID>#<slug>`, and the
`capability-writing` instruction asks authors to cite a rule by that ID, never by its number. The Living Spec still
cites rules by number in ADR trace lines, capabilities, use cases, domain and operations documents, for example
"`CAP-DLV-proposal-planning` rule 19" or "section 3.7 rule 9". A number moves when a rule is inserted, so an author who
adds a rule either breaks those citations or appends the rule out of order: `SPEC-moonshot-designer` appended five
rules for that reason. Converting the citations removes the constraint.

## 2. User Stories

- **US-1**: As an author adding a capability rule, I want no Living Spec document to cite rules by number, so that I
  can insert the rule where it belongs without breaking a citation.
- **US-2**: As a reader of an ADR or capability, I want each cited rule named by an ID that resolves, so that
  `devkit docs show <CAP ID>#<slug>` opens the clause the citing sentence means.

## 3. Non-Goals

1. **Scope Excluded**: history keeps its numbers: `docs/materials/**`, `specs/**` (completed specs and feedback) and
   everything outside `docs/` are unchanged.
2. **Scope Excluded**: no capability rule is renumbered, reordered, renamed or reworded, and no numbered item gains a
   bold name; the out-of-order rules of `CAP-DLV-proposal-planning` stay where they are.
3. **Scope Excluded**: no ADR decision, status, supersession or other wording changes; the edit is a reference repair.
4. **Scope Excluded**: citations of a section (`§3`, `section 3.4`), of an ADR's own outcome clauses, of a `RULE-*`
   governance rule, of a workflow gate rule, of a use case step or of an ordinal in a fenced example are not capability
   rule citations and stay as written.
5. **Scope Excluded**: no new check that rejects number citations; preventing their return is a separate decision.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] Every number citation is inventoried and classified

- **Given** the in-scope Living Spec at `a825e6b28`: `docs/` without `docs/materials/`
- **When** the inventory search `rg -n -i '\b(rules?|items?)\s+[0-9]' docs --glob '!docs/materials/**'` runs, together
  with its line-wrapped form (`rule` at a line end, the number on the next line)
- **Then** the Unit's `inventory.md` classifies every match as converted, converted with a number/content mismatch,
  unresolved or not a capability rule citation, with the file, the original citation and the replacement or reason

### [AC-02] Citations are mapped by content

- **Given** a citation of a capability rule by number, including the variants "rules 3 and 4", "rules 3–5",
  "rules 1-3", "§N rule M", "section N.M rule K", "N.M rule K", "rule M of section N" and "§N item M"
- **When** it is converted
- **Then** it names the rule whose text matches the clause the citing sentence restates, as `` `<CAP ID>#<slug>` `` in
  a code span; a range or list names each matching rule; and where the cited number points at a different rule than
  the matching content, the content match is used and the case is listed under mismatches in `inventory.md`

### [AC-03] Unmatched citations stay without a number

- **Given** a citation whose clause no current rule states, or whose target is a numbered item with no bold name
- **When** it is repaired
- **Then** it names the capability ID with a short description of the clause and no number and no invented slug, and
  `inventory.md` lists it as unresolved

### [AC-04] Every rule ID resolves

- **Given** the converted documents
- **When** `uv run devkit rules check --ci --base a825e6b28` runs
- **Then** it exits `0` and reports no `RULE-document-reference` finding and no unresolved rule ID

### [AC-05] No number citation remains

- **Given** the head after the change
- **When** the inventory search of AC-01 runs again
- **Then** every remaining match is listed in `inventory.md` as unresolved or as not a capability rule citation, and
  no other match remains

### [AC-06] Rules and decisions are unchanged

- **Given** the diff from `a825e6b28` to the head
- **When** the capability rules of every changed capability are listed at both commits and every changed ADR's
  frontmatter is compared
- **Then** each changed capability has the same rule IDs in the same order, each changed ADR has the same frontmatter,
  every changed line differs only in citation text, and no file outside `docs/` and the Unit changes

## 5. Assumptions

1. **Citations inside a capability count**: a capability that cites its own rule by number ("rule 6", "3.7 rule 9")
   cites it as `` `<own CAP ID>#<slug>` `` too, because `capability-writing` forbids number citations without an
   exception for the citing document and `CAP-DOCS-document-model` already cites its own rules by ID. The Host's count
   of about 100 covered citations that name a capability ID before the number.
2. **"Item" citations count when they point at a rule**: "§1 item 2" of a capability is a rule citation when the item
   is a named rule.
3. **A whole-section range** ("Rules 1–9 are covered by …" naming every rule of the section) may cite the section
   instead of listing every rule ID, because the section heading does not move when a rule is inserted.
