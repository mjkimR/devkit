"""``RULE-invariant-model``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from collections.abc import Mapping
from pathlib import Path

import pytest
from devkit_agt.features.rules import RuleContext, Violation, evaluate_rules, git_snapshot
from devkit_agt.features.rules.services.testing import check, load_rule, opened_files, write_files

RULE = load_rule(__file__)
FRESH = "CAP-GOV-spec-rules#model-freshness"
MANIFEST_RULE = "CAP-GOV-spec-rules#model-manifest"
TARGETS = "CAP-GOV-spec-rules#model-check-targets"

DOCUMENT = "docs/direction/invariants/shop/INV-order.md"
MODEL = "docs/direction/invariants/shop/INV-order/model"
CONFIG = ".devkit/config.toml"
PIN = f"""[tool.docs.models]
path = "~/missing/checker.jar"
version = "1.7.4"
sha256 = "{"0" * 64}"
"""
TEXT = """---
id: INV-order
title: Orders
status: active
area: shop
---
# [INV-order] Orders

## 1. Subject

An order is open or owned.

## 2. Rules

1. **One owner**: An order MUST have one owner, see `CAP-SHOP-order#owner`.
2. **Named owner**: An owner MUST have a name.
"""
MANIFEST = """[rules]
model = ["INV-order#one-owner"]
uncovered = ["INV-order#named-owner"]

[[run]]
config = "Holds.cfg"
module = "Orders"
expect = "holds"
"""
FILES: dict[str, str | bytes] = {
    CONFIG: PIN,
    DOCUMENT: TEXT,
    f"{MODEL}/model.toml": MANIFEST,
    f"{MODEL}/Orders.tla": '{"one-owner"}',
    f"{MODEL}/Holds.cfg": "",
}


def _sha(value: object) -> str:
    text = value if isinstance(value, str) else json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def _record(document: str = "INV-order", **changed: str) -> str:
    """The record of a passing run of ``FILES``, its digests written out so that a changed format fails here."""
    run = {"config": "Holds.cfg", "module": "Orders", "expect": "holds", "violates": None, "timeout_seconds": None}
    inputs = {
        "checker": _sha({"version": "1.7.4", "sha256": "0" * 64}),
        "file:Holds.cfg": _sha(""),
        "file:Orders.tla": _sha('{"one-owner"}'),
        "manifest": _sha({"model": [f"{document}#one-owner"], "run": [run]}),
        "rule:one-owner": _sha("**One owner**: An order MUST have one owner, see `<document>#owner`."),
        "subject": _sha("An order is open or owned."),
    } | changed
    record = {"version": 1, "document": document, "digest": _sha(sorted(inputs.items())), "inputs": inputs}
    return json.dumps(record, indent=2, sort_keys=True) + "\n"


PASSED: dict[str, str | bytes] = {**FILES, f"{MODEL}/record.json": _record()}


def _found(violations: list[Violation]) -> list[tuple[str, str]]:
    return [(v.file, v.message) for v in violations]


def _stale(*names: str) -> str:
    return (
        f"the model of INV-order has not passed since these inputs changed: {', '.join(names)}; "
        "run `uv run devkit docs model check INV-order`"
    )


@pytest.mark.contract(FRESH)
def test_a_recorded_model_reports_nothing_and_starts_no_program(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_files(tmp_path, PASSED)
    started: list[object] = []
    original = subprocess.Popen.__init__

    def record(self: subprocess.Popen[bytes], args: object, *rest: object, **options: object) -> None:
        started.append(args)
        original(self, args, *rest, **options)  # type: ignore[arg-type]

    monkeypatch.setattr(subprocess.Popen, "__init__", record)
    with opened_files(tmp_path) as opened:
        assert check(RULE, tmp_path) == []
    assert all(isinstance(args, (list, tuple)) and args[0] == "git" for args in started)  # the file listing
    assert f"{MODEL}/record.json" in opened


@pytest.mark.contract(FRESH)
@pytest.mark.parametrize(
    ("path", "old", "new", "names"),
    [
        (DOCUMENT, "MUST have one owner", "MAY have one owner", ("rule:one-owner",)),
        (DOCUMENT, "#owner`", "#name`", ("rule:one-owner",)),
        (DOCUMENT, "open or owned", "open, owned or lost", ("subject",)),
        (f"{MODEL}/Orders.tla", '{"', '{ "', ("file:Orders.tla",)),
        (f"{MODEL}/model.toml", '"holds"', '"holds"\ntimeout_seconds = 5', ("manifest",)),
        (CONFIG, "1.7.4", "1.8.0", ("checker",)),
        (CONFIG, "0" * 64, "1" * 64, ("checker",)),
    ],
)
def test_a_changed_input_is_named(tmp_path: Path, path: str, old: str, new: str, names: tuple[str, ...]) -> None:
    text = str(PASSED[path])
    assert old in text
    found = check(RULE, tmp_path, {**PASSED, path: text.replace(old, new)})
    assert _found(found) == [(DOCUMENT, _stale(*names))]
    assert (found[0].line, str(found[0].severity), found[0].fixable) == (1, "error", False)


@pytest.mark.contract(FRESH)
def test_every_changed_input_is_named_once(tmp_path: Path) -> None:
    files = {**PASSED, DOCUMENT: TEXT.replace("one owner,", "an owner,").replace("open or", "new or")}
    files[f"{MODEL}/Extra.tla"] = "x"
    assert _found(check(RULE, tmp_path, files)) == [
        (DOCUMENT, _stale("file:Extra.tla", "rule:one-owner", "subject")),
    ]


@pytest.mark.contract(FRESH)
@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("MUST have one owner", "MUST\n   have  one owner"),
        ("**One owner**: An", "**One owner**: [planned] Replaces **Single owner**. An"),
        ("`CAP-SHOP-order#owner`", "`CAP-SHOP-purchase#owner`"),
        ("have a name", "have two names"),
    ],
)
def test_a_change_of_no_input_reports_nothing(tmp_path: Path, old: str, new: str) -> None:
    assert check(RULE, tmp_path, {**PASSED, DOCUMENT: TEXT.replace(old, new)}) == []


@pytest.mark.contract(FRESH)
@pytest.mark.parametrize(
    ("record", "reason"),
    [
        (None, "the model of INV-order has no run record record.json"),
        ("<<<<<<< ours\n", "is no valid JSON"),
        ("{}\n", "has the version None, not 1"),
        (_record().replace('"version": 1', '"version": 2'), "has the version 2, not 1"),
        (_record().replace('"digest"', '"digests"'), "is malformed"),
        (_record("INV-other"), "belongs to INV-other"),
    ],
)
def test_a_record_that_cannot_count_is_reported(tmp_path: Path, record: str | None, reason: str) -> None:
    files = {**FILES, **({f"{MODEL}/record.json": record} if record is not None else {})}
    ((file, message),) = _found(check(RULE, tmp_path, files))
    assert file == DOCUMENT
    assert reason in message
    assert "run `uv run devkit docs model check INV-order`" in message


@pytest.mark.contract(FRESH)
def test_a_merge_of_two_runs_is_reported(tmp_path: Path) -> None:
    record = json.loads(_record()) | {"digest": "a" * 64}
    ((file, message),) = _found(check(RULE, tmp_path, {**FILES, f"{MODEL}/record.json": json.dumps(record)}))
    assert file == DOCUMENT
    assert "no single run covered the present combination" in message


@pytest.mark.contract(MANIFEST_RULE)
def test_a_broken_manifest_names_each_entry(tmp_path: Path) -> None:
    files = {**PASSED, DOCUMENT: TEXT + "3. **New**: A new rule.\n", f"{MODEL}/Other.cfg": ""}
    found = _found(check(RULE, tmp_path, files))
    assert [file for file, _ in found] == [DOCUMENT, DOCUMENT]
    assert found[0][1].endswith("Other.cfg: the configuration has no [[run]] entry")
    assert found[1][1].endswith("[rules] INV-order#new: the rule stands in neither model nor uncovered")
    assert all(message.startswith("MODEL_MANIFEST_INVALID: the model of INV-order: ") for _, message in found)


@pytest.mark.contract(MANIFEST_RULE)
def test_a_directory_without_a_manifest_is_reported(tmp_path: Path) -> None:
    files = {DOCUMENT: TEXT, CONFIG: PIN, f"{MODEL}/notes.txt": "later"}
    assert _found(check(RULE, tmp_path, files)) == [
        (DOCUMENT, "MODEL_MANIFEST_INVALID: the model of INV-order: model.toml is missing")
    ]


@pytest.mark.contract("CAP-DOCS-invariant-models#invalid-pin")
def test_a_missing_pin_is_reported_only_for_a_model(tmp_path: Path) -> None:
    files = {path: text for path, text in PASSED.items() if path != CONFIG}
    ((file, message),) = _found(check(RULE, tmp_path / "a", files))
    assert file == DOCUMENT
    assert message.startswith("MODEL_CHECKER_UNDECLARED: the model of INV-order: ")
    ((_, message),) = _found(check(RULE, tmp_path / "b", {**PASSED, CONFIG: PIN.replace("sha256", "sha")}))
    assert message.startswith("MODEL_CHECKER_UNDECLARED: ")
    assert check(RULE, tmp_path / "c", {DOCUMENT: TEXT, CONFIG: "[tool.docs.models]\nx = 1\n"}) == []


@pytest.mark.contract(FRESH, MANIFEST_RULE)
def test_a_retired_document_and_other_projects_report_nothing(tmp_path: Path) -> None:
    archived = {path.replace("docs/", "docs/_archive/", 1): text for path, text in FILES.items() if path != CONFIG}
    archived[DOCUMENT.replace("docs/", "docs/_archive/", 1)] = TEXT.replace("status: active", "status: Retired")
    assert check(RULE, tmp_path / "a", archived) == []
    assert check(RULE, tmp_path / "b", {"docs/a.md": "# A\n"}) == []


@pytest.mark.contract(FRESH)
def test_a_model_of_a_namespace_is_checked(tmp_path: Path) -> None:
    files = {path.replace("docs/", "docs/packages/api/", 1): text for path, text in FILES.items() if path != CONFIG}
    files[CONFIG] = f'[[tool.docs.namespaces]]\nname = "api"\npath = "api"\n\n{PIN}'
    ((file, message),) = _found(check(RULE, tmp_path, files))
    assert file == "docs/packages/api/direction/invariants/shop/INV-order.md"
    assert "has no run record" in message


@pytest.mark.contract(TARGETS)
@pytest.mark.parametrize(
    ("targets", "place"),
    [
        ((DOCUMENT,), DOCUMENT),
        ((DOCUMENT, f"{MODEL}/Orders.tla"), DOCUMENT),
        ((f"{MODEL}/Orders.tla",), f"{MODEL}/Orders.tla"),
        ((f"{MODEL}/Orders.tla", f"{MODEL}/record.json"), f"{MODEL}/record.json"),
        ((f"{MODEL}/Orders.tla", CONFIG), f"{MODEL}/Orders.tla"),
        ((CONFIG,), CONFIG),
        (("docs/other.md",), None),
    ],
)
def test_the_finding_stands_at_a_targeted_file(tmp_path: Path, targets: tuple[str, ...], place: str | None) -> None:
    files = {**PASSED, f"{MODEL}/Orders.tla": '{ "one-owner"}', "docs/other.md": "# Other\n"}
    found = _found(check(RULE, tmp_path, files, targets=targets))
    assert found == ([(place, _stale("file:Orders.tla"))] if place else [])


@pytest.mark.contract(TARGETS)
def test_a_targeted_configuration_checks_every_model(tmp_path: Path) -> None:
    second = {
        path.replace("INV-order", "INV-other"): str(text).replace("INV-order", "INV-other")
        for path, text in FILES.items()
    }
    found = check(RULE, tmp_path, {**FILES, **second, CONFIG: PIN}, targets=(CONFIG,))
    assert [v.file for v in found] == [CONFIG, CONFIG]
    assert ["INV-order " in found[0].message, "INV-other " in found[1].message] == [True, True]


@pytest.mark.contract(TARGETS)
def test_an_excluded_document_is_not_checked(tmp_path: Path) -> None:
    assert check(RULE, tmp_path, FILES, exclude=("docs/direction/**",)) == []
    assert check(RULE, tmp_path, targets=(CONFIG,), exclude=("docs/direction/**",)) == []


def _git(root: Path, *args: str) -> None:
    identity = ("-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false")
    subprocess.run(["git", *identity, *args], cwd=root, check=True, capture_output=True)


def _staged(root: Path) -> list[tuple[str, str]]:
    snapshot = git_snapshot(root, staged=True)
    ctx = RuleContext(workspace_root=root, changed_files=list(snapshot.changed), snapshot=snapshot)
    result = evaluate_rules(ctx, [RULE])
    assert result.errors == []
    return _found(result.violations)


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    root = tmp_path / "repository"
    files: Mapping[str, str | bytes] = {**PASSED, "docs/other.md": "# Other\n"}
    write_files(root, files)
    _git(root, "init", "-q")
    _git(root, "add", ".")
    _git(root, "commit", "-qm", "base")
    return root


@pytest.mark.contract(TARGETS)
@pytest.mark.parametrize(
    ("deleted", "message"),
    [
        ("record.json", "the model of INV-order has no run record record.json"),
        ("model.toml", "model.toml is missing"),
        ("Orders.tla", "no module file Orders.tla"),
    ],
)
def test_a_deleted_model_file_is_reported_at_the_document(repository: Path, deleted: str, message: str) -> None:
    _git(repository, "rm", "-q", f"{MODEL}/{deleted}")
    found = _staged(repository)
    assert found
    assert {file for file, _ in found} == {DOCUMENT}
    assert any(message in text for _, text in found)


@pytest.mark.contract(TARGETS)
def test_a_snapshot_without_the_model_reports_only_its_own_changes(repository: Path) -> None:
    _git(repository, "rm", "-q", "docs/other.md")
    assert _staged(repository) == []
    _git(repository, "rm", "-q", CONFIG)
    ((file, message),) = _staged(repository)
    assert file == CONFIG
    assert message.startswith("MODEL_CHECKER_UNDECLARED")
    _git(repository, "reset", "-q", "--hard")
    _git(repository, "rm", "-qr", MODEL)
    assert _staged(repository) == []
