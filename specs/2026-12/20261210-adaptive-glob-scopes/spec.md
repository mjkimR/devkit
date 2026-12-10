---
id: SPEC-adaptive-glob-scopes
title: Adaptive boundary glob scopes
summary: Adds glob pattern support to devkit adaptive boundary scopes and extension hub_only entries, keeping literal prefixes unchanged.
status: in-progress
created: 2026-12-10
related_capabilities:
  - CAP-DLV-adaptive-kernel
related_usecases:
  - UC-extend-adaptive-development
workflow: sdd-spec-feature
---

# [SPEC-adaptive-glob-scopes] Adaptive boundary glob scopes

## 1. Problem Statement & Motivation

The g-producer rebuild in g-foundation moves its dispatch boundary onto the `devkit adaptive boundary` commands of
`CAP-DLV-adaptive-kernel`. Its old `wave_boundary.py` accepted glob scopes, and its Host-only files sit at varying
depths, such as one `status.md` per material directory. Today `boundary snapshot --scope` and an extension's
`boundary.hub_only` accept only literal whole-segment prefixes and refuse every glob character with
`ARGUMENT_INVALID` or `ADAPTIVE_EXTENSION_INVALID`, so a domain bundle cannot declare `docs/materials/*/status.md` as
Host-only without listing every material directory.

This change adds one glob dialect to those two inputs. It reuses the path-pattern dialect of the rule settings
overrides of `devkit rules` (segment-wise `*`, `?` and `[...]`, `**` as a whole segment for zero or more segments),
so a devkit user writes the same pattern in both places. Literal entries keep their meaning and their stored form.

## 2. User Stories

- **US-1**: As a domain bundle author, I want `boundary.hub_only` to accept a glob such as
  `docs/materials/*/status.md`, so that `boundary audit` reports a task change to any matching Host-only file.
- **US-2**: As an adaptive-development Host, I want to snapshot a task scope as a glob and have `boundary check` and
  `boundary audit` compare it exactly, so that a scope that spans sibling directories needs one entry and no false
  overlap.
- **US-3**: As an existing user, I want my literal scopes, hub-only prefixes and stored records to keep working
  unchanged, so that adopting the new version needs no migration.

`UC-extend-adaptive-development` gains glob `boundary.hub_only` entries in the extension file it declares.

## 3. Non-Goals

1. **Scope Excluded**: globs in a check's `paths`, in `docs.ignore` or in `plan --paths`; those stay literal
   prefixes or literal paths.
2. **Scope Excluded**: changing the coordinator guidance of the `adaptive-dev` bundle (`CAP-DLV-adaptive-development`)
   that briefs a task with a literal write scope; the kernel accepts a glob, the guidance is unchanged.
3. **Scope Excluded**: moving the rules path-pattern matcher of `devkit-agt` into a shared package; `devkit-adaptive`
   does not depend on `devkit-agt`, so it carries its own implementation of the same dialect.
4. **Scope Excluded**: negation (`!pattern`), brace expansion (`{a,b}`), escapes and case-insensitive matching.

## 4. Acceptance Criteria & Behavioral Contracts

An entry is a **pattern** when it contains `*`, `?` or `[`; any other entry is a **literal** prefix as today. A
pattern **covers** a path when it matches the path or one of the path's ancestor directories, so a pattern that
matches a directory covers everything below it, as a literal prefix does.

### [AC-01] A glob scope is recorded as written
- **Given** a repository worktree
- **When** `devkit adaptive boundary snapshot --task docs-work --scope 'docs/materials/*/status.md' --scope src/`
  runs with `--format json`
- **Then** it exits `0`, the payload's `boundary.scope` is `["docs/materials/*/status.md", "src"]` and the record
  file holds `"schema": 2`.

### [AC-02] Literal scopes and records are unchanged
- **Given** a repository worktree
- **When** `boundary snapshot --task src-work --scope src/ --scope ./lib/a/../b` runs
- **Then** it exits `0`, `boundary.scope` is `["src", "lib/b"]` and the record holds `"schema": 1` with the same
  eight keys as before this change.

### [AC-03] A pattern covers matching paths and everything below them
- **Given** a recorded task scope `["src/*/core", "docs/**/status.md"]`
- **When** the task changes `src/m/core/x.py`, `src/m/n/core/x.py`, `docs/status.md`, `docs/m/n/status.md`,
  `src/.hidden/core/y` and `src/Q/Core/z`, and `boundary audit --task` runs
- **Then** `outside-scope` is reported for exactly `src/m/n/core/x.py` and `src/Q/Core/z` (one `*` matches within
  one segment, a leading `.` included; matching is case-sensitive; `**` matches zero or more segments), and the
  command exits `1` with `ADAPTIVE_BOUNDARY_VIOLATION`.

### [AC-04] A glob hub-only entry reports matching changes
- **Given** a bundle extension declaring `schema = 2` and `boundary.hub_only = ["docs/materials/*/status.md"]`, and
  a task scope `.`
- **When** `devkit adaptive extensions check` runs, and the task changes `docs/materials/m1/status.md` and
  `docs/materials/m1/notes.md` before `boundary audit --task`
- **Then** `extensions check` exits `0` with `result=pass`, `extensions show` prints the entry unchanged, and audit
  reports exactly one finding, `docs/materials/m1/status.md (hub-only)`, and exits `1`.

### [AC-05] Overlap compares patterns exactly
- **Given** two recorded task scopes
- **When** `boundary check` runs
- **Then** it reports `ADAPTIVE_SCOPE_OVERLAP` (exit `1`) for each of the pairs `src/*` and `src/a/b`,
  `docs/**/status.md` and `docs/x`, `src/*.py` and `src/[a-c]*`, and `src/*` and `.`; and reports no overlap (exit
  `0`) for each of the pairs `src/*.py` and `src/*.md`, `docs/*/status.md` and `docs/*/notes.md`, and `src/[a-c]*`
  and `src/[d-f]*`.

### [AC-06] An invalid scope pattern is refused
- **Given** a repository worktree
- **When** `boundary snapshot` gets a `--scope` of `src/**x`, `/abs/*`, `../*`, `src/./*`, `src//*`, `src\*`, `a:*`
  or `src/[ab`
- **Then** it exits `2` with `ARGUMENT_INVALID` and a message naming the entry and the reason, and writes no record.

### [AC-07] An invalid hub-only pattern is an extension finding
- **Given** a bundle extension declaring `schema = 2` and `boundary.hub_only = ["docs/**x"]`
- **When** `devkit adaptive extensions check` runs
- **Then** it exits `1` with an `ADAPTIVE_EXTENSION_INVALID` finding at `boundary.hub_only[0]` naming the reason.

### [AC-08] Stored records stay readable and versioned
- **Given** boundary records under the common Git directory
- **When** `boundary list` runs
- **Then** a schema 1 record of literal prefixes and a schema 2 record holding a pattern are listed; a schema 1
  record whose scope holds a glob character, a schema 2 record without a pattern and a record of any other schema
  are each warned `ADAPTIVE_BOUNDARY_RECORD_INVALID` and skipped.

### [AC-09] A pattern needs extension schema 2
- **Given** a bundle extension declaring `schema = 1` and `boundary.hub_only = ["docs/*/status.md"]`
- **When** `devkit adaptive extensions check` runs
- **Then** it exits `1` with an `ADAPTIVE_EXTENSION_INVALID` finding at `boundary.hub_only[0]` saying the pattern
  needs `schema = 2`; the same entry in the project table `[tool.devkit-adaptive.boundary]`, which has no `schema`, is
  accepted.

## 5. Assumptions

- The `path` of a rule settings override of `devkit rules` is the dialect devkit already uses for
  workspace-relative path patterns; it is the reference dialect. Both implementations refuse the same malformed
  patterns, and `devkit-adaptive` also refuses an unclosed `[`, so that overlap can be decided exactly.
- A trailing `/` is dropped from a pattern as from a literal prefix; a `.`, `..` or empty segment is refused in a
  pattern because a pattern is never normalized lexically.
- Invalid patterns reuse the existing code of each input (`ARGUMENT_INVALID`, `ADAPTIVE_EXTENSION_INVALID`), whose
  message names the entry and the reason; a new code would add no information.
- `ADR-adaptive-extension-points` makes extension schema 1 a published contract whose change needs a new schema
  version, so a bundle extension with a `boundary.hub_only` pattern declares `schema = 2` (schema 1 plus patterns),
  as a boundary record holding a pattern is schema 2; a kernel that reads only schema 1 then refuses it by version.
- Changing `CAP-DLV-adaptive-kernel#literal-scope` from "only literal" to "literal when no glob character" evolves the
  capability's own contract under this approved spec; no ADR fixes literal-only scopes, so no ADR is required.
