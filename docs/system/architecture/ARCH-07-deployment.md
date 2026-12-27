---
id: ARCH-07-deployment
title: Deployment View
summary: "Deployment topology: wheel builds, GitHub Releases, Git dependency sources, the test-selection graph constraints, and projected directory structures."
status: active
created_at: 2026-10-17
---

# [ARCH-07-deployment] Deployment View

- **arc42**: §7 Deployment View
- Containers: `ARCH-05-1-containers`. Context: `ARCH-03-context`.

---

## 1. Distribution Architecture

devkit packages are not hosted on PyPI. A Git tag (`vX.Y.Z`) triggers a GitHub Release with changed workspace
wheels, `SHA256SUMS`, installation commands and `release-inventory.json`. The completed inventory contains every
workspace package's actual version, original wheel URL and SHA256, plus the separately versioned model artifact.
Unchanged wheels remain at their original release location. The model artifact retains its independent policy
(`ADR-selective-package-versions`).

### 1.1 Consumer Dependency Declaration

In consumer projects managed with `uv`, devkit is declared either via release wheel URLs or directly via Git references in `pyproject.toml`:

```bash
uv add --dev "devkit-agt @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-agt"
# Or distribution only (no harness commands or guidance), never next to devkit-agt:
uv add --dev "devkit-dist @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-dist"
# Optional SDD and Adaptive extension; uv brings devkit-docs, devkit-essential and their base dependencies from the same monorepo:
uv add --dev "devkit-development @ git+https://github.com/mjkimR/devkit.git#subdirectory=packages/devkit-development"
uv run devkit add development
# Optional local viewer; its page is committed, so installing from Git needs no Node:
uv add --dev "devkit-viewer @ git+https://github.com/mjkimR/devkit.git#subdirectory=extensions/devkit-viewer"
# The viewer with its Areas tab (the optional docs extra brings devkit-docs and devkit-agt):
uv add --dev "devkit-viewer[docs] @ git+https://github.com/mjkimR/devkit.git#subdirectory=extensions/devkit-viewer"
```

`uv.lock` pins the resolved commits. A Git requirement on `devkit-agt` brings `devkit-dist`, `devkit-core`, `devkit-cli` and
`devkit-advisory` from the same commit (their workspace sources); a requirement on `devkit-docs` or `devkit-catalog`
also brings the content-only `devkit-essential` from that commit, and the `search` extra brings the model wheel from the release
`packages/devkit-dist/pyproject.toml` pins. Root `VERSION` selects one human-authored `X.Y.Z` release version, strictly newer than the selected completed
baseline. Only distributions whose canonical shipped payload changes and the fixed point of their exact-pin
reverse dependencies MUST take it. Unchanged packages MUST retain their published versions. A bundle MUST advance
only when its own enumerated content changes. Repository tests and root documents alone do not advance wheels.

A release that a decision record declares a coordinated baseline is the exception to the two selective MUSTs above:
`just version-sync --baseline FILE --coordinated` gives every workspace distribution and every bundle the release
version, with the closure reason `coordinated` and internal exact pins at that version; the model artifact keeps its
own version. The sealed plan records `mode: coordinated` under its digest, so `just version-check`, `just
release-build`, the release workflow and a prepare/revert/prepare cycle read the mode from the same-release plan and
need no flag. Release 0.2.0 is the only such release so far (`ADR-coordinated-0-2-0-baseline`); the next release
prepares against its completed inventory without the flag and is selective again. A later release uses the option
only when a decision record declares it a coordinated baseline and supersedes the selective clauses for it.
`devkit --version` reports installed `devkit-dist`, which can differ from the latest release version.

Versions follow semver: within `0.x`, a breaking schema, command or API change bumps the minor release number;
other changes bump the patch number. Internal runtime and optional requirements MUST pin each dependency's actual
selected version, including inactive markers and extras. Unversioned extra pass-throughs retain their spelling.
Development-only requirements do not propagate release membership. The supported combination is one complete
inventory; arbitrary cross-inventory mixtures gain no compatibility promise.

`just version-sync --baseline FILE` builds comparison wheels under a pinned Python/uv/hatchling recipe and writes
`scripts/releases/pending.json`. Comparisons MAY build all wheels; no speed reduction is promised. Canonicalization
MUST ignore only owning dist-info identity, its METADATA Version, registered bundle top-level versions, RECORD
and ZIP container ordering, timestamps and compression. Requirements, entry points, other metadata, code literals,
resources and executable modes remain significant. Bundle fingerprints use manifest source enumeration and its
`.DS_Store`, `__pycache__` and `*.pyc` exclusions. Unsupported wheel shapes MUST fail.

A pending plan records the verified completed baseline and digest, selected versions, canonical fingerprints,
closure reasons, original artifact provenance and exact generated field edits. A coordinated plan also records
`mode: coordinated`; the key is optional, `coordinated` is its only value, and a selective plan carries no `mode`
key, so earlier sealed plans keep their digests. Repreparation MUST logically unwind
only recorded changes whose generated after-value still matches, before comparing with the same completed
baseline. It preserves removed requirements and unrelated authored edits; ambiguous generated fields or a changed
baseline MUST fail before writes. A prepare/revert-source/prepare cycle MUST remove unnecessary generated advances.
Before generated writes, preparation MUST recheck captured metadata bytes and refuse with
`RELEASE_PREPARATION_CONFLICT` if an authored edit arrived during comparison. It preserves that edit and asks for
repreparation after editing finishes. No global lock or unrelated source-file snapshot is promised.

Existing package versions after logical unwind MUST match the supplied baseline; an older archive cannot silently
downgrade a current package. For the next release, a retained prior plan is superseded only when the supplied
completed inventory proves its origin, selected identities and exact committed plan at its source SHA. Published
generated edits become baseline inputs and MUST NOT be unwound. An unpublished mismatched plan still refuses.

The plan remains incomplete until `uv lock` and normal sync succeed. Failed preparation emits no success sentinel.

`just version-check --baseline FILE` recomputes the plan read-only. `just release-build vX.Y.Z --baseline FILE`
requires a complete plan committed in the tag, matching final payloads, a clean tagged HEAD, and `uv lock --check`.
Changed wheels use the new tag URL; reused wheels MUST retain original filenames, URLs and digests and MUST NOT be
rebuilt for publication. Missing or corrupt original artifacts MUST fail. The release workflow retains tag
verification and main ancestry. Publication retries verify every existing asset before uploading missing assets;
a mismatched existing asset MUST refuse. The completed inventory is uploaded last. Checks are exercised by
`packages/devkit-agt/tests/integration/package/test_selective_releases.py`,
`packages/devkit-agt/tests/integration/package/test_release_cycles.py` and release CI.

The baseline `FILE` is the `release-inventory.json` asset of the last completed release, downloaded for the run
(for example `gh release download v0.2.0 -p release-inventory.json --dir dist/baseline`); it is not committed. Only
a repository without any completed inventory bootstraps one historical lockstep release into a file of its choice,
which this repository did once for 0.1.6:

```bash
uv run python scripts/version.py --bootstrap v0.1.6 --source v0.1.6 \
  --artifacts dist/original-v0.1.6 --output dist/baseline/baseline-v0.1.6.json --repository mjkimR/devkit
just version-sync --baseline dist/baseline/baseline-v0.1.6.json
```

The artifacts directory MUST contain original published wheels and SHA256SUMS. Bootstrap verifies filename/version,
checksum, source tag and package/bundle identities and derives fingerprints from those original bytes. It MUST NOT
infer a published baseline from current metadata or rebuild historical bytes. Historical asset availability is a
first-use prerequisite; Development fixtures do not prove it. The tracked pending plan embeds the verified baseline
so the tag workflow can use the first bootstrap without requiring a historical inventory asset.

Release notes generate the complete URL closure for the `harness`, `distribution`, `search`, `development`,
`viewer`, `viewer-docs` (the viewer with its `docs` extra), `tool`, `advisory` and `cli` variants. The
`development` variant installs both approaches. Only historical inventories containing `devkit-spec`
without `devkit-development` retain the `sdd` variant. Consumers MUST use each selected artifact's original URL; constructing every wheel URL from
the newest tag is invalid. Git installs continue to resolve all workspace packages from one monorepo commit with
consistent actual-version pins. A tool installation names the executable owner and adds its required closure:
`uv tool install <devkit-dist requirement> --with <devkit-agt requirement> --with <devkit-essential requirement>
--with <devkit-dispatch requirement>` (`ARCH-05-3-command-plugins`); the `tool` variant installs that closure. The viewer
ships only as the `devkit-viewer` wheel with its committed page build and is not published to npm
(`CAP-VIEW-repository-viewer`). The completed inventory lists `devkit-essential` like every workspace package; only
the `tool` variant names it as a root, because the tool closure carries neither `devkit-docs` nor `devkit-catalog`;
every other variant that needs it reaches it through their exact pin.

Python runtime YAML reads require PyYAML's `yaml.CSafeLoader`; package dependency metadata does not guarantee that optional binding. For uv-managed environments, install PyYAML without building it from source with `uv add --no-build-package pyyaml ...` or `uv tool install --no-build-package pyyaml ...`. A compatible binary wheel needs no system LibYAML development headers. Installation guidance then checks the active interpreter with `uv run python -c "import yaml; assert hasattr(yaml, 'CSafeLoader')"`; runtime availability is authoritative, and a missing binding raises `YAML_BINDING_UNAVAILABLE` with exit `2` at the first YAML read. This check does not guarantee support for every operating system or Python build.

Synchronization also runs `uv run --no-active devkit sync` after locking to refresh deployed bundles and
`.devkit/installation.json`. Commit the refreshed receipt with the release metadata. A sync failure stops release
preparation without a success sentinel; resolve its advisory and rerun `just version-sync --baseline FILE`.

### 1.2 Optional Handbook Refresh

When the user requests it, release preparation refreshes the handbook (`CAP-DLV-release-handbook`) after `VERSION`
names the upcoming release and before the `just version-sync` metadata commit: the `devkit-dev/handbook` playbook
regenerates and verifies `handbook/` and commits it, writing `v<VERSION>` as the manifest tag. There is no cadence; a
release without a refresh keeps the previous handbook (`ADR-release-handbook`).

`scripts/release.sh` runs the handbook check after the tag, metadata and lock checks and before any wheel build. A
release is refreshing exactly when `handbook/manifest.json` names the tag being built: its build fails on a
verification finding or when `docs/` at the tagged commit differs from `docs/` at the manifest source commit. Every
other release runs no handbook command that writes files; the release wrapper keeps the child result off stdout.

### 1.3 Test Selection Graph

Local verification selects tests with `just test-affected` (`scripts/affected_tests.py`); nightly, manual and release
CI run the complete suite (`ADR-test-selection-and-ci`). The selector keeps these constraints:

- The selector MUST resolve helpers, applicable conftests, relative imports, initializers and re-exports
  conservatively: a static uncertainty widens to a broad owner dependency, and an unsafe or unknown change mapping or
  a parse failure selects the full suite.
- The selector MUST keep the explicit data, structural and frontend checks and every full-suite trigger
  (`scripts/affected_tests.py` `FULL_PREFIXES`, `FULL_FILES`, `FULL_NAMES`, `FRONTEND_CHECK`).
- The selector MUST NOT add an implicit package edge to every fine-grained `devkit_spec` test; opaque consumers
  (root, wildcard, CLI, bundle and source-tree consumers) MUST keep an explicit broad dependency.
- Source code MUST NOT use a deferred import to hide a real dependency from the selector.
- A change that reduces selection SHOULD be validated with same-revision before/after collection matrices and
  independent positive and negative dependency fixtures; a measured reduction never justifies omitting required
  coverage.

Read discovery adds the tests that read a changed path by a root-anchored literal path
(`ADR-literal-read-test-selection`):

- The selector MUST treat as a read every maximal expression it evaluates statically from `Path(__file__)` through
  `resolve`, `parent`, `parents[N]`, `/` with literal segments, `joinpath` and names bound once to such an
  expression, including a call argument or method receiver; a loop variable over literal values expands into one
  read per element, and a parameter of a function called only by name in the same file takes its literal
  arguments.
- The selector MUST scan every Python file under a `tests` directory once and attribute a read in a test module to
  it, a read in a `conftest.py` to the test modules under its directory, and a read in a local helper to the test
  modules whose import discovery reaches that helper.
- A changed path MUST select a reader when it equals an exact read or lies under a directory read. `iterdir`, a
  join with a runtime segment and a non-literal glob pattern read their base directory; a literal `glob` or `rglob`
  pattern selects when the changed path or one of its ancestors below the base matches it.
- A read that resolves to the repository root, or that the scan cannot resolve, MUST add nothing; it is not an
  import uncertainty and widens nothing.
- Reads MUST only add tests: full-suite triggers and the unknown-path fallback keep precedence, and a path that
  selects nothing otherwise, `.devkit/` and frontend paths included, selects its literal readers.
- A frontend change MUST keep `reason=frontend` and the `[FRONTEND_CHECK: ...]` line whether or not literal readers
  add pytest tests.
- `DATA` MUST keep every row; readers by document ID, by subprocess in the repository root or through an unresolved
  base keep or gain explicit rows. The scan stores nothing between runs.

Checked by `packages/devkit-agt/tests/e2e/package/test_affected_tests.py`; the deferred-import and reduction rules are
review only.

---

## 2. Consumer Workspace Layout

When installed and synchronized, devkit establishes the following layout inside a consumer repository:

```text
<consumer-workspace-root>/
├── .devkit/
│   ├── config.toml            # Project-owned configuration (presets, policies, overrides)
│   ├── installation.json      # Machine-generated installation receipt
│   ├── managed/               # Pristine read-only bundle asset copies
│   │   ├── devkit/
│   │   ├── advisory/
│   │   ├── harness/           # with devkit-agt (auto-selected harness bundle)
│   │   └── essential/         # with devkit-docs or devkit-catalog (auto-selected essential bundle)
│   ├── overrides/             # Local modifications to upstream bundle assets
│   └── transient/             # Atomic transaction journals
├── .agents/skills/            # Projected skills shared by Codex and Antigravity
├── .claude/skills/            # Projected skills for Claude Code
├── .codex/agents/             # Projected Codex subagent contracts
└── AGENTS.md                  # Root instructions with managed <!-- DEVKIT:START/END --> block
```

Task worktrees are sibling checkouts at `<parent of base>/<base name>-wt-<branch>`, outside `.devkit/`.
See `CAP-WT-task-worktrees` and `CAP-DIST-agent-projections` for the canonical path and projection contracts.

## Bundle wheel deployment

The devkit-docs wheel registers `docs = "devkit_docs.bundles.docs"` in `devkit.bundles`. Its default core is
auto-selected by every installation carrying devkit-docs, including adaptive and SDD installations. Built-wheel isolation without devkit-development is
verified by `packages/devkit-docs/tests/e2e/bundles/docs/test_installed_consumer.py`.

The devkit-essential wheel registers `essential` and `moonshot` in `devkit.bundles`. The default `essential:subagents` preset is auto-selected
by every installation carrying devkit-essential, which devkit-docs and devkit-catalog require at an exact pin, so SDD
and adaptive installations deploy it as well. It deploys the generic subagents and the orchestration stance document
at `.devkit/managed/essential/orchestration.md` alongside `.devkit/managed/essential/moonshot.md`.
Select `essential:skills` for the essential skills or `moonshot:core` for the standalone competition
(`CAP-DIST-essential-bundle`).

The devkit-dispatch wheel registers `codex` and `dispatch` in `devkit.commands` and `orchestrate-codex` in `devkit.bundles`.
The wheel ships the Node bridge. Agent submissions require a POSIX host, a trusted Node installation,
the separately installed acpx runtime and the selected adapters and CLIs (`CAP-DLV-agent-dispatch`).
Local inspection and the Codex group have no acpx dependency. The
bundle is never auto-selected: it deploys after `devkit add orchestrate-codex`, or globally with `devkit add --global
orchestrate-codex`, and its one skill reaches only Antigravity (`CAP-DLV-codex-dispatch`).

The optional devkit-development wheel registers `development = "devkit_spec.bundles.development"`.
It replaces both former wheel owners in the next release inventory. Completed inventories remain unchanged.
Installation mounts both command groups and the SDD providers. Explicit `devkit add development` deploys
both approaches through `core`. Reserved `all` deploys the same assets. The Adaptive kernel contributes
six role overlays under `adaptive/roles` and no native subagents. The checkpoint `.devkit/adaptive-dev.md`
remains project-owned. For legacy selections, rehearse the [paired upgrade](../../../guides/install/paired-development.md).
See `packages/devkit-development/tests/e2e/bundles/adaptive_dev/test_installed_consumer.py`
and `packages/devkit-development/tests/e2e/package/test_adoption.py`.

The devkit-catalog wheel requires devkit-essential at an exact pin and registers
`deep-research = "devkit_catalog.deep_research"`; it deploys only after explicit
`deep-research:core` selection and needs no devkit-development under either approach. The catalog owns its entry, references
and four role contracts; retained materials under `docs/decisions/materials/` are project-owned and never a deployment output.
Built-wheel isolation under the default `sdd` approach, the transient workspace example and material preservation are
exercised by `bundles/devkit-catalog/tests/e2e/bundles/deep_research/test_installed_consumer.py`.
