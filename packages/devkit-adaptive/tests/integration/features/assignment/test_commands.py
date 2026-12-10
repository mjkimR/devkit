"""Recorded authority, repository identity and lifecycle acceptance scenarios."""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest
from click.testing import CliRunner
from devkit_adaptive.cli import cli
from devkit_adaptive.features.assignment.repositories.ledger import Ledger


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def assigned(call, *args):
    return call("new", "--owner", "host", "--goal", "deliver", *args)["assignment"]


def returned(call, identifier="a1", *args, expected=0):
    """Record a completed return and verify it with one ``verify --status`` call."""
    return call("verify", identifier, "--status", "completed", *args, expected=expected)


def events(repo, identifier="a1"):
    records = [json.loads(line) for line in Ledger(repo).path.read_text().splitlines()]
    return [record["event"] for record in records if record["id"] == identifier]


def listed(call, identifier="a1"):
    return next(item for item in call("list", "--all")["assignments"] if item["id"] == identifier)


@pytest.mark.contract(
    "CAP-DLV-adaptive-assignments#shared-ledger",
    "CAP-DLV-adaptive-assignments#repository-preservation",
)
def test_shared_ledger_and_unchanged_status(repo, call, tmp_path):
    linked = tmp_path / "linked"
    git(repo, "worktree", "add", "-qb", "dev", str(linked))
    before = {root: git(root, "status", "--porcelain") for root in (repo, linked)}
    value = assigned(call, "--worktree", str(linked), "--write", "src/a", "--check", "tests")
    assert value["base"] == git(linked, "rev-parse", "HEAD")
    assert call("list", root=linked)["assignments"][0]["id"] == value["id"]
    assert before == {root: git(root, "status", "--porcelain") for root in before}
    assert listed(call)["checks"] == [{"name": "tests", "command": None}]
    assert "[ASSIGNMENT: a1 status=open" in call("list", text=True)


@pytest.mark.contract("CAP-DLV-adaptive-assignments#overlap", "CAP-DLV-adaptive-assignments#literal-scope")
def test_overlap_and_sequenced_exemption(repo, call):
    assigned(call, "--write", "src/a")
    before = Ledger(repo).path.read_bytes()
    for scope in ("src/a/x.py", "."):
        error = call("new", "--owner", "o", "--goal", "g", "--write", scope, expected=2)
        assert error["error"]["code"] == "ADAPTIVE_SCOPE_OVERLAP"
        assert Ledger(repo).path.read_bytes() == before
    assigned(call, "--write", "src/ab")
    assigned(call, "--write", "src/a", "--depends-on", "a1")


@pytest.mark.contract("CAP-DLV-adaptive-assignments#approach-independence")
@pytest.mark.parametrize("commit", [False, True])
def test_clean_return_and_checks(repo, call, commit):
    assigned(call, "--write", "src", "--check", "tests", *(["--commit"] if commit else []))
    (repo / "src/a").write_text("changed\n")
    if commit:
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "change")
    verified = returned(call, "a1", "--check", "tests=pass", "--strict")
    assert verified["result"] == "pass"
    assert verified["checks"]["commit"]["status"] == ("not-applicable" if commit else "pass")
    call("close", "a1", "--outcome", "integrated")
    assert call("list")["assignments"] == []
    assert call("list", "--all")["assignments"][0]["observed"] is None


@pytest.mark.parametrize("kind", ["committed-rename", "dirty-rename", "untracked"])
@pytest.mark.contract("CAP-DLV-adaptive-assignments#returned-work", "CAP-DLV-adaptive-assignments#changed-paths")
def test_scope_violations(repo, call, kind):
    assigned(call, "--write", "src", "--commit")
    if kind == "untracked":
        (repo / "outside").write_text("outside")
    else:
        git(repo, "mv", "src/a", "outside")
        if kind == "committed-rename":
            git(repo, "commit", "-qm", "rename")
    result = returned(call, expected=1)
    assert result["result"] == "fail"
    assert any(item["path"] == "outside" for item in result["checks"]["scope"]["outside"])
    assert "ADAPTIVE_SCOPE_VIOLATION" in {item["code"] for item in result["errors"]}
    assert listed(call)["status"] == "rejected"


@pytest.mark.contract("CAP-DLV-adaptive-assignments#returned-work")
def test_diverged_final_and_head_moved(repo, call):
    assigned(call, "--write", ".", "--commit")
    base = git(repo, "rev-parse", "HEAD")
    git(repo, "checkout", "--orphan", "other")
    git(repo, "commit", "-qm", "unrelated")
    result = returned(call, expected=1)
    assert result["checks"]["base"]["status"] == "fail"
    assert result["checks"]["scope"]["status"] == "not-run"
    assert returned(call, "a1", "--final", base, expected=1)["checks"]["head"]["status"] == "fail"


@pytest.mark.parametrize(
    "outcome,code", [(None, "ADAPTIVE_CHECK_OUTCOME_MISSING"), ("skipped", "ADAPTIVE_CHECK_NOT_PASSED")]
)
@pytest.mark.contract("CAP-DLV-adaptive-assignments#returned-work")
def test_missing_and_nonpassing_checks(repo, call, outcome, code):
    assigned(call, "--check", "tests", "--check", "lint")
    result = returned(
        call, "a1", "--check", "tests=pass", *(["--check", f"lint={outcome}"] if outcome else []), expected=1
    )
    assert code in {item["code"] for item in result["errors"]}


def test_commit_grant_and_strict_uncommitted(repo, call):
    assigned(call, "--write", "src")
    git(repo, "commit", "--allow-empty", "-qm", "unexpected")
    assert "ADAPTIVE_COMMIT_NOT_GRANTED" in {item["code"] for item in returned(call, expected=1)["errors"]}
    call("close", "a1", "--outcome", "abandoned", "--reason", "retry")
    assigned(call, "--write", "src", "--commit")
    (repo / "src/a").write_text("dirty")
    result = returned(call, "a2", "--strict", expected=1)
    assert result["result"] == "pass"
    assert result["notices"][0]["code"] == "ADAPTIVE_UNCOMMITTED_CHANGES"


@pytest.mark.contract("CAP-DLV-adaptive-assignments#narrowed-children", "CAP-DLV-adaptive-assignments#closing")
def test_deep_nesting_preserves_authority_and_bottom_up_completion(repo, call):
    assigned(call, "--write", "src", "--commit")
    assigned(call, "--parent", "a1", "--write", "src/a", "--commit")
    assigned(call, "--parent", "a2", "--write", "src/a")
    assigned(call, "--parent", "a3", "--write", "src/a")
    for parent, scope, commit in (("a1", "docs", False), ("a3", "src/ab", False), ("a3", "src/a", True)):
        before = Ledger(repo).path.read_bytes()
        error = call(
            "new",
            "--owner",
            "o",
            "--goal",
            "g",
            "--parent",
            parent,
            "--write",
            scope,
            *(["--commit"] if commit else []),
            expected=2,
        )
        assert error["error"]["code"] == "ADAPTIVE_AUTHORITY_NOT_NARROWED"
        assert Ledger(repo).path.read_bytes() == before
    for identifier in ("a1", "a2", "a3"):
        assert returned(call, identifier, expected=1)["checks"]["children"]["status"] == "fail"
        assert (
            call("close", identifier, "--outcome", "abandoned", "--reason", "stop", expected=2)["error"]["code"]
            == "ADAPTIVE_CHILDREN_OUTSTANDING"
        )
    for identifier in ("a4", "a3", "a2", "a1"):
        assert returned(call, identifier)["result"] == "pass"
        call("close", identifier, "--outcome", "integrated")
    assert call("list")["assignments"] == []


@pytest.mark.contract("CAP-DLV-adaptive-assignments#overlap")
def test_deep_nesting_exempts_ancestors_but_not_siblings_or_unrelated_assignments(repo, call):
    assigned(call, "--write", "src")
    assigned(call, "--parent", "a1", "--write", "src/a")
    assigned(call, "--parent", "a2", "--write", "src/a")
    assigned(call, "--parent", "a2", "--write", "src/a", "--depends-on", "a3")
    for parent in ("a2", "a4", None):
        before = Ledger(repo).path.read_bytes()
        error = call(
            "new",
            "--owner",
            "o",
            "--goal",
            "g",
            "--write",
            "src/a",
            *(["--parent", parent] if parent else []),
            expected=2,
        )
        assert error["error"]["code"] == "ADAPTIVE_SCOPE_OVERLAP"
        assert Ledger(repo).path.read_bytes() == before


@pytest.mark.contract("CAP-DLV-adaptive-assignments#closing")
def test_retry_return_close_and_history(repo, call):
    assigned(call, "--check", "tests")
    returned(call, expected=1)
    assert call("close", "a1", "--outcome", "integrated", expected=2)["error"]["code"] == "ARGUMENT_INVALID"
    returned(call, "a1", "--check", "tests=pass")
    assert events(repo).count("returned") == 2
    call("verify", "a1", "--status", "needs_input", expected=1)
    result = call("close", "a1", "--outcome", "integrated", "--reason", "host review", "--strict", expected=1)
    assert result["notices"][0]["code"] == "ADAPTIVE_CLOSED_UNVERIFIED"
    before = Ledger(repo).path.read_bytes()
    for args in ((), ("--status", "completed")):
        assert call("verify", "a1", *args, expected=2)["error"]["code"] == "ADAPTIVE_ASSIGNMENT_CLOSED"
    assert Ledger(repo).path.read_bytes() == before


@pytest.mark.contract("CAP-DLV-adaptive-assignments#resume-observations")
def test_list_observations_missing_moved_and_untouched(repo, call, tmp_path):
    assigned(call)
    observed = call("list")["assignments"][0]["observed"]
    assert observed["attention"] == ["no-changes"]
    linked = tmp_path / "linked"
    git(repo, "worktree", "add", "-qb", "dev", str(linked))
    assigned(call, "--worktree", str(linked), "--commit")
    git(linked, "commit", "--allow-empty", "-qm", "one")
    assert call("list")["assignments"][1]["observed"]["commits"] == 1
    linked.rename(tmp_path / "moved")
    missing = call("list")["assignments"][1]["observed"]
    assert missing["attention"] == ["worktree-missing"]
    assert missing["head"] is None


@pytest.mark.contract("CAP-DLV-adaptive-assignments#changed-paths")
def test_preexisting_dirty_and_nested_repository(repo, call):
    (repo / "old").write_text("preexisting")
    assigned(call, "--write", "vendor")
    nested = repo / "vendor/x"
    nested.mkdir(parents=True)
    git(nested, "init", "-q")
    result = returned(call)
    assert result["changed_paths"]["preexisting_dirty"] == ["old"]
    assert result["notices"][0]["code"] == "ADAPTIVE_PREEXISTING_DIRTY"


@pytest.mark.contract("CAP-DLV-adaptive-assignments#fragment-recovery", "CAP-DLV-adaptive-assignments#shared-ledger")
def test_fragment_repair_invalid_line_and_concurrency(repo, call):
    assigned(call)
    ledger = Ledger(repo)
    with ledger.path.open("ab") as stream:
        stream.write(b'{"partial":')
    assert call("list")["notices"][0]["code"] == "ADAPTIVE_LEDGER_FRAGMENT_IGNORED"
    assigned(call)
    assert call("list")["notices"] == []
    args = [
        sys.executable,
        "-m",
        "devkit_dist",
        "adaptive",
        "assignment",
        "new",
        "--owner",
        "o",
        "--goal",
        "g",
        "-w",
        str(repo),
        "--format",
        "json",
    ]

    def run(_):
        return subprocess.run(args, text=True, capture_output=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(run, range(2)))
    assert all(result.returncode == 0 for result in results), results
    assert len({json.loads(result.stdout)["assignment"]["id"] for result in results}) == 2
    for line in ledger.path.read_text().splitlines():
        json.loads(line)
    with ledger.path.open("ab") as stream:
        stream.write(b"invalid\n")
    assert call("list", expected=2)["error"]["code"] == "ADAPTIVE_LEDGER_UNREADABLE"


@pytest.mark.parametrize(
    "args",
    [
        ("list",),
        ("verify", "a1"),
        ("verify", "a1", "--status", "completed"),
        ("close", "a1", "--outcome", "abandoned", "--reason", "x"),
        ("new", "--owner", "o", "--goal", "g"),
    ],
)
def test_nonrepository_refused(repo, call, tmp_path, args):
    assert call(*args, root=tmp_path, expected=2)["error"]["code"] == "ADAPTIVE_REPOSITORY_UNSUPPORTED"


@pytest.mark.contract("CAP-DLV-adaptive-assignments#shared-ledger")
def test_unborn_and_bare_worktree(repo, call, tmp_path):
    unborn = tmp_path / "unborn"
    unborn.mkdir()
    git(unborn, "init", "-q")
    assert call("list", root=unborn)["assignments"] == []
    assert (
        call("new", "--owner", "o", "--goal", "g", root=unborn, expected=2)["error"]["code"]
        == "ADAPTIVE_REVISION_UNRESOLVED"
    )
    bare = tmp_path / "bare.git"
    git(repo, "clone", "--bare", str(repo), str(bare))
    linked = tmp_path / "bare-linked"
    git(bare, "worktree", "add", str(linked))
    assigned(lambda *args: call(*args, root=linked))
    assert (bare / "devkit/adaptive/ledger.jsonl").is_file()
    assert call("list", root=linked)["summary"]["open"] == 1


def test_invalid_inputs_do_not_append(repo, call):
    for args in [
        ("--id", "BAD"),
        ("--write", "*.py"),
        ("--write", "../escape"),
        ("--check", "=x"),
        ("--governing", "none", "--governing", "docs/x"),
    ]:
        assert call("new", "--owner", "o", "--goal", "g", *args, expected=2)["error"]["code"] == "ARGUMENT_INVALID"
    assert not Ledger(repo).path.exists()


def test_ledger_unwritable_reports_unrecorded(repo, call):
    directory = Ledger(repo).directory
    directory.parent.mkdir(parents=True)
    directory.write_text("blocks creation")
    result = call("new", "--owner", "o", "--goal", "g", expected=2)
    assert result["error"]["code"] == "ADAPTIVE_LEDGER_UNWRITABLE"


@pytest.mark.contract("CAP-DLV-adaptive-assignments#narrowed-children")
def test_readonly_parent_does_not_grant_commit(repo, call):
    assigned(call, "--write", "src")
    result = call("new", "--owner", "o", "--goal", "g", "--parent", "a1", "--commit", expected=2)
    assert result["error"]["code"] == "ADAPTIVE_AUTHORITY_NOT_NARROWED"


def test_symlink_scope_is_normalized_and_both_rename_names_observed(repo, call):
    (repo / "alias").symlink_to("src", target_is_directory=True)
    value = assigned(call, "--write", "alias")
    assert value["write"] == ["src"]
    (repo / "src/a").write_text("changed")
    assert returned(call)["result"] == "pass"


@pytest.mark.parametrize("flag,code", [("--id", "ARGUMENT_INVALID"), ("--base", "ADAPTIVE_REVISION_UNRESOLVED")])
def test_explicit_empty_new_identity_does_not_append(repo, call, flag, code):
    assert call("new", "--owner", "o", "--goal", "g", flag, "", expected=2)["error"]["code"] == code
    assert not Ledger(repo).path.exists()


@pytest.mark.parametrize("value", ["^HEAD", "-h", "--all"])
def test_option_like_or_negated_revision_is_unresolved(repo, call, value):
    result = call("new", "--owner", "o", "--goal", "g", "--base", value, expected=2)
    assert result["error"]["code"] == "ADAPTIVE_REVISION_UNRESOLVED"
    assert not Ledger(repo).path.exists()
    assert assigned(call, "--base", "HEAD")["base"] == git(repo, "rev-parse", "HEAD")


def test_explicit_empty_final_does_not_append(repo, call):
    assigned(call)
    before = Ledger(repo).path.read_bytes()
    result = returned(call, "a1", "--final", "", expected=2)
    assert result["error"]["code"] == "ADAPTIVE_REVISION_UNRESOLVED"
    assert Ledger(repo).path.read_bytes() == before


@pytest.mark.contract("CAP-DLV-adaptive-assignments#resume-observations")
def test_list_reports_unreadable_worktree_and_exits_zero(repo, call, tmp_path):
    linked = tmp_path / "linked"
    git(repo, "worktree", "add", "-qb", "dev", str(linked))
    assigned(call, "--worktree", str(linked))
    git(linked, "switch", "-q", "--orphan", "orphan")
    observed = call("list")["assignments"][0]["observed"]
    assert observed["worktree_state"] == "present"
    assert observed["attention"] == ["worktree-unreadable"]
    assert (observed["head"], observed["commits"], observed["dirty"]) == (None, None, None)
    assert "attention=worktree-unreadable" in call("list", text=True)


def test_given_final_resolves_in_assignment_worktree_which_must_be_present(repo, call, tmp_path):
    linked = tmp_path / "linked"
    git(repo, "worktree", "add", "-qb", "dev", str(linked))
    assigned(call, "--worktree", str(linked), "--commit")
    git(linked, "commit", "--allow-empty", "-qm", "work")
    final = returned(call, "a1", "--final", "HEAD")["final"]
    assert final == git(linked, "rev-parse", "HEAD") != git(repo, "rev-parse", "HEAD")
    assert listed(call)["return"]["final"] == final
    linked.rename(tmp_path / "moved")
    before = Ledger(repo).path.read_bytes()
    result = returned(call, "a1", "--final", "main", expected=2)
    assert result["error"]["code"] == "ADAPTIVE_WORKTREE_UNAVAILABLE"
    assert Ledger(repo).path.read_bytes() == before


def test_malformed_event_data_is_unreadable(repo, call):
    assigned(call)
    with Ledger(repo).path.open("ab") as stream:
        stream.write(b'{"schema":1,"at":"x","event":"verified","id":"a1","data":{}}\n')
    assert call("list", expected=2)["error"]["code"] == "ADAPTIVE_LEDGER_UNREADABLE"


@pytest.mark.parametrize("missing", ["status", "worktree", "base", "depends_on", "dirty_at_assign"])
def test_assigned_event_missing_recorded_field_is_unreadable(repo, call, missing):
    assigned(call)
    path = Ledger(repo).path
    event = json.loads(path.read_bytes())
    del event["data"][missing]
    path.write_text(json.dumps(event) + "\n")
    for command in (("list",), ("verify", "a1")):
        assert call(*command, expected=2)["error"]["code"] == "ADAPTIVE_LEDGER_UNREADABLE"


def test_symlink_loop_scope_is_argument_error(repo, call):
    (repo / "loop").symlink_to("loop")
    assert call("new", "--owner", "o", "--goal", "g", "--write", "loop", expected=2)["error"]["code"] == (
        "ARGUMENT_INVALID"
    )
    assert not Ledger(repo).path.exists()


def test_transaction_body_oserror_is_not_ledger_unwritable(repo):
    with pytest.raises(FileNotFoundError), Ledger(repo).transaction():
        raise FileNotFoundError("body")


@pytest.mark.parametrize("args", [("show", "a1"), ("return", "a1", "--status", "completed")])
def test_show_and_return_are_unknown_commands(repo, call, args):
    assigned(call)
    result = CliRunner().invoke(cli, ["assignment", *args, "-w", str(repo)])
    assert result.exit_code == 2
    assert f"No such command '{args[0]}'" in result.output
    assert events(repo) == ["assigned"]


@pytest.mark.contract("CAP-DLV-adaptive-assignments#resume-observations")
def test_list_item_carries_every_recorded_field(repo, call):
    assigned(call, "--write", "src/a")
    assigned(
        call,
        "--write",
        "src/ab",
        "--commit",
        "--check",
        "tests",
        "--governing",
        "src/a",
        "--depends-on",
        "a1",
        "--stop",
        "on scope doubt",
    )
    returned(call, "a2", "--check", "tests=pass", "--unverified", "perf", "--summary", "done")
    call("close", "a2", "--outcome", "integrated")
    item = listed(call, "a2")
    assert item["goal"] == "deliver" and item["stop"] == "on scope doubt"
    assert (item["commit"], item["write"], item["governing"], item["depends_on"]) == (
        True,
        ["src/ab"],
        ["src/a"],
        ["a1"],
    )
    assert item["checks"] == [{"name": "tests", "command": None}]
    assert item["return"]["checks"] == [{"name": "tests", "outcome": "pass"}]
    assert (item["return"]["unverified"], item["return"]["summary"]) == (["perf"], "done")
    assert item["close"]["outcome"] == "integrated"


@pytest.mark.contract("CAP-DLV-adaptive-assignments#return-with-verification")
def test_verify_with_status_records_return_and_verification_together(repo, call):
    assigned(call, "--write", "src", "--commit", "--check", "tests")
    (repo / "src/a").write_text("changed\n")
    git(repo, "commit", "-qam", "change")
    output = call("verify", "a1", "--status", "completed", "--check", "tests=pass", text=True)
    assert "[VERIFICATION: a1 result=pass" in output
    assert events(repo) == ["assigned", "returned", "verified"]
    records = [json.loads(line) for line in Ledger(repo).path.read_text().splitlines()]
    assert records[1]["at"] == records[2]["at"]
    item = listed(call)
    assert item["status"] == "verified"
    assert item["return"]["final"] == git(repo, "rev-parse", "HEAD")


@pytest.mark.contract("CAP-DLV-adaptive-assignments#return-with-verification")
def test_verify_reverifies_and_refuses_without_appending(repo, call):
    assigned(call, "--check", "tests")
    before = Ledger(repo).path.read_bytes()
    assert call("verify", "a1", expected=2)["error"]["code"] == "ADAPTIVE_ASSIGNMENT_NOT_RETURNED"
    for args in (("--final", "HEAD"), ("--check", "tests=pass"), ("--unverified", "x"), ("--summary", "s")):
        assert call("verify", "a1", *args, expected=2)["error"]["code"] == "ARGUMENT_INVALID"
    assert call("verify", "a1", "--status", "done", expected=2)["error"]["code"] == "ARGUMENT_INVALID"
    assert Ledger(repo).path.read_bytes() == before
    returned(call, "a1", "--check", "tests=pass")
    assert call("verify", "a1")["result"] == "pass"
    assert events(repo) == ["assigned", "returned", "verified", "verified"]
    result = call("verify", "a1", "--status", "needs_input", "--check", "tests=pass", expected=1)
    assert "ADAPTIVE_RETURN_NOT_COMPLETED" in {item["code"] for item in result["errors"]}
    assert events(repo)[-2:] == ["returned", "verified"]
    item = listed(call)
    assert (item["status"], item["return"]["status"]) == ("rejected", "needs_input")
