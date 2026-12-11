---
id: SPEC-capability-rule-ids-non-ascii
title: Explicit ASCII IDs for capability rules with non-ASCII names
summary: Capability rules whose bold names yield no ASCII slug, such as Korean names, take an explicit {#id} suffix after the bold name that sets their rule ID, and RULE-capability-rule-ids tells the author exactly how to add one.
status: in-progress
created: 2026-12-11
related_capabilities: [CAP-DOCS-document-model, CAP-GOV-spec-rules]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-capability-rule-ids-non-ascii] Explicit ASCII IDs for capability rules with non-ASCII names

## 1. Problem Statement & Motivation

A capability rule's ID is `<CAP ID>#<slug>`, derived from its bold name by folding to ASCII and dropping every other
character (`CAP-DOCS-document-model#rule-slug`). A Living Spec written in another script gets no ID at all: a consumer
game whose capabilities are written in Korean has 391 rules whose names yield an empty slug and 2 more whose names
keep only digits and collide, about 393 `RULE-capability-rule-ids` errors. The only remedy today is translating every
rule name into English, so that consumer parks the rule at `hygiene`, and its rules cannot be cited, resolved,
linked to tests or traced.

The fix must keep every existing ID byte-for-byte, resolve a rule the same way everywhere an ID is consumed (rule
citations, `devkit docs resolve`, `refs` and `show`, `RULE-document-reference`, contract test markers, decision
traces, hygiene notices, evidence reports) and tell an agent exactly how to fix a non-ASCII rule.

### Design choice

Option (a), an explicit ASCII ID written right after the bold name: `1. **장비 강화** {#equipment-upgrade}: ...`.
The `{#id}` suffix sets the rule's ID in place of the derived slug; `RULE-capability-rule-ids` requires one when the
derived slug is empty and names it as a fix for a shared slug. Rejected:

- (b) Unicode slugs (CAP-X#장비-강화): every consumer would need one Unicode normalization (NFC versus NFD input,
  case folding, Hangul decomposition under the current NFKD step, confusable and full-width forms), mixed-script
  names that derive an ASCII slug today (`HP 회복` gives `hp`) would change their IDs, and the ID would change
  whenever a localized name is reworded. The fragment grammar `[a-z0-9]+(-[a-z0-9]+)*` that pytest marker strings,
  citation checks and agents rely on would widen.
- (c) both: two grammars for one identity, with the costs of (b) and no case that (a) leaves unsolved.

The explicit ID is a plain ASCII token an agent can type, search and pass on a command line, and it stays stable when
a localized rule name is reworded. Its cost is a one-time edit per non-ASCII rule, which the error message spells out.

## 2. User Stories

- **US-1**: As an agent maintaining a Living Spec written in Korean, I want to give each rule a short ASCII ID so
  that its rules can be cited, resolved and linked to tests without translating their names.
- **US-2**: As an agent reading a `RULE-capability-rule-ids` error, I want the message to state the exact syntax to
  write so that I fix the rule in one edit.
- **US-3**: As a maintainer of an English Living Spec, I want every existing rule ID unchanged so that no citation
  breaks.

## 3. Non-Goals

1. **Scope Excluded**: Unicode letters in rule IDs or citation fragments; the fragment grammar stays
   `[a-z0-9]+(-[a-z0-9]+)*`.
2. **Scope Excluded**: an automatic fix that writes explicit IDs (no transliteration); the rule stays not fixable.
3. **Scope Excluded**: rule aliases. An explicit ID is the rule's one ID; changing it, or adding it to a rule whose
   derived slug differs, changes the ID as a rename does.
4. **Scope Excluded**: explicit IDs on anything other than capability rules (headings, bullets, other kinds), and
   requiring an explicit ID on a rule whose derived slug is valid and unique.
5. **Scope Excluded**: migrating the consumer game's documents; this change ships the syntax and the guidance.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] An explicit ID sets the rule ID
- **Given** the capability CAP-A-x holding `1. **장비 강화** {#equipment-upgrade}: text`
- **When** the document is parsed and `RULE-capability-rule-ids` checks it
- **Then** the rule's name is `장비 강화`, its slug `equipment-upgrade`, `lookup_rule` of CAP-A-x#equipment-upgrade
  returns it and the rule reports no violation; an explicit ID also replaces a valid derived slug
  (`1. **Name** {#other}` has the slug `other`)

### [AC-02] Every consumer resolves the explicit ID
- **Given** the rule of AC-01 and a current document citing it as CAP-A-x#equipment-upgrade in a code span
- **When** `RULE-document-reference` checks the citation, the index lists the rule's incoming citations and a decision
  trace names the rule by its bold name (`the **장비 강화** draft`)
- **Then** the citation reports nothing, the incoming citations hold it and the trace resolves to
  CAP-A-x#equipment-upgrade

### [AC-03] Derived IDs are unchanged
- **Given** rule names without an explicit ID, including the existing slug cases and the mixed-script name `HP 회복`
- **When** they are parsed
- **Then** each slug equals the current derivation (`hp` for `HP 회복`), and `devkit rules check` on this repository
  reports no new violation

### [AC-04] A name without an ASCII slug reports the exact fix
- **Given** `1. **장비 강화**: text` with no explicit ID
- **When** `RULE-capability-rule-ids` checks it
- **Then** it reports one non-fixable error at that line, message `rule name '장비 강화' yields no ASCII slug for a
  rule ID`, whose remediation names the edit `**장비 강화** {#<id>}` right after the bold name, the ID grammar
  (lower-case ASCII letters and digits joined by single `-`, unique in the document) and the resulting citation
  CAP-A-x#<id>

### [AC-05] A malformed explicit ID is reported
- **Given** `1. **장비 강화** {#Equipment_Upgrade}: text`
- **When** the document is parsed and `RULE-capability-rule-ids` checks it
- **Then** the rule has no ID (empty slug, so no citation resolves to it) and the rule reports one non-fixable error,
  message `explicit rule ID '{#Equipment_Upgrade}' is not a valid slug ([a-z0-9] words joined by '-')`, whose
  remediation suggests `{#equipment-upgrade}`

### [AC-06] Shared slugs count explicit IDs
- **Given** two rules of one document whose IDs, derived or explicit, are equal
- **When** `RULE-capability-rule-ids` checks it
- **Then** it reports `rule ID <CAP ID>#<slug> is shared with the rule at line <n>` at each of them, and the
  remediation names renaming one rule or giving one an explicit `{#<id>}`

### [AC-07] The suffix position is exact and markers follow it
- **Given** the items `1. **이름** {#name-a}: [planned] text`, `1. **이름**{#name-b} text`, `1. **이름**: {#name-c}
  text` and `1. **이름**` followed by the code span `{#name-d}`
- **When** they are parsed
- **Then** the first rule has the slug `name-a` and the marker `planned`, the second the slug `name-b`, and the last
  two have no explicit ID (empty slug); a cached parse in the memo keeps the explicit ID, and a memo of the previous
  format is rebuilt

### [AC-08] The contract and guidance describe the syntax
- **Given** `CAP-DOCS-document-model`, `CAP-GOV-spec-rules`, the `RULE-capability-rule-ids` guide, the
  `capability-writing` instruction, the capability template, the `RULE-document-reference` guide and a decision that
  supersedes in part `ADR-capability-rule-ids`
- **When** a reader looks up how rule IDs are formed and fixed
- **Then** each states the `{#id}` suffix, where it is written, its grammar, that it replaces the derived slug and
  when `RULE-capability-rule-ids` requires it, and `devkit rules check` passes on them
