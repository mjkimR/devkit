---
id: PADR-blockers-extension-point
title: Blockers extension point
summary: For surfacing workflow blockers in a workflow-neutral devkit-docs, we add a typed devkit.docs.blockers entry-point group called only by area --blockers, to keep blockers out of show and list output and devkit-docs free of devkit-spec, accepting a third overlay group.
proposal: PROP-area-status-rollup-and-adr-traces
status: draft
created_at: 2026-12-09
---

# [PADR-blockers-extension-point] Blockers extension point

## 1. Context & Problem Statement

Blocking work (open feedback that blocks, proposals waiting on unfinished prerequisites) is delivery state that
devkit-spec owns. devkit-docs MUST NOT import devkit-spec (`ARCH-05-2-components`), and delivery state reaches
`devkit docs` only through the `devkit.docs.status_overlay` and `devkit.docs.active_work` groups
(`ADR-active-work-overlay`). Active-work items carry no blocker data and attach to `show` and `list --active-work`,
whose filter would then also select blocked documents.

## 2. Decision Drivers

- devkit-docs stays workflow-neutral and imports nothing from devkit-spec.
- Existing `show` and `list --active-work` output and filtering stay unchanged.
- Typed items (severity, summary, source), not text fields.
- A failed provider warns and never fails the command.

## 3. Considered Options

- **A. New typed group `devkit.docs.blockers`, called only by `area --blockers`** (selected): isolated contract and
  cost; a third group in the architecture text.
- **B. A `blocker` kind or field on active-work items**: no new group, but changes `show` and `list --active-work`
  output and filter semantics.
- **C. A text `blockers` field through `devkit.docs.status_overlay`**: no new group, but untyped and paid on every
  `list` call, the option `ADR-active-work-overlay` already rejected for work.
- **D. Keep blockers out of devkit-docs**: no change, but the rollup cannot show them.

## 4. Decision Outcome

Chosen option: A, because it keeps the workflow-neutral and unchanged-output drivers and follows the typed-group
choice of `ADR-active-work-overlay`.

- devkit-docs defines `devkit.docs.blockers` and calls its providers only for `area --blockers`. → `CAP-DOCS-document-lookup` the **Blocker providers** and **Area blockers opt-in** drafts (MUST)
- A failed provider is left out with a `DOCS_OVERLAY_FAILED` warning; skipped sources are a notice. → `CAP-DOCS-document-lookup` the **Blocker provider failure isolation** and **Blocker skipped sources** drafts (MUST)
- devkit-docs reads no blocker state itself when no provider is registered. → `CAP-DOCS-document-lookup` the **No blockers without a provider** draft (MUST)
- devkit-spec's provider lives in `devkit_spec.features.scope`, beside the active-work provider. → `CAP-DLV-proposal-planning` the **Blocker sources** draft (MUST)

## 5. Consequences

- Positive: blockers are visible per area without changing existing lookup output.
- Negative: `ARCH-04-1-ecosystem-boundaries` and `ARCH-05-2-components` name a third group; `DOCS_OVERLAY_FAILED`
  covers three groups.
- Follow-up: another consumer of blockers (for example `show`) would extend this group's callers, triggered by a
  recurring need to see blockers outside an area rollup.

## 6. Confirmation

`RULE-architecture` (no devkit-docs import of devkit-spec); provider-failure tests; the restating rules of Decision
Outcome.
