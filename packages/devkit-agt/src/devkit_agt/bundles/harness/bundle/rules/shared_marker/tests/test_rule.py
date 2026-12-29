"""``RULE-shared-marker`` and ``RULE-shared-marker-placement``, loaded from this folder as devkit loads the deployed copy."""

from __future__ import annotations

from pathlib import Path

import pytest
from devkit_agt.features.rules import Rule, Severity, match_path
from devkit_agt.features.rules.services.testing import check, evaluate, load_rule, opened_files, write_files

RULE = load_rule(__file__, "RULE-shared-marker")
PLACEMENT = load_rule(__file__, "RULE-shared-marker-placement")

CONFIG = """[tool.shared]
topics = ["files", "people"]

[[tool.shared.paths]]
path = "libs"

[[tool.shared.paths]]
path = "web/ui"
for = "web"

[[tool.shared.paths]]
path = "admin/ui"
for = "admin"
"""


def marker(name: str, topic: str = "files", prefix: str = "#") -> str:
    return (
        f'{prefix} [SHARED: {name} topic={topic} summary="Does it"]\n'
        f'{prefix} [USE_WHEN: "needing it"]\n{prefix} [NOT_WHEN: "needing more"]\n'
    )


def python(name: str, topic: str = "files") -> str:
    return marker(name, topic) + f"def {name}(): ...\n"


def script(name: str) -> str:
    return marker(name, "people", "//") + f"export function {name}() {{}}\n"


def run(root: Path, files: dict[str, str], rule: Rule = RULE, **options) -> list[tuple[str, int, str, Severity]]:
    paths = {f"{path}/README.md": "" for path in ("libs", "web/ui", "admin/ui")}
    found = check(rule, root, {".devkit/config.toml": CONFIG, **paths, **files}, **options)
    return [(item.file, item.line, item.message, item.severity) for item in found]


@pytest.mark.contract("CAP-HARN-shared-code#marker-check")
def test_defects_of_a_marker_are_errors(tmp_path: Path) -> None:
    found = run(
        tmp_path,
        {
            "libs/ok.py": python("ok"),
            "libs/order.py": python("order").replace("USE_WHEN", "NOT_WHEN"),
            "libs/topic.py": python("topic", "git"),
            "libs/renamed.py": marker("old") + "def new(): ...\n",
        },
    )
    assert [(file, line, severity) for file, line, _, severity in found] == [
        ("libs/order.py", 1, Severity.ERROR),
        ("libs/renamed.py", 1, Severity.ERROR),
        ("libs/topic.py", 1, Severity.ERROR),
    ]
    assert found[1][2] == "The marker names old but stands above new"
    assert "configured: files, people" in found[2][2]


@pytest.mark.contract("CAP-HARN-shared-code#marker-placement")
def test_a_marker_outside_the_configured_paths_is_a_warning(tmp_path: Path) -> None:
    files = {"app/a.py": python("a")}
    assert run(tmp_path, files) == []
    found = run(tmp_path, files, PLACEMENT)
    assert [(file, severity) for file, _, _, severity in found] == [("app/a.py", Severity.WARNING)]


@pytest.mark.contract("CAP-HARN-shared-code#marker-placement")
def test_a_name_is_marked_once_for_the_tasks_that_see_it(tmp_path: Path) -> None:
    apart = {"web/ui/Picker.tsx": script("Picker"), "admin/ui/Picker.tsx": script("Picker")}
    assert run(tmp_path, apart, PLACEMENT) == []
    twice = run(tmp_path, {"web/ui/old/Picker.tsx": script("Picker")}, PLACEMENT)
    assert [(file, severity) for file, _, _, severity in twice] == [
        ("web/ui/Picker.tsx", Severity.WARNING),
        ("web/ui/old/Picker.tsx", Severity.WARNING),
    ]
    assert "web/ui/old/Picker.tsx:1" in twice[0][2]
    assert "admin" not in twice[0][2]
    everywhere = run(tmp_path, {"libs/picker.py": python("Picker")}, PLACEMENT)
    assert [file for file, *_ in everywhere] == [
        "admin/ui/Picker.tsx",
        "libs/picker.py",
        "web/ui/Picker.tsx",
        "web/ui/old/Picker.tsx",
    ]


@pytest.mark.contract("CAP-HARN-shared-code#unidentified-declaration")
def test_an_unidentified_declaration_is_no_mismatch(tmp_path: Path) -> None:
    assert run(tmp_path, {"libs/a.go": marker("Save", prefix="//") + "func Other() {}\n"}) == []


def test_only_targeted_files_are_reported(tmp_path: Path) -> None:
    files = {"libs/a.py": python("a", "git"), "libs/b.py": python("b", "git")}
    assert [item[0] for item in run(tmp_path, files, targets=["libs/b.py"])] == ["libs/b.py"]


def test_tests_are_left_out_by_default(tmp_path: Path) -> None:
    assert run(tmp_path, {"libs/tests/test_a.py": python("a", "git")}) == []
    settings = {"exclude": ["libs/generated/**"]}
    assert len(run(tmp_path, {"libs/generated/a.py": python("a", "git")}, settings=settings)) == 1


def test_the_configuration_decides_whether_markers_are_checked(tmp_path: Path) -> None:
    files = {"libs/a.py": python("a", "git")}
    assert check(RULE, tmp_path, files) == []
    assert check(RULE, tmp_path, {".devkit/config.toml": ""}) == []
    found = check(RULE, tmp_path, {".devkit/config.toml": "[tool.shared]\ntopics = []\n"})
    assert [(item.file, item.severity) for item in found] == [(".devkit/config.toml", Severity.ERROR)]
    assert check(PLACEMENT, tmp_path) == []


def test_a_configured_path_must_exist_in_every_run(tmp_path: Path) -> None:
    files = {".devkit/config.toml": CONFIG, "libs/a.py": python("a"), "web/ui/b.ts": ""}
    found = check(RULE, tmp_path, files, targets=["libs/a.py"])
    assert [(item.file, item.severity) for item in found] == [(".devkit/config.toml", Severity.ERROR)]
    assert "admin/ui" in found[0].message


@pytest.mark.contract("CAP-HARN-shared-code#marker-placement")
def test_a_task_in_the_inner_of_two_nested_directories_sees_both(tmp_path: Path) -> None:
    config = CONFIG.replace('for = "admin"', 'for = "web/shop"')
    files = {
        ".devkit/config.toml": config,
        "web/ui/Picker.tsx": script("Picker"),
        "admin/ui/Picker.tsx": script("Picker"),
    }
    assert {item.file for item in check(PLACEMENT, tmp_path, files)} == {"web/ui/Picker.tsx", "admin/ui/Picker.tsx"}


@pytest.mark.contract("CAP-HARN-shared-code#marker-placement")
def test_a_linked_file_is_read_once(tmp_path: Path) -> None:
    write_files(tmp_path, {"libs/a.py": python("a")})
    (tmp_path / "libs/link.py").symlink_to("a.py")
    assert run(tmp_path, {}, PLACEMENT) == []
    found = run(tmp_path, {"libs/other.py": python("a")}, PLACEMENT)
    assert [(file, line, severity) for file, line, _, severity in found] == [
        ("libs/a.py", 1, Severity.WARNING),
        ("libs/other.py", 1, Severity.WARNING),
    ]


@pytest.mark.parametrize("rule", [RULE, PLACEMENT], ids=lambda rule: rule.id)
def test_inputs_cover_every_file_the_rule_reads(tmp_path: Path, rule: Rule) -> None:
    write_files(
        tmp_path, {".devkit/config.toml": CONFIG, "libs/a.py": "x = 1\n", "web/ui/a.ts": "", "docs/a.md": "# A\n"}
    )
    assert evaluate(rule, tmp_path, targets=["docs/a.md"]).skipped == [rule.id]
    with opened_files(tmp_path) as opened:
        check(rule, tmp_path)
    inputs = getattr(rule, "inputs", None) or ()
    assert [name for name in sorted(opened) if not any(match_path(pattern, name) for pattern in inputs)] == []
