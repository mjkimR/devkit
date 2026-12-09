---
id: SPEC-docs-compress-sweep
title: Documentation compression and split from the code-sweep docs audit
summary: Removes duplicated, stale and filler text from agent-read documents, fixes lists that drifted from the code, and moves situational sections of skills and mixed-subject capabilities into their own documents.
status: planned
created: 2026-12-09
related_capabilities: []
related_usecases: []
workflow: sdd-spec-feature
---
<!-- devkit:skeleton -->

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

- **US-1**: As a developer/agent, I want to implement Documentation compression and split from the code-sweep docs audit so that system capabilities are extended.

## 3. Non-Goals

1. **Refuted or deferred findings stay**: P4, DB5, DB6, DB10, DB14, BS2, BS7, DA18, C5, SP2, DB16.
2. **No behavior change**: only text, docstrings and the hygiene advisory wording change; test edits only follow a
   moved or reworded pinned phrase and keep every assertion.
3. **No edit to an accepted decision's meaning**: ADR changes are limited to editorial trace retargeting to the new
   canonical IDs or sections. No restyling or Korean copyediting; no line joining.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] <scenario>
- **Given** <precondition>
- **When** <action>
- **Then** <expected result>
