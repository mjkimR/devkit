from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner, Result
from devkit_dist.cli import cli as devkit_cli
from docs_support.types import Write


def _doc(document_id: str, body: str = "", **fields: str) -> str:
    header = "".join(f"{key}: {value}\n" for key, value in fields.items())
    return f"---\nid: {document_id}\n{header}---\n{body}"


def _docs(*args: str, workspace: Path) -> Result:
    return CliRunner().invoke(devkit_cli, ["docs", *args, "-w", str(workspace)])


@pytest.fixture
def docs(workspace: Path, write: Write) -> Path:
    write(
        "docs/behavior/capabilities/core/CAP-CORE-a.md",
        _doc("CAP-CORE-a", "`UC-b` `UC-gone`\n", status="active", area="core"),
    )
    write(
        "docs/behavior/usecases/core/UC-b.md",
        _doc("UC-b", "`CAP-CORE-a`\n", status="active", title="Usecase B", area="core"),
    )
    write(
        "docs/behavior/usecases/ops/UC-c.md",
        _doc("UC-c", "`CAP-CORE-a`\n", status="proposed", title="Usecase C", area="ops"),
    )
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", status="completed"))
    write("specs/2026-10/20261002-open/spec.md", _doc("SPEC-open", status="draft", title="Open"))
    write("specs/2026-10/20261002-open/tasks.md", "- [x] one\n- [ ] two\n")
    return workspace


@pytest.mark.contract("CAP-DOCS-document-lookup#resolved-documents", "CAP-DOCS-document-lookup#workspace")
def test_resolve(docs: Path) -> None:
    result = _docs("resolve", "UC-b", "SPEC-open", workspace=docs)
    assert result.exit_code == 0
    assert result.stdout.splitlines() == [
        "[DOCUMENT: UC-b kind=usecase status=active path=docs/behavior/usecases/core/UC-b.md]",
        "[DOCUMENT: SPEC-open kind=spec status=draft path=specs/2026-10/20261002-open/spec.md]",
    ]


def test_resolve_help_names_the_workspace_relative_anchor(workspace: Path) -> None:
    result = _docs("resolve", "--help", workspace=workspace)
    assert result.exit_code == 0
    assert "Print the workspace-relative path of each document ID." in result.stdout


@pytest.mark.contract("CAP-DOCS-document-lookup#resolve-errors")
def test_resolve_reports_each_unresolved_id_after_the_resolved_ones(docs: Path) -> None:
    result = _docs("resolve", "UC-b", "UC-none", "UC-other", workspace=docs)
    assert result.exit_code == 2
    assert result.stdout.startswith("[DOCUMENT: UC-b ")
    assert result.stderr.count("(DOCS_ID_UNRESOLVED)") == 2


@pytest.mark.contract("CAP-DOCS-document-lookup#resolve-errors")
def test_resolve_json(docs: Path) -> None:
    result = _docs("resolve", "UC-b", "UC-none", "--format", "json", workspace=docs)
    payload = json.loads(result.stdout)
    assert result.exit_code == 2 and result.stderr == ""
    assert [d["id"] for d in payload["documents"]] == ["UC-b"]
    assert [e["code"] for e in payload["errors"]] == ["DOCS_ID_UNRESOLVED"]


def test_refs_out_marks_dangling_references(docs: Path) -> None:
    result = _docs("refs", "CAP-CORE-a", workspace=docs)
    assert result.exit_code == 0
    assert result.stdout.splitlines() == [
        "[REF: UC-b path=docs/behavior/usecases/core/UC-b.md status=active fields=body count=1]",
        "[REF: UC-gone path=- status=- fields=body count=1]",
        "[PAGE: total=2 offset=0 limit=20 count=2 next=-]",
    ]


def test_refs_in_pages(docs: Path) -> None:
    result = _docs("refs", "CAP-CORE-a", "--direction", "in", "--limit", "1", workspace=docs)
    lines = result.stdout.splitlines()
    assert lines[0].startswith("[REF: UC-b ")
    assert lines[1] == "[PAGE: total=2 offset=0 limit=1 count=1 next=1]"
    assert lines[2] == f"[NEXT_CMD: uv run devkit docs refs CAP-CORE-a --direction in -w {docs} --limit 1 --offset 1]"
    second = _docs("refs", "CAP-CORE-a", "--direction", "in", "--limit", "1", "--offset", "1", workspace=docs)
    assert second.stdout.splitlines()[0].startswith("[REF: UC-c ")


@pytest.mark.contract("CAP-DOCS-document-lookup#refs-errors")
def test_refs_of_an_unknown_id(docs: Path) -> None:
    result = _docs("refs", "UC-none", workspace=docs)
    assert result.exit_code == 2 and "(DOCS_ID_UNRESOLVED)" in result.stderr


def test_feedback_of_a_completed_bundle_is_listed_without_history(docs: Path, write: Write) -> None:
    # AC-01: the bundle's other files stay hidden.
    write("specs/2026-10/20261001-done/feedback/x.md", _doc("FB-x", status="open"))
    payload = json.loads(_docs("list", "feedback", "--status", "open", "--format", "json", workspace=docs).stdout)
    assert [(d["id"], d["historical"]) for d in payload["documents"]] == [("FB-x", False)]
    assert "SPEC-done" not in _docs("list", "spec", workspace=docs).stdout


@pytest.mark.contract("CAP-DOCS-document-lookup#line-fields")
def test_list_hides_history_and_counts_tasks(docs: Path) -> None:
    result = _docs("list", "spec", workspace=docs)
    assert result.stdout.splitlines() == [
        "[DOCUMENT: SPEC-open kind=spec status=draft path=specs/2026-10/20261002-open/spec.md tasks=1/2 title=Open]",
        "[PAGE: total=1 offset=0 limit=20 count=1 next=- hidden=1]",
        f"[HISTORY_CMD: uv run devkit docs list spec --history -w {docs}]",
    ]
    assert "SPEC-done" in _docs("list", "spec", "--history", workspace=docs).stdout


@pytest.mark.parametrize(
    ("args", "ids"),
    [
        ((), ["CAP-CORE-a", "UC-b", "UC-c", "SPEC-open"]),
        (("usecase",), ["UC-b", "UC-c"]),
        (("--status", "Proposed,draft"), ["UC-c", "SPEC-open"]),
        (("--area", "ops"), ["UC-c"]),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-lookup#kinds")
def test_list_filters(docs: Path, args: tuple[str, ...], ids: list[str]) -> None:
    payload = json.loads(_docs("list", *args, "--format", "json", workspace=docs).stdout)
    assert [d["id"] for d in payload["documents"]] == ids


def test_list_has_no_query_filter(docs: Path) -> None:
    """SPEC-remove-unused-cli-options AC-08: ID and title lookup is ``docs search``; ``--query`` is unknown."""
    refused = _docs("list", "--query", "usecase b", workspace=docs)
    assert refused.exit_code == 2 and "No such option '--query'" in refused.stderr


UNKNOWN_STATUS = "(DOCS_LIST_STATUS_UNKNOWN)"


@pytest.fixture
def statuses(workspace: Path, write: Write) -> Path:
    """Specs carrying planned and completed (the completed one historical), feedback carrying open."""
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", status="completed"))
    write("specs/2026-10/20261002-next/spec.md", _doc("SPEC-next", status="planned", title="Next"))
    write("specs/2026-10/20261003-later/spec.md", _doc("SPEC-later", status="Planned", title="Later"))
    write("specs/2026-10/20261002-next/feedback/x.md", _doc("FB-x", status="open"))
    return workspace


@pytest.mark.contract("CAP-DOCS-document-lookup#warnings-and-notices")
def test_list_names_an_unknown_status(statuses: Path) -> None:
    # AC-01: the page and the exit code stay as they were; one notice names the value and the known statuses.
    result = _docs("list", "spec", "--status", "bogus", workspace=statuses)
    assert result.exit_code == 0
    assert result.stdout.splitlines() == ["[PAGE: total=0 offset=0 limit=20 count=0 next=- hidden=0]"]
    assert result.stderr.count(UNKNOWN_STATUS) == 1
    notice = next(line for line in result.stderr.splitlines() if UNKNOWN_STATUS in line)
    assert notice.startswith("[NOTICE]") and "bogus" in notice
    fix = next(line for line in result.stderr.splitlines() if line.startswith("[FIX]"))
    assert fix.endswith("completed, planned")


@pytest.mark.contract("CAP-DOCS-document-lookup#warnings-and-notices")
def test_list_json_carries_the_unknown_status_notice(statuses: Path) -> None:
    # AC-02
    result = _docs("list", "spec", "--status", "bogus", "--format", "json", workspace=statuses)
    payload = json.loads(result.stdout)
    assert result.exit_code == 0 and payload["total"] == 0
    [notice] = payload["notices"]
    assert notice["code"] == "DOCS_LIST_STATUS_UNKNOWN" and "bogus" in notice["message"]
    assert notice["advisory"]["fix"].endswith("completed, planned")


@pytest.mark.contract("CAP-DOCS-document-lookup#filters")
def test_list_names_only_the_unknown_statuses(statuses: Path) -> None:
    # AC-03: the comparison stays case-insensitive and the known value is not named.
    result = _docs("list", "spec", "--status", "Planned,bogus", "--format", "json", workspace=statuses)
    payload = json.loads(result.stdout)
    assert [d["id"] for d in payload["documents"]] == ["SPEC-later", "SPEC-next"]
    [notice] = payload["notices"]
    assert notice["message"].startswith("--status bogus:") and "planned" not in notice["message"]


def test_list_counts_hidden_statuses_as_known(statuses: Path, write: Write) -> None:
    # AC-04: a status on a historical spec, or on a spec of another namespace, is known; a named status shows its
    # historical documents (SPEC-list-terminal-statuses-historical AC-03).
    hidden = _docs("list", "spec", "--status", "completed", workspace=statuses)
    assert hidden.exit_code == 0 and "total=1 " in hidden.stdout
    assert UNKNOWN_STATUS not in hidden.stderr
    write("specs/2026-10/20261004-web/spec.md", _doc("SPEC-web", status="blocked", namespace="web"))
    write(
        ".devkit/config.toml",
        '[[tool.docs.namespaces]]\nname = "api"\npath = "services/api"\n'
        '[[tool.docs.namespaces]]\nname = "web"\npath = "apps/web"\n',
    )
    other = _docs("list", "spec", "--status", "blocked", "--namespace", "api", workspace=statuses)
    assert other.exit_code == 0 and "total=0 " in other.stdout
    assert UNKNOWN_STATUS not in other.stderr


def test_list_without_kinds_counts_every_kind(statuses: Path) -> None:
    # AC-05
    every = _docs("list", "--status", "open", workspace=statuses)
    assert every.exit_code == 0 and "[DOCUMENT: FB-x " in every.stdout
    assert UNKNOWN_STATUS not in every.stderr
    specs = _docs("list", "spec", "--status", "open", "--format", "json", workspace=statuses)
    [notice] = json.loads(specs.stdout)["notices"]
    assert notice["code"] == "DOCS_LIST_STATUS_UNKNOWN" and notice["message"].startswith("--status open:")


def test_list_without_status_values_adds_no_notice(statuses: Path) -> None:
    result = _docs("list", "spec", "--status", ",", "--format", "json", workspace=statuses)
    payload = json.loads(result.stdout)
    assert payload["total"] == 2 and payload["notices"] == []


AREA_NO_MATCH = "(DOCS_LIST_AREA_NO_MATCH)"
AREA_RULE = "CAP-DOCS-document-lookup#area-without-a-match"


def _area_notices(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return [notice for notice in payload["notices"] if notice["code"] == "DOCS_LIST_AREA_NO_MATCH"]


@pytest.mark.contract(AREA_RULE)
def test_list_names_the_areas_when_area_matches_none(docs: Path) -> None:
    # SPEC-docs-list-area-notice AC-01: the page and the exit code stay as they were; one notice names the areas.
    result = _docs("list", "--area", "WT", workspace=docs)
    assert result.exit_code == 0
    assert result.stdout.splitlines() == ["[PAGE: total=0 offset=0 limit=20 count=0 next=- hidden=0]"]
    assert result.stderr.count(AREA_NO_MATCH) == 1
    notice = next(line for line in result.stderr.splitlines() if AREA_NO_MATCH in line)
    assert notice.startswith("[NOTICE]") and "--area WT" in notice
    fix = next(line for line in result.stderr.splitlines() if line.startswith("[FIX]"))
    assert fix.endswith("core, ops")


@pytest.mark.contract(AREA_RULE)
def test_list_area_notice_is_json_data_and_keeps_the_exit(docs: Path) -> None:
    # AC-02: a notice never changes the exit, also under --strict.
    result = _docs("list", "--area", "WT", "--format", "json", "--strict", workspace=docs)
    payload = json.loads(result.stdout)
    assert result.exit_code == 0 and payload["total"] == 0
    [notice] = payload["notices"]
    assert notice["code"] == "DOCS_LIST_AREA_NO_MATCH" and notice["level"] == "NOTICE"


@pytest.mark.contract(AREA_RULE, "CAP-DOCS-document-lookup#filters")
def test_list_area_matching_is_unchanged(docs: Path) -> None:
    # AC-03: a case-insensitive substring matches; a capability ID prefix does not.
    matched = json.loads(_docs("list", "--area", "OP", "--format", "json", workspace=docs).stdout)
    assert [d["id"] for d in matched["documents"]] == ["UC-c"] and _area_notices(matched) == []
    prefix = json.loads(_docs("list", "--area", "CAP-CORE", "--format", "json", workspace=docs).stdout)
    assert prefix["total"] == 0 and len(_area_notices(prefix)) == 1


@pytest.mark.contract(AREA_RULE)
def test_list_area_notice_names_the_areas_of_the_selection(docs: Path) -> None:
    # AC-04: the other filters select the documents whose areas the fix names.
    result = _docs("list", "usecase", "--status", "proposed", "--area", "core", "--format", "json", workspace=docs)
    payload = json.loads(result.stdout)
    assert result.exit_code == 0 and payload["total"] == 0
    [notice] = _area_notices(payload)
    fix = notice["advisory"]["fix"]
    assert fix.endswith(": ops") and "core" not in fix


@pytest.mark.contract(AREA_RULE)
def test_list_area_notice_without_selected_areas(docs: Path) -> None:
    # AC-05
    result = _docs("list", "spec", "--area", "core", "--format", "json", workspace=docs)
    payload = json.loads(result.stdout)
    assert result.exit_code == 0 and payload["total"] == 0
    [notice] = _area_notices(payload)
    assert notice["advisory"]["fix"] == "No selected document has an area; drop --area"


def test_list_area_of_hidden_documents_is_a_match(workspace: Path, write: Write) -> None:
    # Spec Non-Goal 3: an area only a historical document carries matches; hidden reports it.
    write("specs/2026-10/20261001-done/spec.md", _doc("SPEC-done", status="completed", area="legacy"))
    payload = json.loads(_docs("list", "--area", "legacy", "--format", "json", workspace=workspace).stdout)
    assert payload["total"] == 0 and payload["hidden"] == 1 and _area_notices(payload) == []


def test_negative_paging_is_an_argument_error(docs: Path) -> None:
    result = _docs("list", "--limit", "-1", workspace=docs)
    assert result.exit_code == 2 and "(ARGUMENT_INVALID)" in result.stderr


@pytest.mark.contract("CAP-DOCS-document-lookup#warnings-and-notices")
def test_invalid_documents_are_warnings(docs: Path, write: Write) -> None:
    write("docs/bad.md", "---\nid: [x]\n---\n")
    result = _docs("list", "usecase", workspace=docs)
    assert result.exit_code == 0 and "(DOCS_DOCUMENT_INVALID)" in result.stderr
    assert _docs("--strict", "list", workspace=docs).exit_code == 2  # --strict belongs to the command, not the group
    assert _docs("list", "--strict", workspace=docs).exit_code == 1


@pytest.mark.contract("CAP-DOCS-document-lookup#filters")
def test_list_by_entrypoint_overlap(workspace: Path, write: Write) -> None:
    write(
        "docs/behavior/capabilities/core/CAP-CORE-a.md",
        _doc("CAP-CORE-a", status="active", entrypoints="[src/app/search/, src/cli.py]"),
    )
    write("docs/behavior/usecases/core/UC-b.md", _doc("UC-b", status="active", entrypoints="[src/app/search/rank.py]"))
    write("docs/behavior/usecases/core/UC-c.md", _doc("UC-c", status="active"))

    def ids(path: str) -> list[str]:
        return [
            d["id"]
            for d in json.loads(_docs("list", "--file", path, "--format", "json", workspace=workspace).stdout)[
                "documents"
            ]
        ]

    assert ids("src/app/search/rank.py") == ["CAP-CORE-a", "UC-b"]
    assert ids("src/app") == ["CAP-CORE-a", "UC-b"]
    assert ids("src/cli.py") == ["CAP-CORE-a"]
    assert ids("src/other.py") == []
    for invalid in ("/src/app", "src/*.py", "../src", "src/../app"):
        result = _docs("list", "--file", invalid, workspace=workspace)
        assert result.exit_code == 2 and "(DOCS_ENTRYPOINTS_PATH_INVALID)" in result.stderr, invalid


def _feedback(write: Write, name: str, **fields: str) -> None:
    write(f"specs/2026-10/feedback/20261013-{name}.md", _doc(f"FB-{name}", status="open", title=name, **fields))


@pytest.fixture
def feedback(workspace: Path, write: Write) -> Path:
    write(
        "docs/behavior/capabilities/core/CAP-CORE-a.md",
        _doc("CAP-CORE-a", status="open", usecases="[UC-x, UC-y]"),
    )
    _feedback(write, "a", severity="critical", scope="upstream", target='"devkit docs list"', recurring="true")
    _feedback(write, "b", severity="blocked", scope="repo", created_at="2026-10-13", at="2026-10-13T05:25:43Z")
    _feedback(write, "c", severity="noise", scope="upstream")
    _feedback(write, "d", severity="Critical", scope="repo")
    _feedback(write, "e", severity="workaround")
    _feedback(write, "f")
    return workspace


def _ids(workspace: Path, *args: str) -> list[str]:
    result = _docs("list", *args, "--format", "json", workspace=workspace)
    assert result.exit_code == 0, result.output
    return [d["id"] for d in json.loads(result.stdout)["documents"]]


def test_where_keeps_documents_whose_field_is_one_of_the_values(feedback: Path) -> None:
    # AC-01: values compare case-insensitively after trimming.
    assert _ids(feedback, "feedback", "--where", "severity=critical, BLOCKED") == ["FB-a", "FB-d", "FB-b"]


def test_where_items_and_other_filters_combine_with_and(feedback: Path) -> None:
    # AC-02: a document without the field (the capability) never matches.
    assert _ids(feedback, "--where", "severity=critical", "--where", "scope=upstream", "--status", "open") == ["FB-a"]


def test_where_matches_booleans_and_list_elements(feedback: Path) -> None:
    # AC-03
    assert _ids(feedback, "--where", "recurring=true") == ["FB-a"]
    assert _ids(feedback, "--where", "usecases=UC-y") == ["CAP-CORE-a"]
    assert _ids(feedback, "--where", "recurring=false") == []
    assert _ids(feedback, "--where", "created_at=2026-10-13", "--where", "at=2026-10-13T05:25:43+00:00") == ["FB-b"]


@pytest.mark.parametrize("item", ["severity", "=critical", "severity=", "severity=,", " =x"])
@pytest.mark.contract("CAP-DOCS-document-lookup#filters")
def test_malformed_where_is_an_argument_error(feedback: Path, item: str) -> None:
    # AC-04
    result = _docs("list", "--where", item, workspace=feedback)
    assert result.exit_code == 2 and result.stdout == ""
    assert "(ARGUMENT_INVALID)" in result.stderr and f"--where {item}:" in result.stderr


@pytest.mark.contract("CAP-DOCS-document-lookup#order")
def test_feedback_is_ordered_by_severity_within_its_kind(feedback: Path) -> None:
    # AC-05: critical, blocked, workaround, noise, then any other or missing value; ties by ID.
    assert _ids(feedback) == ["CAP-CORE-a", "FB-a", "FB-d", "FB-b", "FB-e", "FB-c", "FB-f"]


@pytest.mark.contract("CAP-DOCS-document-lookup#line-fields")
def test_feedback_lines_and_records_carry_severity_scope_and_target(feedback: Path) -> None:
    # AC-06
    lines = _docs("list", "--where", "scope=upstream", "--where", "severity=critical", workspace=feedback).stdout
    assert lines.splitlines()[0] == (
        "[DOCUMENT: FB-a kind=feedback status=open path=specs/2026-10/feedback/20261013-a.md "
        'severity=critical scope=upstream target="devkit docs list" title=a]'
    )
    capability = _docs("list", "capability", workspace=feedback).stdout.splitlines()[0]
    assert "severity=" not in capability and "scope=" not in capability and "target=" not in capability
    records = {
        d["id"]: d for d in json.loads(_docs("list", "--format", "json", workspace=feedback).stdout)["documents"]
    }
    assert (records["FB-a"]["severity"], records["FB-a"]["scope"], records["FB-a"]["target"]) == (
        "critical",
        "upstream",
        "devkit docs list",
    )
    # A key without a value is left out of the JSON entry.
    assert not {"severity", "scope", "target", "tasks"} & set(records["FB-f"])
    assert "severity" not in records["CAP-CORE-a"]
    assert (
        "[DOCUMENT: FB-f kind=feedback status=open path=specs/2026-10/feedback/20261013-f.md "
        "severity=- scope=- target=- title=f]"
    ) in _docs("list", "feedback", workspace=feedback).stdout.splitlines()


def test_next_page_command_repeats_every_where(feedback: Path) -> None:
    # AC-07
    result = _docs(
        "list",
        "feedback",
        "--where",
        "severity=critical,blocked",
        "--where",
        "scope=repo",
        "--limit",
        "1",
        workspace=feedback,
    )
    assert result.stdout.splitlines()[-1] == (
        "[NEXT_CMD: uv run devkit docs list feedback --where severity=critical,blocked --where scope=repo "
        f"-w {feedback} --limit 1 --offset 1]"
    )


def test_feedback_with_unknown_owner_remains_discoverable(feedback: Path, write: Write) -> None:
    _feedback(write, "ambiguous-owner", severity="workaround", scope="unknown", target='"devkit workflow next"')
    assert _ids(feedback, "feedback", "--status", "open", "--where", "scope=unknown") == ["FB-ambiguous-owner"]
    payload = json.loads(
        _docs("list", "feedback", "--where", "scope=unknown", "--format", "json", workspace=feedback).stdout
    )
    assert payload["documents"][0]["target"] == "devkit workflow next"


@pytest.mark.contract("CAP-DOCS-document-lookup#line-fields")
def test_proposal_lines_and_records_carry_task_kind_and_effort_hints(workspace: Path, write: Write) -> None:
    write(
        "docs/work/proposals/PROP-a/proposal.md",
        _doc(
            "PROP-a",
            status="draft",
            title="Alpha",
            task_kind="feature",
            planning_effort="low",
            dev_effort="high",
        ),
    )
    write(
        "docs/work/proposals/PROP-b/proposal.md",
        _doc("PROP-b", status="accepted", title="Beta"),
    )
    write("docs/behavior/capabilities/core/CAP-CORE-a.md", _doc("CAP-CORE-a", status="active", title="Cap"))

    lines = _docs("list", "proposal", workspace=workspace).stdout.splitlines()
    assert lines[:2] == [
        "[DOCUMENT: PROP-a kind=proposal status=draft path=docs/work/proposals/PROP-a/proposal.md "
        "task_kind=feature planning_effort=low dev_effort=high title=Alpha]",
        "[DOCUMENT: PROP-b kind=proposal status=accepted path=docs/work/proposals/PROP-b/proposal.md "
        "task_kind=- planning_effort=- dev_effort=- title=Beta]",
    ]
    records = {
        d["id"]: d for d in json.loads(_docs("list", "--format", "json", workspace=workspace).stdout)["documents"]
    }
    assert (
        records["PROP-a"]["task_kind"],
        records["PROP-a"]["planning_effort"],
        records["PROP-a"]["dev_effort"],
    ) == ("feature", "low", "high")
    assert not {"task_kind", "planning_effort", "dev_effort", "tasks"} & set(records["PROP-b"])
    assert "planning_effort" not in records["CAP-CORE-a"] and "dev_effort" not in records["CAP-CORE-a"]
    assert _ids(workspace, "proposal", "--where", "planning_effort=low", "--where", "dev_effort=high") == ["PROP-a"]


@pytest.mark.parametrize("status", ["open", "resolved"])
def test_feedback_resolution_status_filter(docs: Path, write: Write, status: str) -> None:
    for state in ("open", "promoted", "resolved"):
        write(f"specs/2026-10/20261001-done/feedback/{state}.md", _doc(f"FB-{state}", status=state))
    result = _docs("list", "feedback", "--status", status, "--format", "json", workspace=docs)
    assert result.exit_code == 0
    assert [d["id"] for d in json.loads(result.stdout)["documents"]] == [f"FB-{status}"]


@pytest.fixture
def aliased(workspace: Path, write: Write) -> Path:
    write(
        "docs/behavior/capabilities/core/CAP-CORE-new.md",
        _doc("CAP-CORE-new", status="active", aliases="[CAP-CORE-old]"),
    )
    write("docs/behavior/usecases/core/UC-r.md", _doc("UC-r", "`CAP-CORE-old` and `CAP-CORE-new`\n", status="active"))
    write("docs/behavior/usecases/core/UC-s.md", _doc("UC-s", "`CAP-CORE-old`\n", status="active"))
    return workspace


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#resolved-documents", "CAP-DOCS-document-model#declaration-across-contracts"
)
def test_resolve_an_alias(aliased: Path) -> None:
    result = _docs("resolve", "CAP-CORE-old", "CAP-CORE-new", workspace=aliased)
    assert result.exit_code == 0 and result.stderr == ""
    path = "docs/behavior/capabilities/core/CAP-CORE-new.md"
    assert result.stdout.splitlines() == [
        f"[DOCUMENT: CAP-CORE-new kind=capability status=active path={path} alias=CAP-CORE-old]",
        f"[DOCUMENT: CAP-CORE-new kind=capability status=active path={path}]",
    ]
    payload = json.loads(_docs("resolve", "CAP-CORE-old", "CAP-CORE-new", "--format", "json", workspace=aliased).stdout)
    assert [(d["id"], d["alias"]) for d in payload["documents"]] == [
        ("CAP-CORE-new", "CAP-CORE-old"),
        ("CAP-CORE-new", None),
    ]
    assert payload["notices"] == []


@pytest.mark.contract("CAP-DOCS-document-lookup#aliases")
def test_refs_with_aliases(aliased: Path) -> None:
    incoming = _docs("refs", "CAP-CORE-new", "--direction", "in", "--format", "json", workspace=aliased)
    items = json.loads(incoming.stdout)["items"]
    assert [(item["id"], len(item["references"])) for item in items] == [("UC-r", 2), ("UC-s", 1)]
    outgoing = _docs("refs", "UC-r", "--format", "json", workspace=aliased)
    items = json.loads(outgoing.stdout)["items"]
    assert [(item["id"], item["path"], len(item["references"])) for item in items] == [
        ("CAP-CORE-new", "docs/behavior/capabilities/core/CAP-CORE-new.md", 2)
    ]
    by_alias = _docs("refs", "CAP-CORE-old", "--direction", "in", "--format", "json", workspace=aliased)
    assert json.loads(by_alias.stdout)["id"] == "CAP-CORE-new"


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#decision-identity",
    "CAP-DOCS-document-lookup#both-directions",
    "CAP-DOCS-document-lookup#scope",
    "CAP-DOCS-document-lookup#source-text",
)
def test_refs_supersedes_both_directions_alias_and_json(workspace: Path, write: Write) -> None:
    write("docs/direction/decisions/old.md", _doc("ADR-old", status="accepted"))
    write(
        "docs/direction/decisions/middle.md",
        _doc(
            "ADR-middle",
            "Supersedes in part `ADR-old`: the `fast` mode.\n",
            supersedes="[ADR-old]",
            status="accepted",
            aliases="[ADR-alias]",
        ),
    )
    write(
        "docs/direction/decisions/new.md",
        _doc("ADR-new", "Supersedes in part `ADR-middle`: retries.\n", supersedes="ADR-middle", status="accepted"),
    )
    outgoing = _docs("refs", "ADR-alias", "--supersedes", workspace=workspace)
    assert outgoing.exit_code == 0, outgoing.output
    assert outgoing.stdout.splitlines() == [
        '[REF: ADR-old path=docs/direction/decisions/old.md status=accepted scope=partial line=7 text="the `fast` mode."]',
        "[PAGE: total=1 offset=0 limit=20 count=1 next=-]",
    ]
    incoming = _docs("refs", "ADR-alias", "--supersedes", "--direction", "in", workspace=workspace)
    assert incoming.exit_code == 0, incoming.output
    assert incoming.stdout.splitlines()[0] == (
        "[REF: ADR-new path=docs/direction/decisions/new.md status=accepted scope=partial line=6 text=retries.]"
    )
    data = json.loads(_docs("refs", "ADR-alias", "--supersedes", "--format", "json", workspace=workspace).stdout)
    assert {key: data[key] for key in ("id", "direction", "supersedes", "total", "offset", "limit", "notices")} == {
        "id": "ADR-middle",
        "direction": "out",
        "supersedes": True,
        "total": 1,
        "offset": 0,
        "limit": 20,
        "notices": [],
    }
    assert data["items"] == [
        {
            "id": "ADR-old",
            "path": "docs/direction/decisions/old.md",
            "status": "accepted",
            "scope": "partial",
            "line": 7,
            "text": "the `fast` mode.",
        }
    ]
    write("docs/direction/decisions/old.md", _doc("ADR-old", status="superseded", superseded_by="ADR-alias"))
    assert "scope=whole" in _docs("refs", "ADR-middle", "--supersedes", workspace=workspace).stdout
    assert "scope=whole" in _docs("refs", "ADR-old", "--supersedes", "--direction", "in", workspace=workspace).stdout


@pytest.mark.contract("CAP-DOCS-document-lookup#both-directions", "CAP-DOCS-document-lookup#source-text")
def test_refs_supersedes_pages_and_marks_an_unresolved_entry(workspace: Path, write: Write) -> None:
    write("docs/direction/decisions/a.md", _doc("ADR-a", status="accepted"))
    write("docs/direction/decisions/b.md", _doc("ADR-b", status="accepted"))
    write("docs/direction/decisions/new.md", _doc("ADR-new", supersedes="[ADR-b, ADR-gone, ADR-a]", status="accepted"))
    first = _docs("refs", "ADR-new", "--supersedes", "--limit", "2", workspace=workspace)
    assert first.exit_code == 0, first.output
    assert first.stdout.splitlines() == [
        "[REF: ADR-a path=docs/direction/decisions/a.md status=accepted scope=partial line=- text=-]",
        "[REF: ADR-b path=docs/direction/decisions/b.md status=accepted scope=partial line=- text=-]",
        "[PAGE: total=3 offset=0 limit=2 count=2 next=2]",
        f"[NEXT_CMD: uv run devkit docs refs ADR-new --supersedes --direction out -w {workspace} --limit 2 --offset 2]",
    ]
    rest = _docs(
        "refs", "ADR-new", "--supersedes", "--limit", "2", "--offset", "2", "--format", "json", workspace=workspace
    )
    assert json.loads(rest.stdout)["items"] == [
        {"id": "ADR-gone", "path": None, "status": None, "scope": "partial", "line": None, "text": None}
    ]


@pytest.mark.parametrize(
    "document_id,code",
    [
        ("CAP-CORE-a", "ARGUMENT_INVALID"),
        ("CAP-CORE-a#some-rule", "ARGUMENT_INVALID"),
        ("ADR-unknown", "DOCS_ID_UNRESOLVED"),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-lookup#decision-identity", "CAP-HARN-command-mount#errors-are-advisories")
def test_refs_supersedes_errors(docs: Path, document_id: str, code: str) -> None:
    result = _docs("refs", document_id, "--supersedes", workspace=docs)
    assert result.exit_code == 2 and code in result.stderr
    if code == "ARGUMENT_INVALID":
        assert "Pass an ADR or PADR ID or alias" in result.stderr


def test_refs_without_supersedes_is_unchanged_by_the_flag(docs: Path) -> None:
    result = _docs("refs", "CAP-CORE-a", workspace=docs)
    assert result.exit_code == 0, result.output
    assert result.stdout.splitlines() == [
        "[REF: UC-b path=docs/behavior/usecases/core/UC-b.md status=active fields=body count=1]",
        "[REF: UC-gone path=- status=- fields=body count=1]",
        "[PAGE: total=2 offset=0 limit=20 count=2 next=-]",
    ]


def test_the_supersession_command_is_gone(docs: Path) -> None:
    result = _docs("supersession", "ADR-unknown", workspace=docs)
    assert result.exit_code == 2
    assert "No such command 'supersession'" in result.stderr
