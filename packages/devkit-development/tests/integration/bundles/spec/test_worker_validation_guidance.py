"""Exercise the evidence behind the Host's committed worker decisions."""

from pathlib import Path

import pytest
from distsupport.guidance import assert_rule
from spec_support.bundle_text import raw
from spec_support.scope import SPEC, git, write

from devkit_spec.features.worker.usecases.inspect import InspectWorkerUseCase

WORKER = "skills/spec-delegate/references/worker.md"


def _worker_return(root: Path, *, reconcile: str = "", extra: tuple[str, ...] = (), failed: bool = False):
    git(root, "init", "-qb", "main")
    write(root, f"{SPEC}/spec.md", "---\nid: SPEC-s\nworkflow: sdd-spec-feature\n---\n")
    write(root, f"{SPEC}/tasks.md", "- [x] implement\n  - **_Boundary**: `src/code.py`\n")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Accepted")
    base = git(root, "rev-parse", "HEAD")
    write(root, "src/code.py", "value = 1\n")
    if reconcile:
        write(root, f"{SPEC}/reconcile.md", reconcile)
    for path in extra:
        write(root, path, "change\n")
    problem = ""
    if failed:
        problem = (
            f"diff_scope:\n  base: {base}\nproblem:\n  cause: tests failed\n  attempts: [pytest]\n  recovery: repair\n"
        )
    write(
        root,
        f"{SPEC}/envelopes/worker-01.yaml",
        "kind: worker\nstage: build-verify\nsummary: Ran tests\n"
        f"status: {'failed' if failed else 'completed'}\n{problem}",
    )
    git(root, "add", ".")
    git(root, "commit", "-qm", "Worker return")

    def inspect(*scope_add: str):
        return InspectWorkerUseCase().execute(
            root, unit=SPEC, base=base, scope_add=scope_add, runner=lambda *_: {"status": "pass"}
        )

    return inspect


@pytest.mark.contract("CAP-DLV-delivery-roles#host-acceptance")
def test_default_inspection_keeps_host_judgment() -> None:
    host = raw(WORKER)
    assert_rule(host, "committed", "default", "devkit spec worker inspect --format json")
    assert_rule(host, "ordinary", "equivalent manual", "checks")
    assert_rule(host, "Host", "decides", "accept")


def test_zero_exit_with_incomplete_scope_is_held(tmp_path: Path) -> None:
    inspect = _worker_return(tmp_path, reconcile="---\ntargets: invalid\n---\n")
    result = inspect()
    assert result["exit_code"] == 0
    assert result["checks"]["scope"]["status"] == "not-run"
    assert_rule(raw(WORKER), "not-run", "exit 0", "hold")


def test_dirty_worker_cannot_use_committed_results(tmp_path: Path) -> None:
    inspect = _worker_return(tmp_path)
    write(tmp_path, "src/code.py", "value = 2\n")
    result = inspect()
    assert result["checks"]["worktree"]["status"] == "fail"
    assert result["checks"]["workflow"]["status"] == "not-run"
    assert_rule(raw(WORKER), "dirty", "failed", "hold")


def test_clean_problem_return_still_holds_the_range(tmp_path: Path) -> None:
    inspect = _worker_return(tmp_path, failed=True)
    result = inspect()
    assert result["checks"]["worktree"]["status"] == "pass"
    assert result["checks"]["envelopes"]["status"] == "fail"
    assert result["checks"]["envelopes"]["result"]["blocked"]
    assert_rule(raw(WORKER), "failed", "hold", "audit paths only")


def test_wave_addition_cannot_clear_an_unexplained_change(tmp_path: Path) -> None:
    registration = ".devkit/architecture.toml"
    inspect = _worker_return(tmp_path, extra=(registration, "unrelated.py"))
    initial = inspect()
    assert initial["outside_scope"] == [registration, "unrelated.py"]
    rerun = inspect(registration)
    assert rerun["outside_scope"] == ["unrelated.py"]
    assert rerun["checks"]["scope"]["status"] == "fail"
    host = raw(WORKER)
    assert_rule(host, "wave", "verified", "rerun", "--scope-add", "required")
    assert_rule(host, "host-added", "passing", "checks.scope", "checks.scope_extensions")
    assert_rule(host, "reject unexplained paths")
