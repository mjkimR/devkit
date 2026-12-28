# [RULE-spec-format] Spec Document Frontmatter

## 1. Overview

Every capability, invariant, use case, UX, architecture, design, domain and operations document (the Living Spec kinds), proposal
and milestone starts with a YAML frontmatter block that sets `id`, `title` and `status`: without them a document cannot
be indexed, searched or referenced. The rule checks that the fields are present, non-blank strings, and that a Living
Spec status is `planned`, `active` or `retired`; the ID is checked by `RULE-id-convention`.

- **Phase and severity**: `linter`, `error`.
- **What is checked**: the targeted Markdown files under `docs/behavior/capabilities/`, `docs/behavior/usecases/`, `docs/behavior/ux/`,
  `docs/system/architecture/`, `docs/system/designs/`, `docs/system/domain/`, `docs/reference/operations/`, `docs/direction/invariants/`, `docs/work/proposals/` and `docs/work/roadmap/`,
  and under the same directories (except `work/proposals/`) of each namespace docs root (`docs/packages/<name>/`,
  registered in `[[tool.docs.namespaces]]`), and under those Living Spec and roadmap directories of every docs root's
  `_archive/`, checked as their logical directory, even when they declare no ID. Architecture documents get the
  frontmatter, `id`, `title` and status checks, not the formal role checks. Milestones
  (`work/roadmap/` and `_archive/work/roadmap/` of `docs/` and of a registered `docs/packages/<name>/`) also need
  `created_at` and a lifecycle `status`; `done` and `dropped` milestones are history, checked only when named as
  explicit targets.
- **What is not**: `README.md`, templates (`*-template.md`, `*_template.md`), files and directories starting with
  `.` and `materials/` directories.
- For an Adaptive workspace, set `id: SPEC-<slug>` matching the dated directory, a nonblank `title`,
  `approach: adaptive-dev` and `status` of `active`, `paused`, `returned` or `completed`. The body may be empty.
- For a neutral proposal, use `PROP-<slug>/proposal.md` under the global or namespace proposals directory.
  Set the matching ID, title, English summary, creation date, `status: queued` and `approach: unassigned`.
  Write nonempty Request and Rationale sections.
- Keep workflow fields, task kind, effort, plans, tasks, reconciliation, blueprints and reserved workflow records
  out of both. If the rule reports `invalid workspace`, compare the retained source before repairing it by hand.
  The fix leaves conflicting anchors unchanged. An omitted approach keeps legacy handling.
  If only a conflicting record is targeted, check the anchor beside it before changing that record.
- **The `namespace` field**: checked on proposal and spec anchors when they set it.
  Current anchors are checked when targeted, a completed spec or valid returned Adaptive attempt only
  when named as an explicit target; a run that targets `.devkit/config.toml` checks every current anchor not matched
  by `[rules] exclude`, since a change to the registry can invalidate them.
- **The `planning_effort` and `dev_effort` fields**: checked in proposal anchors (`docs/work/proposals/PROP-<slug>/proposal.md`
  and `docs/work/proposals/PROP-<slug>.md`) when present; each must be one of `low`, `medium` or `high`.

### Knowledge

Under `reference/knowledge/<topic>/` in any registered or global docs root, correct findings by hand.
Omit `area`, `status`, `entrypoints` and `reconcile_id`.
A package named `materials` follows these checks too. The reserved topic `materials` gets a path finding only.

1. Set `id`, `type`, `title`, `summary` and a nonempty `when` list of situations in English.
2. Keep every optional field in English, including each expression in `terms`.
3. Put translations on `Equivalent:` lines in the body.
4. Use `# [<ID>] <Title>` matching the header.
5. For a page choose `concept`, `method`, `pattern`, `standard` or `case`.
6. For `glossary.md` use `glossary` and write at least one `## <English name> {#<key>}` entry.
7. Give each entry one English `Definition:` line and one or more English `When:` lines.
8. If an entry has alternate English expressions, write one per `Terms:` line.
9. Below each claim or group, write one row per source with five nonblank, pipe-free cells.

```text
Evidence: https://example.org/guide | Placement | unversioned | 2024-02-29 | Top-left coordinates only
```

Use an absolute HTTP(S) URL with a host or a backticked material ID.
Give the passage, revision or `unversioned`, date checked and limits.
Verify each claim against its passage by hand. The check validates the rows without fetching the sources.

## 2. Cause of Violation

- A file without a frontmatter block (`---` on the first line, closed by `---`), fixable: `document has no YAML
  frontmatter block (--- ... --- on the first line)`.
- A malformed block (never closed, invalid YAML, duplicate keys, or not a mapping): `frontmatter is malformed:
  <reason>`.
- A missing or blank `id`, `title` or `status`, fixable (an `id` only where the path derives it, see Remediation):
  `frontmatter is missing the required field '<name>'`.
- One of them that is not a string (quote a value such as `id: "123"`): `frontmatter field '<name>' must be a string`.
- A Living Spec `status` other than `planned`, `active` or `retired` in lower case: `Living Spec status '<value>' is
  not planned | active | retired`. Fixable when the value, trimmed and in any case, is `deprecated`, `planned`,
  `active` or `retired`, written as a plain or quoted value on the `status:` line (a block scalar is set by hand); for `draft` and `proposed` the remediation names `planned` (not built yet) or `active`
  (built), chosen by hand.
- A milestone `status` other than `planned`, `active`, `done` or `dropped`: `milestone status must be planned | active
  | done | dropped`; a milestone without `created_at`, fixable: `milestone is missing created_at`.
- A `namespace` in a bundle anchor that is not a string: `frontmatter field 'namespace' must be a string`; or that
  names neither `global` nor a registered namespace: `frontmatter namespace '<value>' is not global or a registered
  namespace`. Reported at the `namespace` line.
- A `planning_effort` or `dev_effort` in a proposal anchor that is not a string in `low` | `medium` | `high`:
  `frontmatter <field> '<value>' is not one of low | medium | high` (or `frontmatter field '<field>' must be a string
  (low | medium | high)`). Reported at the field's line.

## 3. Remediation

- **Autofix**: `devkit rules fix` fills what is missing and leaves every present value alone:
  - a file without a block gets one: `id` the ID its path derives, `title` the first `# ` heading (a leading `[ID]`
    dropped), else the file stem, the kind's default status (`planned` for a Living Spec document or a milestone,
    `open` for proposal feedback, `draft` otherwise) and `created_at` today;
  - a block missing `id`, `title` or `status` (or setting it to an empty or null value) gets the same values for the
    missing fields, plus `created_at` when none of `created_at`, `created` or `date` is set;
  - a Living Spec `status` that is `deprecated`, or `planned`, `active` or `retired` written with other case or
    surrounding spaces, has only the value of its top-level `status:` line rewritten: `deprecated` to `retired`,
    the others to the lower-case value.

  The path derives the ID from the file stem, except a design bundle's `<area>/DESIGN-<slug>/design.md`
  (`DESIGN-<slug>`, also the default title), a bundle's `PROP-<slug>/proposal.md` (`PROP-<slug>`),
  `target-docs.md` (`PROP-<slug>-target`) and `feedback/<name>.md` (`FB-<name>`). Any other file under
  `docs/work/proposals/` than these, `PROP-<slug>.md` and `decisions/PADR-<name>.md` derives no ID: its missing `id` is
  reported without a fix and set by hand.

  It never touches a malformed block, a field of the wrong type, any other invalid status or a file that is not
  valid UTF-8. Review the filled-in values: the default status and a title taken from the heading are starting
  points, not decisions.
- **Legacy status and the archive**: the fix from `deprecated` to `retired` leaves the file in place;
  `RULE-id-convention` then reports its placement, and you move it into its docs root's archive with `git mv`
  in the change that set the status, repairing the links that cross the move.
- **Legacy statuses by hand**: set `draft`, `proposed` or another reported Living Spec status to `planned` when the
  document describes behavior or structure not built yet, or to `active` when it is built; a fix never guesses
  which.
- **By hand**: close the block with `---` and fix its YAML; quote a non-string value. For `namespace`, set a name
  registered in `[[tool.docs.namespaces]]` of `.devkit/config.toml`, or remove the field: a bundle without one is
  global. For `planning_effort` and `dev_effort`, set `low`, `medium` or `high`, or remove the field. Neither
  `namespace` nor the effort hint fields are fixable.

## 4. Configuration

No settings. Namespaces come from `[[tool.docs.namespaces]]` in `.devkit/config.toml`.

## 5. Exceptions

No inline suppression. Free-form notes belong in a `materials/` directory, which the rule skips; `[rules] exclude`
removes a file from every rule.

## 6. Examples

A capability (`docs/behavior/capabilities/<area>/CAP-<AREA>-<slug>.md`):

```yaml
---
id: CAP-HARN-context-pack-slicing
title: Context pack slicing
area: harness
status: active
usecases:
  - UC-init-project-docs
---
```

A use case (`docs/behavior/usecases/<area>/UC-<slug>.md`):

```yaml
---
id: UC-init-project-docs
title: Initialize project documents
area: onboarding
primary_actor: System administrator
status: active
capabilities:
  - CAP-HARN-context-pack-slicing
---
```

## Formal roles

Formal design/domain/operations require nonempty string id/title/status and a double-quoted English summary. Status is the Living Spec status (`planned`, `active` or `retired`). Reject proposal, decomposed_from, depends_on, milestone, supersedes and superseded_by; OPS also rejects area (a design's or domain document's area is checked against its area directory by `RULE-id-convention`), and DOMAIN/OPS also reject entrypoints. Parent-owned support (every file of a design bundle but its `design.md`, every file under a domain or operations `{ID}/artifacts/`) is out of scope, valid or not: `RULE-id-convention` checks it, and the fix never gives it an ID. Missing fields use existing deterministic fixes; a design bundle's `design.md` derives its ID and default title from the bundle directory name; invalid values are never guessed.
