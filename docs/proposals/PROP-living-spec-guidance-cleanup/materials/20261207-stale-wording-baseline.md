---
id: MAT-stale-wording-baseline
created_at: 2026-12-07
---

# [MAT-stale-wording-baseline] Stale Living Spec wording baseline

Head: `fee7742bf` (base `6862c59bb` plus the Planning start commit). All five dependencies and siblings were still in
Planning, so most counts below fall when they land; Development repeats the scan at its own head after the
`depends_on` proposals integrate and treats this table only as a baseline.

Pattern counts per surface (`rg -c`, summed):

| Pattern | spec bundle | docs bundle | adaptive bundle | `docs/development/` | glossary | `devkit-docs` README | others owned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `[planned: ` | 3 | 12 | 0 | 0 | 0 | 0 | 0 |
| `[review]` | 2 | 3 | 0 | 0 | 0 | 1 | 0 |
| `RULE_REVIEW_TESTED` | 0 | 1 | 0 | 0 | 0 | 1 | 0 |
| `settle-conflicts` | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| `implemented` or `unverified` | 19 | 1 | 30 | 1 | 1 | 1 | 0 |
| `current-state` or `current state` | 4 | 2 | 5 | 0 | 0 | 0 | 0 |

"Others owned": `docs/README.md`, `docs/proposals/README.md`, `guides/INSTALL_GUIDE.md`, `ARCH-05-2-components`,
`UC-keep-the-living-spec-consistent`. Most `implemented`/`unverified` hits in the adaptive and spec bundles are the
ordinary words for verification results ("report ... as unverified"), not rule-status tokens; only the rule-status uses
change.

Status-specific hits outside the counts:

- `docs/steering/glossary.md` **Rule status** lists `implemented`, `unverified`, `planned`, `partial`, `review`.
- `packages/devkit-docs/README.md` lines 9-10 and 68 name the `review` status, the `[review]` marker and
  `RULE_REVIEW_TESTED`.
- Docs bundle seed: seven `docs/architecture/ARCH-*.md` files carry `status: draft`, and `docs/architecture/README.md`
  documents `status: active # draft | active | deprecated`.
- Adaptive bundle `skills/adaptive-dev/references/documents.md` items 6 and 10 hold the "marked agreed" shared
  interface note and the unimplemented-behavior defect check; `CAP-DLV-adaptive-development` restates them in rule 16
  and the Product notes section; `UC-advance-an-idea` step 5b5 restates the note.
- `ADR-planned-direction-placement` clause 9 keeps adaptive development without planned markers.

Supersession: `devkit rules check docs/decisions/` reports no finding at this head (`RULE-decision-supersession`
enforces reciprocal `supersedes`, `superseded_by` and "Superseded in part by" pointers with statement text).
