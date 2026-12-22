---
id: PROP-adaptive-decision-tracking-target
title: Target Living Spec Structure for PROP-adaptive-decision-tracking
status: draft
proposal: SPEC-adaptive-decision-tracking
created_at: 2026-12-22
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
  - file: docs/development/reference/adaptive.md
  - file: docs/usecases/delivery/UC-advance-an-idea.md
---

# [Blueprint] Adaptive decision tracking

## 1. System Capabilities Plan

### `CAP-DLV-adaptive-development`

1. **Optional choice links**: The Host MAY link a choice to a specific assumption or earlier decision
   in existing free-form notes or project decisions.
2. **Dependent choices**: WHEN asked for impact or when evidence challenges a premise, the Host MUST
   report every current choice explicitly linked to that premise in the examined records, with its
   source, the premise reference and a reason to reconsider it.
3. **Possible matches**: WHEN reporting impact, the Host MUST distinguish possible prose matches
   and indirect relationships from confirmed direct links.
4. **Review limits**: WHEN reporting impact, even with no confirmed links, the Host MUST identify
   the sources examined, unresolved references and coverage limits.
5. **Read-only impact review**: The review itself MUST leave decisions, records, work status and
   queues unchanged without starting or reopening work.

In “Product notes and resume”, explain what qualifies as a direct link. The choice must explicitly
depend on a premise identifiable from its source and a unique local label or passage. Treat missing,
ambiguous, conflicting or stale references as unresolved until verified. Preserve the existing
checkpoint headings, ownership and resume checks. Require no workspace or new record.

## 2. Use Cases Plan

Extend `UC-advance-an-idea` at steps 3a and 4c with the shared import-duration example.
Given retained choices, a fresh Host can report both direct dependents, separate a possible
match, disclose broken references and leave the unrelated choice and work untouched.
Exercise the same review on request during immediate work without a workspace.

## 3. Architecture & Decision Impact

- **Design**. The Adaptive skill owns the reading procedure. Verify its entry and resume paths
  against the example. No command reads or writes a link format, so the extension and kernel
  files of `DESIGN-adaptive-extension-schema` stay unchanged.
- **Domain**. Existing choices, assumptions and source references in
  `CAP-DLV-adaptive-development` retain their identities and lifetimes. Directness describes
  the evidence for the report. Check duplicate labels across sources to exclude false matches.
- **Operations**. A broken link limits a report. The Host discloses that gap under the capability
  without routing it to another action owner. Verify with an inaccessible note.
- **Architecture**. The Host still interprets Adaptive guidance under `ARCH-05-2-components`.
  Check the diff for unchanged command, package and deployment boundaries under
  `ARCH-05-1-containers` and `ARCH-07-deployment`. No existing decision or approval changes.

## 4. Development Conventions & Governance

In `docs/development/reference/adaptive.md`, show optional source references and a bounded
impact report, with a zero-match example. Link the capability for guarantees.

## 5. System Before & After Comparison

Current notes preserve alternatives and reopening conditions. The Host can also identify
the choices that explicitly depend on the same premise and explain what it could not verify.
