---
id: ADR-external-evidence
title: "Collect external rule evidence without inventing missing results"
summary: "For external test evidence, we merge scoped indexes, warn on unavailable tools and invalid links, and fail broken sources to keep reported statuses independent of the host, accepting a nullable status."
status: accepted
created_at: 2026-12-27
aliases:
  - ADR-evidence-source-failure
  - ADR-external-evidence-sources
  - ADR-scoped-evidence-sources
  - ADR-unavailable-evidence-source
  - ADR-warning-source-keys
supersedes: [ADR-collected-rule-evidence]
---

# [ADR-external-evidence] Collect external rule evidence without inventing missing results

## 1. Context & Problem Statement

The user chose a generic way to include evidence beyond pytest. Each project configures commands that write
the same versioned JSON index. Devkit validates and merges those indexes. The viewer adopted it for Vitest.
A source may need a toolchain irrelevant to the selected rules. Missing tools say nothing about the project, a broken writer cannot
be trusted and an invalid link disqualifies only that link. Treating all three alike either blocks useful
reports or gives a rule different statuses on different hosts.

## 2. Decision Drivers

- Only report a status when the available evidence justifies it across hosts.
- One stable code and a deterministic `[FIX]` for an agent to act on (`ARCH-08-1-agent-output`).
- Consistency with the existing collection failures (`EVIDENCE_COLLECTION_FAILED`,
  `CAP-DOCS-contract-evidence#lookup-without-collection`).

- One evidence report and one status computation, whatever runner verifies a rule.
- For the same tree, configuration and available sources, keep collection deterministic and CLI-checkable.
- Rule IDs from any source pass the same resolution as a `contract` marker
  (`CAP-DOCS-contract-evidence#validation-at-collection`).
- devkit owns no knowledge of a specific non-Python runner, so a runner upgrade never needs a devkit release.
- Agent-first output: one code per failure, a deterministic `[FIX]` (`ARCH-08-1-agent-output`).

- A report never runs a toolchain that cannot change any selected rule.
- Skipping stays sound: a skipped source can hold no evidence for a selected rule.
- The scope is validated by the shared resolution, so a typo or a renamed capability fails loudly.
- No change for a project that declares no scope (all sources run by default).

- The same tree and configuration never give a host-dependent status: a status is right or absent.
- A missing toolchain never stops a report or lookup of the evidence that could be collected.
- A broken source still fails with one code (`ARCH-08-1-agent-output`).
- The unavailable case is runner-neutral and decided by the source, which knows its own preconditions.
- `--strict` turns the degradation into a failure for a caller that needs every source (CI).

- An invalid link has one meaning and one code, whichever runner wrote it (`ARCH-08-1-agent-output`).
- A stale link never counts, so no status rests on it.
- One renamed rule never blocks the whole report: links are opt-in under `MS-living-spec-status-simplification`.
- A caller that needs every link valid (CI) still fails on it.

## 3. Considered Options

### Unavailable evidence source fails the report (ADR-evidence-source-failure)

| Option | Determinism | Cost |
| --- | --- | --- |
| A. Fail the report with `EVIDENCE_SOURCE_FAILED`, exit `2` (original selection, revised below) | Statuses are complete or absent | Evidence needs every configured source's toolchain |
| B. Warn but compute statuses as if the missing source supplied no tests | Statuses depend on the host; `--strict` alone makes it loud | A docs-only host still gets a report |
| C. Skip sources unless an option asks for them | Two report meanings to remember | Same as B by default |

### External contract evidence sources (ADR-external-evidence-sources)

| Option | Drivers | Cost |
| --- | --- | --- |
| A. Configured sources: a command per suite writes the contract index format; devkit validates, canonicalizes and merges it (selected) | All; runner-neutral | Each project writes its suite's writer (the viewer a Vitest reporter) |
| B. A built-in Vitest reader in devkit (run `vitest` and parse its output) | Couples devkit to Vitest's output, which carries no tags (`vitest list --json`) | One adapter per runner in devkit; nothing for other runners |
| C. Static scan of test sources for rule IDs | Fast, no Node | Rejected for pytest by `ADR-collected-rule-evidence` (misses forms collection sees, counts dead code); same for TypeScript |
| D. Keep pytest only | No new surface | Frontend tests cannot provide evidence |

### Evidence sources scoped by capability (ADR-scoped-evidence-sources)

| Option | Soundness | Cost |
| --- | --- | --- |
| A. Optional `capabilities` (capability IDs) per source; run a scoped source only when the selection holds one of them; a key outside the scope never counts and is reported (selected) | Enforced: an out-of-scope key never counts | One list per source, updated when its tests name a new capability |
| B. Optional `areas` matched against capability `area` | Area is free text with no registry; a typo scopes to nothing silently | Coarser, less upkeep |
| C. Optional `namespaces` | Only fits a package-per-suite monorepo; useless for this repository's global capabilities | Least upkeep where it fits |
| D. A `--source NAME` option that names the sources to run | The report's statuses depend on the caller's choice | Every caller must know the sources |
| E. Keep running every source | Sound | Every report needs every toolchain |

### Unavailable evidence source degrades the report (ADR-unavailable-evidence-source)

| Option | Determinism | Cost |
| --- | --- | --- |
| A. Unavailable (bare command not on `PATH`, or exit `69`) is a warning; rules in its scope with no counted test and no `planned` or `partial` marker get no status and count as `uncollected`; anything else still fails (selected) | Statuses right or absent | A summary bucket and a nullable status |
| B. Unavailable is a warning; statuses computed as if the source had no tests | A rule reads untested on one host and tested on another | No schema change |
| C. Fail on missing tools as well | Complete or no report | Node needed for every report and worktree |
| D. Treat every source failure as a warning | Broken writers hide behind the warning | Least code |

### Evidence source keys warn when invalid (ADR-warning-source-keys)

| Option | One code per meaning | Cost |
| --- | --- | --- |
| A. Drop each invalid, unresolved or out-of-scope source key and warn `EVIDENCE_MARKER_INVALID` per key; the report continues (selected) | Yes | A stale tag fails only under `--strict` |
| B. Keep failing with `EVIDENCE_SOURCE_FAILED` | No: a frontend link fails where a pytest link warns | One stale tag blocks every local report |
| C. A separate source warning code | No: two codes for one fact | One more code for consumers |

## 4. Decision Outcome

### Collection failure

- The first failing step stops the collection: the pytest collection first, then sources in declaration order.
  (ADR-evidence-source-failure)
- A broken source stops evidence collection. The failure names the source, includes its last 40 output lines and
  gives the declared setup hint. Lookup still returns the rule without collected statuses and warns with
  `RULE_EVIDENCE_UNCOLLECTED` and the failure code. (ADR-evidence-source-failure) →
  `CAP-DOCS-contract-evidence#lookup-without-collection`

### Runner contract

- We chose this option because it keeps one report and one status rule (single-report driver), validates every
  ID through the shared resolution (resolution driver) and leaves runner knowledge in the project
  (runner-neutral driver). (ADR-external-evidence-sources)
- A project declares evidence sources in `[tool.docs.evidence]` of `.devkit/config.toml`, each with a `name`, a
  `command` argument list, an optional `cwd`, an optional `setup` hint and an optional scope; with no source
  declared, evidence is the pytest collection alone. Every `[tool.docs]` reader checks only the shape of the
  `evidence` table; the entries are checked by `devkit docs evidence` and `devkit docs show`, so a typo in a
  source never breaks a rules run. (ADR-external-evidence-sources) →
  `CAP-DOCS-contract-evidence#evidence-sources`
- devkit runs each selected source's command without a shell after the pytest collection, in declaration order,
  capturing its output, passing a fresh temporary index path outside the workspace in `DEVKIT_CONTRACT_INDEX`
  and the workspace root in `DEVKIT_WORKSPACE_ROOT`, and deletes the files before exiting.
  (ADR-external-evidence-sources) → `CAP-DOCS-contract-evidence#source-run`
- The project writer emits the version 1 contract index with `collected`, `rules` and each test's `node`,
  `counted`, `reason` and `conditional`. It supplies IDs as written. Devkit applies shared marker validation and
  canonical resolution under `CAP-DOCS-contract-evidence#validation-at-collection` and
  `CAP-DOCS-contract-evidence#canonical-ids`. (ADR-external-evidence-sources) →
  `CAP-DOCS-contract-evidence#source-index`
- A source's counting fields are taken as written: devkit evaluates no runner mode; the source maps its own skip
  and expected-failure forms to `reason` `skip` and `xfail`. (ADR-external-evidence-sources)
- Every reported test carries the name of its source (`pytest` for the plugin's collection); a source's tests
  are sorted by node, since a runner's collection order may depend on the host; `collected` counts the items of
  every source. (ADR-external-evidence-sources) → `CAP-DOCS-contract-evidence#source-in-the-report`

### Source selection

- We chose this option because only it skips a source on the selection alone (toolchain driver) while an
  out-of-scope key never counts and is reported, so a skip can never hide evidence (soundness driver), and its
  entries resolve like any capability ID (validation driver). An entry without `capabilities` runs as today
  (compatibility driver). (ADR-scoped-evidence-sources)
- A `[[tool.docs.evidence.sources]]` entry can add `capabilities`, a non-empty array of capability IDs; each
  resolves through the shared resolution to one capability document, an alias counting as its canonical ID, and
  a malformed or unresolved value is `DOCS_CONFIG_INVALID` before any collection runs.
  (ADR-scoped-evidence-sources) → `CAP-DOCS-contract-evidence#evidence-sources`
- After the pytest collection, `devkit docs evidence` runs only the sources without `capabilities` and those
  whose `capabilities` hold a capability of its selection after `--area`; `devkit docs show` uses the
  capabilities of its rule arguments. `--uncovered` and `--status` need statuses, so they never narrow the
  routing. (ADR-scoped-evidence-sources) → `CAP-DOCS-contract-evidence#source-run`
- A key outside its declared scope never counts, so skipping a source cannot hide evidence for a selected rule.
  (ADR-scoped-evidence-sources) → `CAP-DOCS-contract-evidence#source-scope-enforcement`
- The pytest collection keeps no scope: it always runs, as `ADR-collected-rule-evidence` decides.
  (ADR-scoped-evidence-sources)
- This repository scopes the `viewer` source to `CAP-VIEW-repository-viewer`. (ADR-scoped-evidence-sources)

### Availability and failure

- The user chose to show usable evidence on a host missing a toolchain while keeping every shown status
  independent of that host. The source can signal unavailability. A broken source still fails. Strict reports
  also fail on the warning. (ADR-unavailable-evidence-source)
- A source is unavailable when its command exits `69` (`EX_UNAVAILABLE` of `sysexits.h`) or its first element is
  a bare name (no `/`) that names no executable on `PATH`; a path-like command that cannot start, a mistyped
  script path or a missing executable bit, stays broken. devkit then ignores any index it wrote, continues
  without its tests and returns one `EVIDENCE_SOURCE_UNAVAILABLE` warning per such source, naming it and its
  scope, with the last 40 lines of its output and its `setup` as `[FIX]` when declared. The report exits `0`,
  `1` under `--strict`. (ADR-unavailable-evidence-source) → `CAP-DOCS-contract-evidence#unavailable-source`
- Any other start failure or non-zero exit and a missing or malformed index still fail with
  `EVIDENCE_SOURCE_FAILED` (exit `2`), and the first failing step still stops the collection; an invalid,
  unresolved or out-of-scope key is a warning instead. (ADR-unavailable-evidence-source) →
  `CAP-DOCS-contract-evidence#source-failure`
- While a source is unavailable, a selected rule in its scope (every rule when it declares no `capabilities`)
  keeps its computed status only when a counted test or its `planned` or `partial` marker gives it; any other
  such rule has no status instead of its computed one and is matched by no `--status` value.
  (ADR-unavailable-evidence-source) → `CAP-DOCS-contract-evidence#status-without-a-source`
- The summary always carries `uncollected` (`0` without an unavailable source); the status counts and
  `uncollected` add up to `rules`, and an uncollected rule is neither `covered` nor `uncovered`, so
  `--uncovered` never lists a rule only because a toolchain is missing. (ADR-unavailable-evidence-source) →
  `CAP-DOCS-contract-evidence#uncollected-in-the-summary`
- Lookup shows collected evidence, statuses justified by that evidence or markers, and the warning for an
  unavailable source. A broken source leaves only the lookup without collection.
  (ADR-unavailable-evidence-source) → `CAP-DOCS-contract-evidence#lookup-with-an-unavailable-source`
- `scripts/viewer.sh contract-index` exits `69` naming the fix when `node` or `frontend/node_modules` is
  missing. (ADR-unavailable-evidence-source) → `CAP-VIEW-repository-viewer#unavailable-frontend-source`
- The user chose `just init` for a worktree. Run `just viewer install` when frontend checks or viewer evidence
  need it, as the setup hint and frontend check name. Until then, affected rules with no counted test or
  applicable marker are uncollected. (ADR-unavailable-evidence-source)

### Invalid keys

- We chose this option because an invalid link then reads the same from pytest and from a source (one-code
  driver), the dropped key counts for no rule (status driver), the report continues (opt-in driver), and the CI
  step's `--strict` fails on the warning (strict driver). (ADR-warning-source-keys)
- A `rules` key of a source's index that is not a rule ID or does not resolve counts for no rule, and `devkit
  docs evidence` returns one warning `EVIDENCE_MARKER_INVALID` per key, naming the source, the key and its code
  (`CONTRACT_MARKER_INVALID` or the shared resolution's code) with the first node carrying it as `[TARGET]`, and
  still produces the report. An item of the `invalid` list a source's index may carry is reported the same way.
  A key written with a document alias still counts under its canonical rule ID. (ADR-warning-source-keys) →
  `CAP-DOCS-contract-evidence#source-validation`
- A key outside a scoped source's `capabilities` is reported the same way with the code
  `EVIDENCE_SOURCE_OUT_OF_SCOPE`. (ADR-warning-source-keys) →
  `CAP-DOCS-contract-evidence#source-scope-enforcement`
- `devkit docs show` returns no `EVIDENCE_MARKER_INVALID` for a source key, as for a pytest argument (the
  warning validation decision of `SPEC-opt-in-contract-evidence`): a dropped key adds nothing to its lookup.
  (ADR-warning-source-keys)

Supersedes in part `ADR-collected-rule-evidence`: decisions 1, 3 and 4, so configured evidence sources also write the index format, the evidence report merges them with the pytest collection, and the counting of decision 4 applies to the pytest collection while a source's counting fields are taken as written.

## 5. Consequences

A hung command can still delay collection because there is no timeout. Requiring every toolchain would make even
fresh worktrees depend on Node and npm installation time. One failure code and an actionable setup hint remain
useful for broken sources. Reconsider selection when users need to limit the sources that run.

- Good: rules verified by frontend tests can show a link to those tests; consumers with
  other runners get the same path.
- Good: no Node dependency inside `devkit-docs`; a Vitest upgrade touches only the project's writer.
- Bad: each adopter writes and maintains a writer; a writer bug can misreport counting fields, which devkit trusts.
- Bad: the `[tool.docs]` table gains a key beside `namespaces` (the `CAP-DOCS-namespaces` registry rule on the
  `[tool.docs]` keys changes).
- Follow-up: if a second project adopts Vitest, a shared reporter package becomes worth weighing.

- Good: a report or lookup outside the viewer's capability runs no Node, in a host without the frontend dependencies
  included.
- Good: the scope check turns a tag of another capability into a visible warning, and the CI `viewer` job's
  `--strict` step fails on it, so the list cannot drift silently.
- Bad: a source whose tests start naming another capability needs its `capabilities` extended in the same change.
- Bad: `devkit docs evidence` without arguments still selects every capability and runs every source.
- Follow-up: if a monorepo maintains long `capabilities` lists per package, weigh a namespace shorthand (option C).

- Good: A Python-only host can still read the report. Affected viewer rules without a counted test or applicable
  marker visibly lack a status.
- Good: creating a worktree no longer needs Node or the `npm ci` time.
- Bad: a consumer reading the JSON status must handle `null` and the `uncollected` count.
- Bad: `uncovered` and `--uncovered` now leave out uncollected rules, a narrowing of their counted-test meaning that
  only applies while a source is unavailable.
- Bad: a source that exits `69` for an unrelated reason degrades instead of failing; `--strict` still fails it.
- Consumer workflows that list skipped checks need to distinguish failure from unavailability.

- Good: a renamed rule with a stale frontend tag no longer blocks local reports; the warning names the tag to fix.
- Good: `spec-sync`, `reconcile-reviewer` and other consumers meet one code for an invalid link.
- Bad: a stale tag passes every non-strict report; the CI `viewer` job's `--strict` step
  (`ADR-viewer-contract-evidence`) is where it fails, nightly and on release.
- The shared warning depends on `EVIDENCE_MARKER_INVALID` from `SPEC-opt-in-contract-evidence`. Losing that code
  would reopen the decision.

## 6. Confirmation

Check the rules cited in §4 and the evidence integration tests with a scoped fake source. Exercise selected and
skipped sources, missing tools, exit 69, other failures, malformed indexes and invalid keys in both ordinary and
strict reports. Check the viewer script without its frontend dependencies.
