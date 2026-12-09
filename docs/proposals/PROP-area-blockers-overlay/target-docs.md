---
id: PROP-area-blockers-overlay-target
title: Target Living Spec Structure for PROP-area-blockers-overlay
status: draft
proposal: PROP-area-blockers-overlay
created_at: 2026-12-09
# The Living Spec files this proposal changes, one "- file: <workspace-relative path>" each;
# devkit spec scope collect reads them as future evidence once the proposal has a plan-* source.
targets:
  - file: docs/capabilities/documents/CAP-DOCS-document-lookup.md
  - file: docs/capabilities/delivery/CAP-DLV-proposal-planning.md
  - file: docs/architecture/ARCH-04-1-ecosystem-boundaries.md
  - file: docs/architecture/ARCH-05-1-containers.md
  - file: docs/architecture/ARCH-05-2-components.md
  - file: packages/devkit-docs/README.md
---

# [Blueprint] PROP-area-blockers-overlay: Target Living Spec Structure for Area Blockers Overlay for devkit docs area

This document defines the target blueprint of the Living Spec changes proposal PROP-area-blockers-overlay makes if it
is accepted, its capability rule drafts included. It represents a hypothesis plan subject to adjustment during
implementation. Upon handoff, it is copied into specs/ to serve as a baseline for plan.md boundaries and reconcile.md
targets.

---

## 1. System Capabilities Plan (docs/capabilities/)

### `CAP-DOCS-document-lookup`

**Frontmatter and summary.** `summary` adds "the provider-fed blockers overlay of `area`"; `entrypoints` adds the
blockers loader file Development creates under `packages/devkit-docs/src/devkit_docs/features/documents/services/`.
Section 1 and the In-Scope list name the blockers overlay (`devkit.docs.blockers`, its document matching and
`area --blockers`).

**New rule in section 3.8 (Area Rollup), after `CAP-DOCS-document-lookup#area-active-work`:**

1. **Area blockers**: WHERE `--blockers` is given, the rollup MUST report each blocker attached to an area document
   by the **Blocker matching** draft below, once per blocker and document, and the count of distinct blockers
   attached to at least one area document; without it, the rollup MUST NOT call a blocker provider and MUST show
   `blockers=-`.

**New section 3.9 Blockers Overlay (`area --blockers`):**

1. **Blocker providers**: WHEN `devkit docs area` given `--blockers` computes blockers, devkit-docs MUST call every
   callable registered in the entry-point group `devkit.docs.blockers`, in entry-point name order (then value), as
   `provider(root, documents)`, and read its result as blocker items, each with an `id`, a `kind` (`problem`,
   `question`, `dependency` or `feedback`), a one-line `summary`, a `source` reference and the workspace-relative
   document `paths` it targets, plus the sources it skipped, each with a reason.
2. **Blocker matching**: devkit-docs MUST attach a blocker to a document only when one of its `paths` equals the
   document's indexed workspace-relative path; one document MAY carry several blockers, ordered by blocker ID, and a
   blocker ID that several providers report is kept once, from the provider loaded first.
3. **No blockers without a provider**: WHILE no provider is registered, the blockers overlay MUST be empty and add no
   notice: devkit-docs reads no work status, envelope, feedback severity or branch for blockers itself.
4. **Blocker provider failure isolation**: IF a blocker provider fails to load, raises or returns a malformed result,
   THEN devkit-docs MUST leave that provider's whole result out, add one `DOCS_OVERLAY_FAILED` warning naming it
   (`extension: <name>`) and still apply the other providers.
5. **Skipped blocker sources reported**: WHEN a blocker provider reports skipped sources, devkit-docs MUST add one
   `DOCS_BLOCKERS_PARTIAL` notice listing each source with its reason, and the exit code MUST NOT change, also under
   `--strict`.
6. **Blockers are read-only**: computing blockers MUST NOT write a file, fetch, or create, move or delete a Git ref,
   and `show`, `list`, `resolve`, `refs`, `search` and the rules MUST NOT compute them.

**Interfaces (non-rule changes).**

- Section 4 `area` options: `--blockers` (ask the blocker providers; section 3.9).
- `AREA_SUMMARY` gains `blockers=<n>` as its last field, `-` without `--blockers`; a new line
  `[AREA_BLOCKER: <blocker ID> kind=<kind> doc=<document ID> source=<source> summary=<text>]`, one per blocker and
  area document, printed after the lines already landed (the `AREA_OPS` lines at HEAD), ordered by document ID then blocker ID. The text example adds
  `devkit docs area documents --blockers`.
- JSON row for `area`: `summary` adds `blockers` (`null` without `--blockers`); a top-level `blockers` key, `null`
  without `--blockers`, else a list of `{"id", "kind", "summary", "source", "documents"}` with `documents` the area
  document IDs the blocker attaches to, ordered by blocker ID.
- Code table: the `DOCS_OVERLAY_FAILED` row adds "`area --blockers`: a `devkit.docs.blockers` provider failed to
  load, raised or returned a malformed result", citing the rule the **Blocker provider failure isolation** draft
  becomes; a new row `DOCS_BLOCKERS_PARTIAL` `NOTICE`
  `devkit_docs.base.errors.BlockersPartialNotice`: "`area --blockers`: a blocker provider skipped sources;
  `[DETAIL]` lists `<source>: <reason>`. The exit code is unchanged, also under `--strict`."
- The `DOCS_OVERLAY_FAILED` `[FIX]` text names no group (group-neutral), so a further group needs no text change.

### `CAP-DLV-proposal-planning`

**New rules after `CAP-DLV-proposal-planning#bounded-discovery`:**

1. **Blocker sources**: devkit-spec's `devkit.docs.blockers` provider (`CAP-DOCS-document-lookup` section 3.9) MUST
   read the units and sources `CAP-DLV-proposal-planning#active-work-sources` names, select each work's source as
   `CAP-DLV-proposal-planning#one-item-per-work` does, stop and report skipped sources as
   `CAP-DLV-proposal-planning#bounded-discovery` does, and attach each blocker of a unit to the paths that work's
   active-work item carries (`CAP-DLV-proposal-planning#active-proposals`, `CAP-DLV-spec-bundles#active-spec-units`).
2. **Pending questions as blockers**: WHEN an active unit's envelopes at its selected source hold a pending question
   by `CAP-DLV-workflow-envelopes` section 4, the provider MUST report one `question` item per such question.
3. **Held units as blockers**: WHEN an active unit's envelopes at its selected source hold an unresolved problem or a
   malformed `worker` envelope by `CAP-DLV-workflow-envelopes` section 4, the provider MUST report one `problem` item
   per such envelope; IF the unit's envelopes cannot be read at that source, THEN the provider MUST report the unit as
   a skipped source.
4. **Unfinished dependencies**: WHEN an active unit's `depends_on` names an ID that is not a spec with status
   `completed` in the current checkout's document index, the provider MUST report one `dependency` item per such ID.
5. **Blocking feedback**: the provider MUST report one `feedback` item per open feedback document of the current
   checkout's document index whose `severity` is `critical` or `blocked` and whose `target` equals an indexed
   document's ID (a `#` fragment dropped) or workspace-relative path, on that document's path, and MUST NOT read
   feedback from a branch.

**Registration paragraph (non-rule change).** After the active-work registration, add: the blockers provider is
registered in `devkit.docs.blockers` as `spec = devkit_spec.features.scope.services.blockers:blockers`; it returns
`{"items": [{"id", "kind", "summary", "source", "paths"}], "skipped": [{"source", "reason"}]}`. Item IDs:
`<unit ID>:<envelope file>#<question id>` (question), `<unit ID>:<envelope file>` (problem),
`<unit ID>:depends_on:<target ID>` (dependency) and the feedback ID (feedback); `source` is `<ref>:<path>` for a
branch read, the workspace-relative path for the checkout.

---

## 2. Use Cases Plan (docs/usecases/)

No change: no use case document cites `devkit docs area` or active work at HEAD; the area rollup's consumer is the
agent reading the capability contract.

---

## 3. Architecture & Decision Impact (docs/architecture/ & docs/decisions/)

- `ARCH-05-2-components`: the entry-point group list adds `devkit.docs.blockers`; the workflow-neutral paragraph adds
  that blockers reach `devkit docs area --blockers` only through `devkit.docs.blockers`, whose provider lives in
  `devkit_spec.features.scope`; the dependency diagram edge label names the third group.
- `ARCH-04-1-ecosystem-boundaries`: the devkit-docs row names the three `devkit.docs.*` extension points.
- `ARCH-05-1-containers`: the devkit-docs/devkit-spec relation names all three groups (it names only
  `devkit.docs.status_overlay` today).
- Decision: `PADR-blockers-overlay` (promoted at handoff). No accepted ADR is superseded: `ADR-active-work-overlay`
  and `ADR-area-rollup` govern active work and the rollup's existing layers, and their follow-up names this layer.

---

## 4. Development Conventions & Governance (docs/development/ & .devkit/)

- `.devkit/architecture.toml`: `feature_dependencies.scope` adds `devkit_agt.features.workflow` (envelope hold state
  through the public module `devkit_agt.features.workflow.services.envelope`).
- `packages/devkit-spec/pyproject.toml`: a `[project.entry-points."devkit.docs.blockers"]` table.
- `packages/devkit-docs/README.md`: the `area` line and the extension-point paragraph name `--blockers` and
  `devkit.docs.blockers`.

---

## 5. System Before & After Comparison (Before & After)

| Aspect | Before | After |
| --- | --- | --- |
| `devkit docs area` layers | `--with-evidence`, `--active-work` | plus `--blockers` |
| `AREA_SUMMARY` | ends with `ops=` | ends with `blockers=` (`-` without the flag) |
| `devkit.docs.*` groups | `status_overlay`, `active_work` | plus `blockers` |
| Pending questions, problems, unfinished `depends_on` per document | read by hand from envelopes and frontmatter | `AREA_BLOCKER` lines |
| `show`, `list` | unchanged | unchanged |

---

## 6. Formal Responsibility Impact and Maintenance

| Responsibility | IDs / destination or unaffected reason | Source identity and statement owner | Action / evidence |
| --- | --- | --- | --- |
| Design (capability contracts) | `CAP-DOCS-document-lookup` (3.8, new 3.9, section 4), `CAP-DLV-proposal-planning` (rules after `#bounded-discovery`, registration) | devkit-docs loader and area layer; devkit-spec provider; one owner each: the group contract in CAP-DOCS, the sources in CAP-DLV | Development writes the drafts; tests with fake providers and a fixture repository; `devkit rules check` |
| Design (architecture) | `ARCH-04-1-ecosystem-boundaries`, `ARCH-05-1-containers`, `ARCH-05-2-components` | `.devkit/architecture.toml` and pyproject entry points; owner `ARCH-05-2-components` | edit the group lists; architecture checks |
| Domain | unaffected: "blocker" is a derived view over existing envelope, feedback and `depends_on` facts; no new persisted entity, and the sibling "active work" has no glossary term either | — | — |
| Operations | unaffected: read-only, no new configuration, deployment or runbook; the provider keeps the existing 5-second bound | — | — |
| Decisions | `PADR-blockers-overlay` | this proposal | promoted at handoff; traces become rule IDs when Development lands the drafts |
