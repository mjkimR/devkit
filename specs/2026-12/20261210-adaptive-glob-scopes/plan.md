---
id: PLAN-adaptive-glob-scopes
spec: SPEC-adaptive-glob-scopes
---

# Technical Plan: `SPEC-adaptive-glob-scopes` Adaptive boundary glob scopes

## 1. Constitution & Invariant Review

- `CAP-DLV-adaptive-kernel#literal-scope` states that scope comparison uses literal prefixes only. It changes from
  "only literal" to "literal for an entry without a glob character", and a new rule `Glob scope` states the pattern
  semantics; no ADR fixes literal-only scopes (`ADR-adaptive-extension-points` and `ADR-adaptive-kernel-recast` name
  the boundary records and the `boundary.hub_only` extension point, not the entry syntax), so no ADR is needed.
  `ADR-adaptive-extension-points` does require a new extension schema version for a change of the published schema
  1, so a bundle extension that uses a `boundary.hub_only` pattern declares `schema = 2`; schema 1 is unchanged.
- `ARCH-05-2-components`: the shared dialect goes to the package-level technical helper
  `devkit_adaptive/utils/patterns.py`, which imports no feature; `boundary` and `extensions` both use it, so no new
  feature edge is added and `.devkit/architecture.toml` is unchanged. `devkit-adaptive` must not import `devkit_agt`
  (not a dependency), so the rules matcher is reimplemented, not imported (`SPEC-adaptive-glob-scopes` non-goal 3).
- `ARCH-08-1-agent-output` and `CAP-ADV-agent-advisory-protocol`: no new code or output line; refusals reuse
  `ARGUMENT_INVALID` and `ADAPTIVE_EXTENSION_INVALID` with a message naming the entry and reason.

## 2. Architecture Overview & Impact

| Component | Change |
| --- | --- |
| `devkit_adaptive/utils/patterns.py` (new) | The dialect: `is_pattern`, `validate`, `covers`, `intersects` |
| `features/boundary/services/scope.py` | `normalize` accepts a valid pattern as written (trailing `/` dropped); `covered` and `overlapping` dispatch literal entries to the unchanged whole-segment prefix logic and any pattern to `utils.patterns` |
| `features/boundary/models/record.py` | Writes schema 1 when every scope entry is literal, schema 2 when one is a pattern; reads both with the consistency check of `SPEC-adaptive-glob-scopes` AC-08 |
| `features/extensions/models/schema.py` | Reads extension schema 1 and 2; `boundary.hub_only` entries: a pattern is validated and kept under schema 2 and in the project table, refused under schema 1; a literal is normalized as today. Check `paths` and `docs.ignore` keep the literal-only `prefix` |
| `features/boundary/services/audit.py`, `usecases/check.py` | No code change: they call `covered` and `overlapping` |

Audit (`outside-scope`, `hub-only`) uses `covered`; check uses `overlapping`; snapshot validates and records. `plan
--task` reads changed paths only and is unaffected.

## 3. Component & Interface Design

The dialect is the rule settings override `path` dialect of `devkit rules` (`validate_pattern` and `match_path` of
`devkit_agt.features.rules.models.settings`):

- A pattern is a `/`-separated, worktree-relative string; it is split into segments. `**` must be a whole segment and
  matches zero or more segments; any other segment matches exactly one path segment with `fnmatch.fnmatchcase`
  (`*` any run, `?` one character, `[...]`/`[!...]` a class; case-sensitive; a leading `.` is not special).
- Refused: an empty value, a leading `/`, a `\` or `:`, an empty, `.` or `..` segment, `**` inside a segment and, in
  addition to the rules dialect, an unclosed `[` (which `fnmatch` would read as a literal `[`).
- `covers(pattern, path)`: the rules segment matcher applied to `pattern + "/**"`, so a pattern covers what it
  matches and everything below.
- `intersects(a, b)`: whether some path is covered by both. Each side is a segment list ending in `**` (`.` is `**`
  alone; a literal prefix is its segments). A dynamic program over segment-index pairs treats `**` as zero or more
  segments; two ordinary segments intersect when some nonempty string without `/` matches both, decided by a product
  of their token automata (`*` loops; a literal, `?` or class consumes one character). Characters are tested only at
  the class and literal boundary points (each character of either token plus and minus one, and two outside points),
  which is exact for sets that are unions of character ranges.

```python
def is_pattern(entry: str) -> bool: ...            # contains *, ? or [
def validate(entry: str) -> str: ...               # the pattern, trailing / dropped; ValueError(reason) otherwise
def covers(entry: str, path: str) -> bool: ...     # pattern entries only
def intersects(first: str, second: str) -> bool: ...  # literal prefixes or patterns, "." included
```

## 4. Storage & State Management

The boundary record of `DESIGN-adaptive-extension-schema` keeps its eight keys. `schema` is `1` when every `scope`
entry is a literal prefix, byte-identical to today, and `2` when at least one entry is a pattern. An earlier devkit
refuses a schema 2 record as `ADAPTIVE_BOUNDARY_RECORD_INVALID` instead of misreading a pattern as a literal
directory name. The reader accepts schema 1 only without a glob character in `scope` and schema 2 only with a valid
pattern in it; no migration is needed because every existing record is schema 1 of literal prefixes.

## 5. Error Handling & Edge Cases

- Snapshot: an invalid pattern raises `ArgumentError` (`ARGUMENT_INVALID`, exit `2`) whose message names the entry and
  the reason; no record is written because validation precedes the write.
- Extension: a `boundary.hub_only` pattern in a schema 1 bundle extension is an `ADAPTIVE_EXTENSION_INVALID` finding
  naming `schema = 2`; an invalid `boundary.hub_only` pattern is an `ADAPTIVE_EXTENSION_INVALID` finding at
  `boundary.hub_only[<i>]`; `boundary audit` then reports the refused extensions and skips the hub-only comparison, as
  today.
- A pattern entry is not deduplicated against literal entries it subsumes; only identical strings collapse.
- A pattern never resolves symbolic links and never reads the file system; it is compared with Git's changed paths.

## 6. Verification & Test Plan

- Integration: `tests/integration/features/extensions/test_validation.py` (AC-07, AC-09 through `extensions check`).
- Unit: `tests/unit/utils/test_patterns.py` (validation table, matching, `**`, classes, overlap table of AC-05 both
  ways, equivalence with `fnmatch` for single segments), `tests/unit/features/boundary/test_scope.py`,
  `test_record.py` (schema 1/2 round trip, AC-08 refusals), `tests/unit/features/extensions/test_schema.py` (AC-04,
  AC-07).
- Integration: `tests/integration/features/boundary/test_snapshot.py` (AC-01, AC-02, AC-06), `test_check.py`
  (AC-05), `test_audit.py` (AC-03, AC-04), `test_list_clear.py` (AC-08).
- E2E: the fixture domain bundle declares a glob `hub_only` entry and
  `tests/e2e/bundles/adaptive_dev/test_installed_consumer.py` audits a matching change (`just test-e2e adaptive`).
- Gates: `just lint`, `just check`, `just test-affected`, `devkit rules check`, `devkit sync --check`,
  `git diff --check`.

### Design, domain and operations impact

- Design: `DESIGN-adaptive-extension-schema` changes (the `boundary.hub_only` row, the boundary record `schema` and
  `scope` rows, a pattern-dialect paragraph); owner of the formats.
- Behavior: `CAP-DLV-adaptive-kernel` rule `literal-scope` narrowed, new rule `glob-scope`, the `--scope` interface
  bullet; `docs/development/reference/adaptive.md` restates the `--scope` row.
- Domain and operations: unaffected; the change adds no domain term beyond the pattern dialect, no deployment,
  runtime state or operational procedure.
- Architecture: `docs/architecture/ARCH-05-2-components.md` lists the `devkit_adaptive` features and public modules;
  a package `utils/` helper is allowed by its layout section and named nowhere else, so it is unaffected.
