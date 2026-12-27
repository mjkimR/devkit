# CI/CD Pipeline

Continuous integration and automated verification checks for devkit.

## 1. Automated Verification Checks

The `ci` workflow runs by manual dispatch (`gh workflow run ci`) or through `workflow_call` from the nightly and
release workflows. Pull requests and main branch pushes do not trigger it. The `nightly` wrapper is scheduled at
04:17 Asia/Seoul (`17 19 * * *` UTC) on the default branch. Its cheap gate queries the latest successful `nightly.yml`
run on that branch: when that head equals the scheduled head, it skips the complete CI; otherwise it runs every
CI job. No previous success runs CI. Failures and cancellations do not advance the baseline, so an unverified head
is retried on the next schedule even without new commits. API failures fail the gate. A skipped heavy job can only
reuse the same previously verified head. Manual nightly dispatch (`gh workflow run nightly`), direct manual CI and
release calls always run the complete CI. Scheduled starts can be delayed or dropped by GitHub; 04:17 is not a
completion deadline. See `ADR-test-selection-and-ci`.

Workspace checks run on Linux and macOS;
consumer smoke, the viewer job and the `invariant-models` job run on Linux. The workflow executes:

| Step | Command Executed | Purpose |
| :--- | :--- | :--- |
| **Managed Copies** | `uv run --no-active devkit sync --locked` | Restores the Git-ignored bundle copies under `.devkit/managed/` that tests and rules read, and fails (`RECEIPT_STALE`) when a bundle source was committed without the receipt it produces. |
| **Lint & Format** | `just lint-check` | Enforces Ruff formatting and linter invariants. |
| **Type Check** | `just check` | Enforces Pyright static typing across all workspace code. |
| **Test Suite** | `just test` | Runs the full pytest test suite across all workspace packages. |
| **Dist-only Tests** | `just test-dist` | Syncs a separate environment with `devkit-dist` and its extras only (`scripts/dist_only.sh`), refuses to run if any `devkit-agt` module is importable there, and runs the `devkit-dist` tests without the harness. |
| **Governance Rules** | `just rules-check` | Runs devkit governance rules on the working tree. |
| **Consumer Smoke** | `just smoke` | Builds wheels and verifies installation in a clean consumer environment. |
| **Viewer Frontend** | `just viewer install`, `lint`, `check`, `test` | With Node 24: formatting, `svelte-check` and the frontend tests. |
| **Viewer Contract Tags** | `uv run --no-active devkit docs evidence --strict --limit 1` | After `just init` (the full workspace environment) and `just viewer install`: fails when a declared frontend contract tag does not resolve or names a rule outside the `viewer` source's `capabilities`, or when the source is unavailable or broken (`CAP-VIEW-repository-viewer` section 6.1). A test without a tag never fails it. |
| **Viewer Build** | `uv run --no-active devkit generated check viewer-assets` | Rebuilds the page from the lockfile in a clean checkout and fails when the committed build under `extensions/devkit-viewer/src/devkit_viewer/static/` differs. The receipt, the other registered artifact, is checked by the Managed Copies step. |
| **Model Checker** | `just tlc-fetch` | With Java 21, in the `invariant-models` job: downloads the TLA+ checker that `[tool.docs.models]` of `.devkit/config.toml` pins (`scripts/fetch_tlc.py`) and fails unless its SHA-256 matches. |
| **Invariant Models** | `just models-check` | Runs `devkit docs model check` for every model of an invariant document (`scripts/models_check.sh`); fails when one fails or none is found. |
| **Model Records** | `git diff --exit-code -- docs` | Fails when that run changed a committed `record.json`: the record belongs to other inputs. |

For cumulative branch verification before integration, also run `just rules-check --ci --base <base-ref>` locally.
The consumer smoke first installs the `devkit-dist` wheel alone (distribution-only sync, the coded answers to harness
command names and to rule assets no engine runs, one owner of the `devkit` executable) and a `uv tool install` of
`devkit-dist` with `devkit-agt`, then installs a consumer project with the
`devkit-development` and `devkit-docs` wheels. It checks both command groups, the search extra, paired selection, opt-in docs seeding and
seeded document discovery, and finally
installs the `devkit-viewer` wheel, starts `devkit viewer serve` for the consumer project and fetches its bundled
page, a script and `/api/repos`.

## 2. Test Execution and Restricted Environments

Package tests use `tests/unit/`, `tests/integration/` and `tests/e2e/`, creating only tiers they
need. Below each tier, paths mirror source ownership (`features/<feature>/`, `base/`, `core/`,
`adapters/` or `bundles/`); package-wide installation and architecture checks use `package/`.
Keep package helpers in `tests/support/` and fixtures in the narrowest useful `conftest.py`.
See `ARCH-05-2-components` section 1.3 for ownership of utilities shared across packages.

- **Unit** tests isolate a behavior or contract. CLI parsing and output with a substituted use case
  are unit tests.
- **Integration** tests connect real components or exercise filesystem, Git, entry-point discovery
  and other external boundaries. A temporary filesystem still exercises that boundary.
- **E2e** tests exercise an installed product through its public CLI. The
  repository-owned `tests/e2e/smoke_integration.py` and `scripts/smoke.sh` cover clean wheel installations and
  cross-package consumer combinations; packages do not duplicate that shared suite.

A rule's tests remain under `<rule>/tests/`, where they deploy and can run independently with the
rule (`CAP-GOV-rule-authoring`). These tiers classify the exercised boundary, regardless of whether
the owning package is an application, library or content wheel.

To check a deadline exactly at expiry, create a clock inside the test and override only the time reading.
The deadline reads its clock during construction, so create the clock first.

```python
from devkit_core.core import Deadline
from devkit_dev.testing import FakeClock


def test_exact_cutoff() -> None:
    clock = FakeClock()

    class ClockDeadline(Deadline):
        def _now(self) -> float:
            return clock.monotonic()

    deadline = ClockDeadline(5)
    clock.advance(5)
    assert deadline.expired()
```

Keep real time for subprocesses and locks. The scope collection test binds its fake only while
the collector creates the total and computation deadlines. It restores the original class before
Git starts reading so a stalled process can still time out.

Run each example from its package root after workspace setup.

| Directory | Command |
| --- | --- |
| `libs/devkit-core` | `uv run pytest tests/unit/core/test_deadline.py` |
| `packages/devkit-development` | `uv run pytest tests/integration/features/scope/test_collection.py::test_total_deadline_cannot_be_spent_inside_comparison` |

`just test [module]` and `just test-cov [module]` use pytest-xdist with
`-n auto --maxprocesses 8 --dist worksteal`: up to eight workers, sharing work as workers become available.
Extra pytest arguments follow these defaults, so `just test all -n0` runs serially.

Each `just test-affected` run uses the same worker defaults. When worktrees share a host, overlapping
suites can trigger `DOCS_GRAPH_TIMEOUT` in graph query tests. Run one large suite at a time and use
`just test-affected -- -n 4` to limit pytest to four workers. Keep any `--base` and `--tier` options
before `--`. The override preserves test selection and the ten-second graph query deadline.
Fewer workers can slow an isolated run.

Development, review and integration use affected tests without a separate mandatory local `just test`.
Before integration, run `just test-affected --base <base-ref>` on the source branch and save the target SHA before
the first merge. After approved Git landing and cleanup, synchronize the landed dependencies with `just init` and
start fresh processes. Run `uv run devkit sync`, check generated artifacts, regenerate and commit stale outputs,
then run `just test-affected --base <saved-target-sha>` on the final target HEAD (do not suppress its automatic
`mode=full` fallback) and frontend checks. An orchestrated batch may run this once after selected merges and repairs; all landed units
remain pending until the combined head passes. Failed setup/imports/checks require target repair and recheck, not
merge replay or automatic rollback. Report checked HEAD, commands and outcomes. Never compare the target branch to itself. Nightly CI is a backstop, not a
substitute for final checks (`ADR-post-merge-verification`). Workers run their required checks, including
necessary selective E2E, synchronously in their worktree; after landing, the orchestrated-mode Host runs selected
E2E (`--tier e2e`) through `devkit exec` ([exec](reference/exec.md)) per the `spec-orchestrate` skill's
isolated-execution reference. Refresh checks when HEAD changes. Lint,
types and governance remain required:

- **Selectors**: for a single module, the arguments before the first option are areas or paths that replace the
  module's default paths. A feature name selects its tests across the available tiers together with its
  matching source subtree, including embedded rule tests (`just test devkit gate worktree -k cache`). A tier
  selector such as `unit` selects that category. A path from the repository root is passed as given and one
  from the module directory (`tests/integration/features/gate/test_hooks.py`) is prefixed with it, a `::` node
  suffix included. An unknown area exits `2`, lists the module's areas (shared `support` helpers excluded)
  and says where paths are taken from, before any tool runs. `all` passes its arguments to pytest unchanged.
- **`just test-affected [--base REF] [--list] [--tier unit-integration|e2e|all] [-- PYTEST-ARGS]`** (`scripts/affected_tests.py`): collects the paths
  changed since the merge base of `HEAD` and `REF` (default `main`; committed, staged, unstaged, untracked, both
  sides of a rename) and selects tests from them:
  - Shared foundations (`devkit-core`, `devkit-advisory`, `cli.py`, `__main__.py`, any `pyproject.toml` or
    `conftest.py`, `uv.lock`, the shared helpers in `tests/support/`) select the full suite.
  - Repository files that tests read (`docs/`, `specs/`, `examples/`, `models/`, the recipe scripts and `justfile`)
    select those tests from a fixed table, which keeps the readers read discovery (below) cannot see; `docs/` and `specs/` select the shipped-bundle citation test, which reads
    their document IDs.
  - A package source change selects individual `test_*.py` files, including embedded rule tests, through
    transitive static imports. Production nodes remain feature areas and coarse workspace packages by default;
    `devkit_spec` uses module nodes, including package initializers. Fine tests keep their specific dependencies;
    opaque/root imports and known CLI, bundle and source-tree consumers retain broad owner dependencies.
    A `devkit-dist` or `devkit-agt` source change also selects mandatory whole-source-tree checks (layering,
    documented codes, CLI wiring and stdout kinds), and any package or tool source change selects the `[FIX]`
    literal scan over every package's sources.
  - Dependency discovery includes absolute/relative imports, literal dynamic import/resource calls, re-exports,
    executed initializers, transitive local helpers (including function-local imports), and ancestor conftests.
    Ambiguous static dependencies widen conservatively. Unreadable or unparseable relevant files, ambiguous source
    inventories, unknown sources and deleted/renamed fine modules that cannot be reconstructed select full.
  - A changed `test_*.py` in a `tests` directory selects itself; any other file there selects its directory.
  - Read discovery adds the tests that read a changed path by a root-anchored literal path
    (`ADR-literal-read-test-selection`). Every Python file under a `tests` directory is scanned for expressions built
    from `Path(__file__)` with `resolve()`, `parent`, `parents[N]`, `/`, `joinpath` or `Path(<anchored>, ...)`
    with literal segments, and names bound once to them. Literal segments include f-strings whose parts resolve and
    entries of a literal dict. A loop over literal values (a tuple, a list, or a literal dict's `keys()`, `values()`
    or `items()`) expands into one read per value, up to 64; beyond that the value reads its base directory. A
    function parameter takes the literal arguments of every call of that function in the same file when every use
    of the function is such a call; otherwise it is a runtime segment. A path bound to a name is read through the
    name's uses, and is itself the read when no use resolves to it. A read in a test module belongs to it, a read
    in a `conftest.py` to the test modules under its directory, and a read in a helper to the test modules whose
    imports reach it, directly or through another helper or a conftest. A changed path selects a reader when it equals the read path or lies under it; a literal `glob` or `rglob`
    pattern also matches a new or deleted subdirectory. `iterdir` and a join with a runtime segment read the base
    directory; a read of the repository root or one the scan cannot resolve adds nothing. Read discovery only adds
    tests: the rules above and the full-suite fallback below keep precedence.
  - The devkit-viewer frontend (`extensions/devkit-viewer/frontend/`, `scripts/viewer.sh`) names the frontend checks
    (below) and selects only the pytest tests that read it by literal path: `scripts/viewer.sh` selects
    `test_viewer_script.py`, and a Svelte source no test reads selects none. The page the checks rebuild under
    `src/devkit_viewer/static/` is package source and selects the viewer's tests.
  - Agent projections (`.claude/`, `.agents/`, `.codex/`, `.devkit/`), `guides/`,
    `.github/`, the smoke and release scripts, `.gitignore`, `.python-version` and Markdown at the repository or a
    package root select only the tests that read them by literal path, and nothing when no test does.
  - Any other path selects the full suite.
- **Result**: stdout's first line is
  `[TEST_SELECTION: mode=<full|partial|none> base=<ref> changed=<n> paths=<n> reason=<text>]` (`reason=frontend`
  for a frontend-only change, also when it selects readers; `reads` names a path selected only by read
  discovery). Without `--tier`, the default tier `unit-integration` leaves out the selected E2E test files. When it
  leaves out at least one, the next line is
  `[TEST_DEFERRED: tier=e2e count=<n> command="just test-affected --base <ref> --tier e2e"]`, also for `mode=none`:
  `count` is the number of those files and `command` runs them. When a frontend path changed, the line after these is
  `[FRONTEND_CHECK: just viewer install && just viewer lint && just viewer check && just viewer test && just viewer
  build]`, the checks of the CI viewer job: the agent runs that command (Node and npm) and
  commits the rebuilt page with the sources. `--list` adds one `[TEST_PATH: <path>]` per path and runs nothing.
  Otherwise `full` and `partial` run `just test all [paths...]`
  with its preflight, options and exit code, and `none` exits `0`. A base without a merge base is the input error
  `TEST_BASE_UNKNOWN` (exit `2`), whose `[FIX]` lists the existing branches; a failing `git diff` or `git ls-files`
  is `TEST_CHANGES_UNREADABLE` (exit `2`), for the user to resolve in the repository before rerunning.
  A bare `key=value` argument such as `mode=full`, which pytest would read as a path and run nothing, is the input
  error `TEST_ARGUMENT_UNKNOWN` (exit `2`); its `[FIX]` is `just test-affected`, since the full fallback is automatic.
- **Limits**: selection is static and does not execute production modules or pytest. Known subprocess/entry-point
  consumers, readers by document ID and reads through a base imported from another module have explicit mappings;
  arbitrary runtime discovery is not inferred. Helper modules keep all their real
  imports even when only one helper function is used. Complete nightly/manual/release checks remain the backstop;
  an undetected runtime dependency can leave a regression until complete CI runs. Full-suite fallback is preserved.


Before starting pytest or its workers, the test recipes run `scripts/check_test_environment.py` through the
workspace Python environment. Every selection checks a one-byte local socketpair send/receive with one-second I/O
timeouts: asyncio uses these sockets to wake event loops from other threads, even without internet access.

Full-suite selections and paths covering the viewer HTTP tests (`test_cli.py` or `test_server.py` under
`extensions/devkit-viewer/tests/integration/features/browse/`) also bind and listen on IPv4 `127.0.0.1`, port `0`, then
close the socket. This creates no external traffic. Other selected paths do not need TCP binding. Recipes forward
resolved module selectors, directory paths and node IDs with repeated `--test-path` options. For `all`, no leading
positional test path conservatively keeps full-suite requirements; pytest expressions and ignore flags do not
narrow the check. Existing path arguments after options can broaden an explicit selection.

Socketpair failure emits `ASYNC_WAKEUP_BLOCKED`; loopback failure emits `TEST_LOOPBACK_BLOCKED`. Both advisories go
to stderr and exit `2` before pytest starts, preserving the original recipe and arguments in `[FIX]`. The caller
uses its execution tool's approval mechanism to rerun that exact command in a permitted environment; the script
never expands permissions or retries. Tests are neither skipped nor counted as passed. A direct `pytest`
invocation bypasses the recipe check: run `uv run python scripts/check_test_environment.py --test-path
<resolved-test-path> -- <exact-test-command>` first, omitting `--test-path` for a full run.

Installed-consumer tests build isolated wheels. On a cold dependency cache those builds may need network access
to download their declared build dependencies; an adequately populated cache can satisfy them without network.
Choose an environment permitting those downloads when needed. The preflight does not probe internet connectivity,
require network unconditionally, or grant host permission. A download failure remains an environment failure to
resolve before rerunning the same required verification, rather than a passing or skipped test.
Nightly, manual and release CI run the complete suite through `just test`. Release publication requires CI success.

### Release preparation tests

Use `just test-affected --list` with the same base and tier to preview the selection.
Check the exact Python and uv versions only when tests exercise release preparation
(for example, `test_selective_releases.py`), including through automatic `mode=full` fallback.

From the worktree root, compare the `python` and `uv` fields with the two version outputs, including patch versions.

```bash
unset UV_PROJECT_ENVIRONMENT
cat scripts/releases/recipe.json
uv run python --version
uv --version
```

If the versions match, proceed with the selected tests. A mismatch can cause `RELEASE_INPUT_INVALID`.
If they differ, put the recipe's uv first on `PATH` for this shell and use
`uv sync --all-packages --python <recipe-python> --frozen` in this worktree. Check the versions again and
rerun the same selection. Keep `UV_PROJECT_ENVIRONMENT` unset so fixture projects create their own environments.

### Root-sensitive tests under `devkit exec`

A temporary directory under the repository's `.git` can still have a parent project with a `.devkit` marker.
For tests that discover project roots, choose a writable location outside all projects. Run this example
from the checkout root. Put `env` after `--` because the executor sets temporary paths before starting the child.

```bash
temp_root=$(mktemp -d /var/tmp/devkit-tests.XXXXXXXX) &&
uv run devkit exec start --ref "$(git rev-parse HEAD)" -- \
  env TMPDIR="$temp_root" TMP="$temp_root" TEMP="$temp_root" \
  just test all packages/devkit-dist/tests/integration/features/project/test_project.py::test_outside_git_without_marker_returns_start \
  --basetemp "$temp_root/pytest" -n0 -v
```

Use the returned run ID in `uv run devkit exec wait <run-id> --clean --format json`.
Check for `passed` and confirm the [execution log](reference/exec.md) shows one pass without a skip.
The test checks that discovery returns the fixture's own starting directory. Verify that
`find "$temp_root/pytest" -type d -path '*/plain/lonely'` prints a path outside the enclosing project.

Use a fresh root per run because pytest clears its base directory. For an affected run, keep the same
`env` prefix and pass `--basetemp "$temp_root/pytest"` after the `--` in `just test-affected`.
Pass it directly on the command line so nested pytest runs do not inherit it through `PYTEST_ADDOPTS`.

## 3. Release Automation

Tags matching `v*` trigger the release workflow. It requires a tag on `main` matching root `VERSION`.
`just version-sync --baseline FILE` updates static versions, versioned internal pins and `uv.lock`;
`just version-check --baseline FILE` checks metadata without writes. `just version-sync --baseline FILE --coordinated` prepares a
coordinated baseline release instead: every workspace distribution and bundle takes the release version, and the
sealed plan records the mode, so the check, the build and the release workflow need no flag. Use it only for a
release a decision record declares a coordinated baseline (0.2.0, `ADR-coordinated-0-2-0-baseline`); every other
release is selective (`ARCH-07-deployment` §1.1). Only `just version-sync --baseline FILE` accepts `--coordinated`;
with `--check`, a build, a publish or `--bootstrap` it exits with `RELEASE_OPTIONS_INVALID`. Release builds also require `uv lock --check`
to pass. The workflow runs the reusable CI workflow on that commit, then calls
`just release-build <tag> --baseline FILE` with the completed baseline `scripts/releases/pending.json` records to
build only changed workspace distribution wheels and generate `SHA256SUMS` and installation notes. It publishes those artifacts in a GitHub Release.
The separately released embedding-model wheel is referenced by URL and is not rebuilt.
Before any wheel build, `just release-build` runs the handbook release check, which verifies the handbook only when
its manifest names the tag being built (`ARCH-07-deployment` §1.2, `CAP-DLV-release-handbook`).

Synchronization also runs `uv run --no-active devkit sync` after locking to refresh deployed bundles and
`.devkit/installation.json`. Commit the refreshed receipt with the release metadata. A sync failure stops release
preparation without a success sentinel; resolve its advisory and rerun `just version-sync --baseline FILE`.

Root `VERSION` names the last released version between releases and moves to the next one only in the release
commit; the next number is chosen then, because a breaking change needs a minor bump
(`ARCH-07-deployment` §1). Prepare a release in the order the root README
[Releasing](../../../README.md#releasing) section gives.

Between generating the handbook and tagging, change nothing under `docs/`: the release check fails a tag whose
handbook source commit no longer matches the tagged `docs/`.
