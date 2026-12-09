---
id: SPEC-docs-compress-sweep
title: Documentation compression and split from the code-sweep docs audit
summary: Removes duplicated, stale and filler text from agent-read documents, fixes lists that drifted from the code, and moves situational sections of skills and mixed-subject capabilities into their own documents.
status: in-progress
created: 2026-12-09
related_capabilities:
  - CAP-HARN-agent-guidance
  - CAP-DOCS-document-model
  - CAP-DLV-project-policy
  - CAP-DLV-delivery-workflows
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-docs-compress-sweep] Documentation compression and split from the code-sweep docs audit

## 1. Problem Statement & Motivation

The documents agents read most (bundle skills, references, playbooks, instructions, roles, constitutions, the root
`AGENTS.md` and the Living Spec capabilities) carry duplicated rules, lists that drifted from the code, leftover
change-record sentences and situational sections loaded on every run. Every subagent rereads them, so each redundant
line costs many times. A code-sweep compress and split audit (main 7defb5288, right after the docs-drift sweep) found
136 candidates; three independent verifiers passed, adjusted or refuted each. `materials/findings.md` holds every
finding (IDs C, K, P, S, DB, BS, DA, DP, RC, DG, SP), the verifier verdict sections with their guards and corrected
scope, the refuted list, the overlaps and the required application order. Where the findings file says "text in
report", the stated intent and the verifier guards govern; write the replacement yourself and keep every fact.

### Decisions (Do not re-ask; decided by: user, "as recommended")

1. **Accuracy fixes, all**: fix every drifted or wrong statement the verifiers passed or adjusted (RC1, RC2, RC3, C1
   with role-overlay.md:22, P1a including the "01 §" citations in source docstrings, P1b, DB1, DB2, DB4 folded as
   adjusted, DG1, DG2, DG6, DA16 naming the four composed playbooks, DP1 and every additional lost link label the
   verifier listed, DA1 parentheticals restored as section links). Lists that track the code become the stable rule
   plus a pointer to the source (RC1, RC3, DG11, DG12 counts dropped, RC17 with its dangling references fixed).
   DB3: option B, add the missing slug steps (U+2019 and other non-ASCII dropped, `-` trimmed at both ends) to
   `capability-writing` and the capability template.
2. **Deduplicate to one canonical place, all verified findings**, applying each verifier guard (keep every fact,
   rule anchor, MUST/SHOULD, ADR citation and warning that exists only in the copy; move such facts into the canonical
   place first). Update a contract test only where the finding says a pinned phrase moves; never weaken what it
   asserts. DA15/DP6: the pointer keeps "MUST NOT ... prompt for it". Duplicates between independently installed
   bundles stay (C5 not applied; DA18 refuted). RC20 and DA12 become the same one-line pointer.
3. **Splits, recommended set**: BS1 (spec-orchestrate waves to `references/waves.md`), BS3 (spec-sync formal
   document maintenance to `references/formal-documents.md`), BS4 (review-loop §6 to `references/lens-fan-out.md`),
   BS5 (app-uiux Impeccable session to its own reference), BS6 (proposal rejection procedure to the `spec` skill's
   `references/proposal-rejection.md`, including the runtime advisory text in `governance/usecases/hygiene.py:77`);
   SP1 (a new documents-area capability with slug `docs-bundle` after RC2; the `authoring` paragraphs stay in CAP-HARN), SP3 folded into
   `CAP-DLV-project-policy`, SP4 (a new delivery-area capability with slug `backlog-and-milestones`, RC13 applied inside it), SP5 (move the
   CAP-HARN-unique verification facts into `CAP-DLV-delivery-workflows` §4.8 first, then pointers). Not split: SP2
   (deferred: the draft PROP-host-only-delivery-model plans edits in the same lines), BS2 and BS7 (kept together).
4. **Always-loaded text**: root `AGENTS.md` Packages becomes one line pointing to the root README; the Agent-First
   Design bullets reduce to the three named documents; spec and adaptive constitution duplicates (P5, C3) go. The
   docs-pointer guidance fragment stays (DB16 not applied).

## 2. User Stories

- **US-1**: As an agent loading bundle assets, constitutions and the root `AGENTS.md`, I want each rule stated once
  and accurately, so that I spend fewer tokens and act on no drifted list.
- **US-2**: As an agent reading a capability or skill, I want situational sections in their own documents with a
  read condition, so that every run loads only what it needs.

## 3. Non-Goals

1. **Refuted or deferred findings stay**: P4, DB5, DB6, DB10, DB14, BS2, BS7, DA18, C5, SP2, DB16.
2. **No behavior change**: only text, docstrings and the hygiene advisory wording change; test edits only follow a
   moved or reworded pinned phrase and keep every assertion.
3. **No edit to an accepted decision's meaning**: ADR changes are limited to editorial trace retargeting to the new
   canonical IDs or sections. No restyling or Korean copyediting; no line joining.

## 4. Acceptance Criteria & Behavioral Contracts

The findings IDs below refer to `materials/findings.md`; "applied" means applied with every verifier guard of its
verdict section.

### [AC-01] Accuracy fixes are applied
- **Given** the drifted or wrong statements of Decision 1 (RC1, RC2, RC3, C1 with `role-overlay.md`, P1a, P1b, DB1,
  DB2, DB3 option B, DB4, DG1, DG2, DG6, DG11, DG12, RC17, DA1, DA16, DP1 and the extra lost link labels)
- **When** the sweep lands
- **Then** each is applied with its guard, and `git grep -n "01 §"` over the bundle sources and the source files
  named by P1a prints no line
- **And** the lost link labels the verifiers listed read as a named reference again, each still linking its ID

### [AC-02] Duplicates have one canonical place
- **Given** the passed and adjusted deduplication findings (C, K, P, S, DB, DA, DP, RC, DG; Decision 2)
- **When** a copy is reduced to a pointer or deleted
- **Then** every fact, rule anchor, MUST/SHOULD, ADR citation and warning that existed only in the copy exists in
  the canonical place, and RC20 and DA12 read as the same one-line pointer
- **And** a contract test whose pinned phrase moved asserts the same or a stronger condition, recorded as a scope
  extension

### [AC-03] Bundle asset splits
- **Given** BS1, BS3, BS4, BS5 and BS6
- **When** each section moves to its new reference
- **Then** the source keeps a one-line pointer with the read condition, each inbound link and anchor names the new
  reference, and the moved text keeps every fact
- **And** the `SPEC_PROPOSAL_REJECTED_PENDING` advisory of `governance/usecases/hygiene.py` names the `spec` skill's
  `references/proposal-rejection.md`, with its test asserting that text

### [AC-04] Capability splits
- **Given** SP1, SP3, SP4 and SP5 (after RC2 and RC12)
- **When** the sections move
- **Then** the new capabilities CAP-DOCS-docs-bundle and CAP-DLV-backlog-and-milestones exist with frontmatter, entrypoints and use
  case links, the feedback capture policy is part of `CAP-DLV-project-policy`, and the `CAP-HARN-agent-guidance`
  unique verification facts are in `CAP-DLV-delivery-workflows` §4.8
- **And** every inbound `ID#anchor` citation, test contract marker and ADR trace names the new canonical ID or
  section, and `uv run --frozen devkit rules check` and `uv run --frozen devkit docs evidence --strict` exit `0`

### [AC-05] Always-loaded text shrinks
- **Given** Decision 4
- **When** the sweep lands
- **Then** the root `AGENTS.md` Packages section is one line pointing to the root README, its Agent-First Design
  section names the three documents without the "in short" bullets, the P5 and C3 constitution duplicates are gone,
  and the docs-pointer guidance fragment is unchanged
- **And** the final report states the net line change of each always-loaded file

### [AC-06] No behavior change and refuted findings untouched
- **Given** the Non-Goals
- **When** the full verification runs on the final tree
- **Then** `just lint-check`, `just check`, `just test-affected --base 6901563f6` (with its full-mode fallback),
  `just test-dist` and `just rules-test` exit `0`, and `uv run --frozen devkit sync --check`, `generated check`,
  `rules check` and `rules check --ci --base 6901563f6` exit `0`
- **And** the lines of P4, DB5, DB6, DB10, DB14, BS2, BS7, DA18, C5 and DB16 are unchanged, SP2 is not split (other
  findings may still compress lines inside its range), and every ADR line changed only retargets a citation
