"""Drive the mounted docs graph commands against real Markdown and the optional reader."""

from __future__ import annotations

import json
import shlex
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from devkit_dist.cli import cli
from docs_support.contract import write_file, write_project
from docs_support.graph_engine import ENGINE_SUPPORTED, needs_engine

SEED = "CAP-DOCS-document-model#outcome-traces"
SOURCE = "docs/lookup.md"
BODY = (
    "---\nid: CAP-DOCS-document-lookup\n---\n"
    "1. **Related decisions**: see `CAP-DOCS-old#outcome-traces` and `CAP-DOCS-old#outcome-traces`.\n"
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = write_project(tmp_path, capabilities=False)
    write_file(
        root,
        "docs/model.md",
        "---\nid: CAP-DOCS-document-model\naliases: [CAP-DOCS-old]\n---\n1. **Outcome traces**: follow decisions.\n",
    )
    write_file(root, SOURCE, BODY)
    write_file(root, "docs/viewer.md", "---\nid: UC-viewer\n---\nSee `CAP-DOCS-document-lookup`.\n")
    return root


def _run(root: Path, *args: str, code: int = 0) -> str:
    result = CliRunner().invoke(cli, ["docs", "graph", *args, "-w", str(root)])
    assert result.exit_code == code, (result.output, result.exception)
    if "json" in args:
        assert not result.stderr
    return result.stdout


def _data(root: Path, *args: str, code: int = 0) -> dict[str, Any]:
    return json.loads(_run(root, *args, "--format", "json", code=code))


def test_schema_exposes_labels_filters_and_runnable_queries(project: Path) -> None:
    schema = _data(project, "schema")
    assert schema["labels"] == ["Document", "Unresolved", "Interaction", "ContentItem", "Step"]
    assert schema["relationships"] == [
        "REFERENCES",
        "DEPENDS_ON",
        "SUPERSEDES",
        "HAS_INTERACTION",
        "ON_ITEM",
        "SERVES",
        "TARGETS",
        "USES_CAPABILITY",
    ]
    assert schema["matrices"] == ["element-action", "step-element"]
    assert "feedback" in schema["properties"]["Interaction"]
    assert "rule_error" in schema["properties"]["USES_CAPABILITY"]
    assert "fragment" in schema["properties"]["relationships"]
    assert set(schema["filters"]) == {"history", "namespace"}
    assert set(schema["directions"]) == {"in", "out"}
    assert "OPTIONAL MATCH" in schema["grammar"]
    assert schema["limits"]["max_hops"] == 3
    assert schema["limits"]["timeout_seconds"] == 10
    text = _run(project, "schema")
    assert "[MATRICES: element-action,step-element " in text
    assert "[RELATIONSHIPS: USES_CAPABILITY properties=occurrence,written,fragment,rule_error]" in text
    commands = [line for line in text.splitlines() if line.startswith("[EXAMPLE_CMD: ")]
    assert len(commands) == len(schema["examples"]) == 3
    for command, example in zip(commands, schema["examples"], strict=True):
        statement, option, params = shlex.split(command[:-1])[-3:]
        assert option == "--params"
        assert (statement, json.loads(params)) == (example["statement"], example["params"])


def test_trace_alias_incoming_and_reopen_each_occurrence(project: Path) -> None:
    args = ("paths", "CAP-DOCS-old#outcome-traces", "--direction", "in", "--depth", "2", "--history")
    result = _data(project, *args)
    first, second = result["hops"]
    handle = first["handle"]
    assert result["paths"] == [[handle], [handle, second["handle"]]]
    assert not result["truncated"]
    assert first["count"] == 2
    assert (first["source_rule"], first["fragments"]) == (
        "related-decisions",
        [{"fragment": "outcome-traces", "count": 2}],
    )
    summary = _run(project, *args)
    assert "[SHARED: relation=REFERENCES]" in summary
    assert "source=CAP-DOCS-document-lookup#related-decisions target=CAP-DOCS-document-model" in summary
    assert "rules=outcome-traces count=2" in summary and "rules=- count=1" in summary
    assert f"[HOP: 1 handle={handle} " in summary
    assert f"[HOP: 2 handle={second['handle']} " in summary
    assert summary.count(handle) == summary.count(second["handle"]) == 1
    assert first["source_path"] == second["target_path"] == SOURCE
    assert summary.count(SOURCE) == 1 and "direction=in" in summary
    assert "[PATH: 1]" in summary and "[PATH: 1,2]" in summary
    assert _data(project, *args, "--limit", "1")["truncated"]

    page = ("detail", handle, "--limit", "1")
    first_page = _data(project, *page)
    assert first_page["next"] == 1 and first_page["truncated"]
    second_page = _data(project, *page, "--offset", "1")
    assert second_page["next"] is None and not second_page["truncated"]
    a, b = first_page["occurrences"] + second_page["occurrences"]
    assert a["line"] == b["line"] == 4 and a["column"] < b["column"]
    for item in (a, b):
        assert item["written"] == "CAP-DOCS-old"
        assert item["path"] == SOURCE and item["field"] == "body"
        assert BODY[item["start"] : item["end"]] == "CAP-DOCS-old#outcome-traces"
    text = _run(project, *page)
    assert "[PAGE: total=2 offset=0 limit=1 count=1 next=1]" in text
    assert f"graph detail {handle} --limit 1 -w " in text and "--offset 1]" in text
    assert "proposed" not in text and "occurrence=" not in text

    write_file(project, "docs/unrelated.md", "---\nid: UC-unrelated\n---\n")
    assert _data(project, *page) == first_page
    write_file(project, SOURCE, BODY.replace("see", "see also"))
    stale = _data(project, *page, code=2)
    assert "graph paths" in stale["error"]["advisory"]["fix"]


def test_retain_each_disambiguating_path_in_text(project: Path) -> None:
    for filename in ("first", "second"):
        write_file(project, f"docs/{filename}.md", f"---\nid: UC-shared\n---\n`{SEED}` `{SEED.split('#')[0]}`\n")
    text = _run(project, "paths", SEED.split("#")[0], "--direction", "in")
    assert text.count("source=UC-shared rules=-,outcome-traces count=2") == 2
    assert text.count("docs/first.md") == text.count("docs/second.md") == text.count("docs/model.md") == 1


def test_matrix_text_keeps_shared_facts_handles_detail_and_next_command(project: Path) -> None:
    write_file(
        project,
        "docs/view.md",
        "---\nid: UX-view\naliases: [UX-alias]\n---\n## Interactions\n"
        "| Trigger | Step | From | To | Target | Capability | Feedback |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        "| Open | global: menu | ready | busy | close | | Show progress |\n"
        "| Save | global: menu | ready | done | close | | Show result |\n",
    )
    args = ("paths", "UX-alias", "--matrix", "step-element", "--history", "--namespace", "global")
    first, second = _data(project, *args)["routes"]
    text = _run(project, *args)
    assert "[MATRIX: step-element seed=UX-view direction=out]" in text
    assert text.count("global: menu") == text.count("docs/view.md") == 1
    for route in (first, second):
        assert text.count(route["handle"]) == 1 and f"trigger={route['trigger']}" in text
    assert "Show progress" not in text
    detail = _run(project, "detail", first["handle"])
    assert 'feedback="Show progress"' in detail and "reason=terminal" in detail
    page = _run(project, *args, "--limit", "1", "--format", "text")
    assert "[PAGE: total=2 offset=0 limit=1 count=1 next=1]" in page
    command = shlex.split(page.split("[NEXT_CMD: ")[1].splitlines()[0][:-1])
    assert command[command.index("-w") + 1] == str(project)
    assert command[command.index("--format") + 1] == "text"
    assert command[-2:] == ["--offset", "1"]
    assert second["handle"] in _run(project, *args, "--limit", "1", "--offset", "1")


def test_recover_oversized_fragment_and_following_citation(project: Path) -> None:
    oversized = "CAP-DOCS-old#" + "a" * 70_000
    normal = "UC-viewer"
    text = f"---\nid: UC-large\n---\nπ `{oversized}` then `{normal}`.\n"
    write_file(project, "docs/large.md", text)
    result = _data(project, "paths", "UC-large")
    assert result["truncated"]
    omitted, other = result["hops"]
    assert omitted["omitted"] and omitted["handle"] != other["handle"]
    for hop, expected in ((omitted, oversized), (other, normal)):
        raw = _run(project, "detail", hop["handle"], "--format", "json")
        assert len(raw.encode()) <= 65_536
        page = json.loads(raw)
        assert page["total"] == 1 and page["next"] is None
        (item,) = page["occurrences"]
        assert item.get("omitted", False) is (hop is omitted)
        assert item["line"] == 4 and item["field"] == "body"
        source = (project / item["path"]).read_text(encoding="utf-8")
        assert source[item["start"] : item["end"]] == expected
        assert source.splitlines()[3][item["column"] - 1 :].startswith(expected)


def test_history_selection_and_unresolved_targets(project: Path) -> None:
    write_file(project, "docs/direction/decisions/ADR-old.md", "---\nid: ADR-old\nstatus: superseded\n---\n")
    write_file(project, "docs/next.md", "---\nid: ADR-next\nsupersedes: ADR-old\n---\n`UC-gone`\n")
    args = ("paths", "ADR-next", "--namespace", "global")
    (missing,) = _data(project, *args)["hops"]
    assert missing["target"] == "UC-gone" and missing["reason"] == "missing"
    assert "reason=missing" in _run(project, *args)
    hops = _data(project, *args, "--history")["hops"]
    assert {(hop["relation"], hop["target"]) for hop in hops} == {("SUPERSEDES", "ADR-old"), ("REFERENCES", "UC-gone")}


def test_warnings_survive_strict_output_and_refusal(project: Path) -> None:
    write_file(project, "docs/bad.md", "---\nid: [x]\n---\n")
    strict = _data(project, "paths", SEED, "--strict", code=1)
    assert strict["notices"][0]["code"] == "DOCS_DOCUMENT_INVALID"
    refused = _data(project, "paths", "CAP-DOCS-old#missing", code=2)
    assert refused["error"]["code"] == "DOCS_RULE_UNRESOLVED"
    assert refused["notices"] == strict["notices"]


@pytest.mark.parametrize(
    "args",
    [
        ("paths", SEED, "--depth", "4"),
        ("paths", SEED, "--direction", "both"),
        ("paths", SEED, "--namespace", "unknown"),
        ("paths", SEED, "--limit", "0"),
        ("paths", SEED, "--offset", "-1"),
        ("paths", SEED, "--matrix", "step-element"),
        ("paths", "UC-viewer", "--matrix", "element-action"),
        ("paths", "UX-view", "--matrix", "unknown"),
        ("paths", "UX-view", "--matrix", "element-action", "--depth", "1"),
        ("paths", "UX-view", "--matrix", "step-element", "--offset", "-1"),
        ("detail", "m-unknown"),
        ("detail", "h-unknown"),
        ("detail", "c-unknown"),
        ("detail", "unknown", "--offset", "-1"),
        ("query", "MATCH (d:Document) DELETE d"),
        ("query", "MATCH (d:Document) RETURN d.id AS doc", "--params", '{"extra":1}'),
    ],
)
def test_refusals_are_single_json_errors(project: Path, args: tuple[str, ...]) -> None:
    failure = _data(project, *args, code=2)
    assert failure["error"]["code"] == "ARGUMENT_INVALID"
    assert failure["error"]["advisory"]["fix"]
    assert "rows" not in failure


@needs_engine
def test_query_published_examples_and_bound_rows(project: Path) -> None:
    write_file(project, "docs/decision.md", "---\nid: ADR-document-graph-comparisons\n---\n")
    write_file(project, SOURCE, BODY + "\nSee `ADR-document-graph-comparisons`.\n")
    rule, bounded, incoming = _data(project, "schema")["examples"]
    assert _data(project, "query", incoming["statement"], "--params", json.dumps(incoming["params"]))["rows"] == []
    result = _data(project, "query", rule["statement"], "--params", json.dumps(rule["params"]))
    assert result["columns"] == ["direct", "indirect"]
    assert result["rows"] == [{"direct": "CAP-DOCS-document-lookup", "indirect": "UC-viewer"}]
    args = ("query", bounded["statement"], "--params", json.dumps(bounded["params"]))
    assert _data(project, *args)["rows"] == [{"source": "CAP-DOCS-document-lookup"}, {"source": "UC-viewer"}]
    model = ("query", bounded["statement"], "--params", json.dumps({"id": "CAP-DOCS-document-model"}))
    assert _data(project, *model)["rows"] == [{"source": "CAP-DOCS-document-lookup"}, {"source": "UC-viewer"}]
    assert _run(project, *args, "--limit", "1").splitlines() == [
        "[COLUMNS: source]",
        "[ROW: source=CAP-DOCS-document-lookup]",
        "[SUMMARY: rows=1 truncated=yes]",
    ]


@pytest.mark.parametrize("suffix", ["", "#entry"])
def test_alias_keeps_original_document_across_view_filters(project: Path, suffix: str) -> None:
    config = project / ".devkit/config.toml"
    with config.open("a", encoding="utf-8") as stream:
        stream.write(
            '\n[[tool.docs.namespaces]]\nname="api"\npath="api"\n[[tool.docs.namespaces]]\nname="web"\npath="web"\n'
        )
    for name in ("api", "web"):
        alias = "aliases: [CAP-X-unique]\n" if name == "web" else ""
        write_file(
            project, f"docs/packages/{name}/dup.md", f"---\nid: CAP-X-dup\n{alias}---\n1. **Entry**: see `UC-{name}`.\n"
        )
    args = ("paths", "CAP-X-unique" + suffix)
    filtered = _data(project, *args, "--namespace", "api", code=2)
    assert filtered["error"]["code"] == "ARGUMENT_INVALID"
    assert "namespace web, not --namespace api" in filtered["error"]["message"]
    for flags in ([], ["--namespace", "web"]):
        (hop,) = _data(project, *args, *flags)["hops"]
        assert (hop["source_path"], hop["target"]) == ("docs/packages/web/dup.md", "UC-web")


def test_graph_leaves_missing_and_stale_workspace_memos_untouched(project: Path) -> None:
    memo = project / ".devkit/transient/docs/document-index.json"
    memo.parent.mkdir(parents=True, exist_ok=True)
    (hop,) = _data(project, "paths", SEED, "--direction", "in")["hops"]
    assert not memo.exists()
    memo.write_bytes(b"stale")
    _data(project, "detail", hop["handle"])
    assert memo.read_bytes() == b"stale"
    if ENGINE_SUPPORTED:
        _data(project, "query", "MATCH (d:Document) RETURN d.id AS doc LIMIT 1")
        assert memo.read_bytes() == b"stale"


def _fixed(project: Path, failure: dict[str, Any]) -> dict[str, Any]:
    """Run the command in the fix text."""
    words = shlex.split(failure["error"]["advisory"]["fix"].split("`")[1])
    assert words[:4] == ["uv", "run", "devkit", "docs"]
    result = CliRunner().invoke(cli, [*words[3:], "--format", "json"])
    assert result.exit_code == 0, result.output
    return json.loads(result.stdout)


def test_filtered_seed_names_each_filter_and_a_command_that_succeeds(project: Path) -> None:
    tables = "".join(f'[[tool.docs.namespaces]]\nname="{name}"\npath="{name}"\n' for name in ("api", "web"))
    write_file(project, ".devkit/config.toml", tables)
    write_file(
        project, "docs/packages/web/direction/decisions/ADR-old.md", "---\nid: ADR-old\nstatus: superseded\n---\n"
    )
    write_file(project, "docs/packages/web/new.md", "---\nid: UC-new\n---\n`ADR-old`\n")
    screen = "---\nid: UX-old\nstatus: retired\n---\n"
    write_file(project, "docs/packages/web/behavior/ux/UX-old.md", screen)

    incoming = ("paths", "ADR-old", "--direction", "in")
    failure = _data(project, *incoming, "--namespace", "web", code=2)
    assert "status superseded" in failure["error"]["message"] and "--history is off" in failure["error"]["message"]
    assert "belongs to namespace" not in failure["error"]["message"]
    assert "--namespace web --history" in failure["error"]["advisory"]["fix"]
    assert [hop["source"] for hop in _fixed(project, failure)["hops"]] == ["UC-new"]

    failure = _data(project, *incoming, "--history", "--namespace", "api", code=2)
    assert "namespace web, not --namespace api" in failure["error"]["message"]
    assert "--history is off" not in failure["error"]["message"]
    assert _fixed(project, failure)["total"] == 1

    failure = _data(project, *incoming, "--depth", "2", "--namespace", "api", code=2)
    assert "--history is off and it belongs to namespace web" in failure["error"]["message"]
    assert "--depth 2" in failure["error"]["advisory"]["fix"] and _fixed(project, failure)["total"] == 1

    failure = _data(project, "paths", "UX-old", "--matrix", "element-action", code=2)
    assert "--history is off" in failure["error"]["message"] and _fixed(project, failure)["routes"] == []


def test_filtered_auxiliary_file_names_its_completed_bundle(project: Path) -> None:
    bundle = "specs/2026-11/20261101-done"
    write_file(project, f"{bundle}/spec.md", "---\nid: SPEC-done\nstatus: completed\n---\n")
    write_file(project, f"{bundle}/plan.md", "---\nid: PLAN-done\n---\n")
    failure = _data(project, "paths", "PLAN-done", code=2)
    assert "historical (part of a completed bundle)" in failure["error"]["message"]
    assert _fixed(project, failure)["total"] == 0


def test_hidden_counts_the_partners_that_history_adds(project: Path) -> None:
    seed = SEED.split("#")[0]
    for name in ("one", "two"):
        text = f"---\nid: ADR-{name}\nstatus: superseded\n---\n`{seed}` `{SEED}`\n"
        write_file(project, f"docs/direction/decisions/ADR-{name}.md", text)
    args = ("paths", seed, "--direction", "in")
    current, full = _data(project, *args), _data(project, *args, "--history")
    added = {hop["source"] for hop in full["hops"]} - {hop["source"] for hop in current["hops"]}
    assert current["hidden"] == len(added) == 2 and full["hidden"] == 0
    text = _run(project, *args, "--limit", "7")
    assert "next=- hidden=2]" in text and "[PATH" not in text
    command = shlex.split(text.split("[HISTORY_CMD: ")[1].splitlines()[0][:-1])
    result = CliRunner().invoke(cli, [*command[3:], "--format", "json"])
    assert json.loads(result.stdout)["hops"] == full["hops"]
    assert "HISTORY_CMD" not in _run(project, *args, "--history")
    deep = _data(project, *args, "--depth", "2")
    assert "hidden" not in deep and "hidden" not in _run(project, *args, "--depth", "2")


def test_paths_continue_from_the_printed_command(project: Path) -> None:
    for number in range(3):
        write_file(project, f"docs/more{number}.md", f"---\nid: UC-more{number}\n---\n`{SEED}`\n")
    args = ("paths", "CAP-DOCS-old", "--direction", "in", "--depth", "2")
    whole = _data(project, *args)
    assert whole["total"] == len(whole["paths"]) == 5
    listed = []
    command = ["docs", "graph", *args, "--limit", "2", "-w", str(project)]
    while command:
        text = CliRunner().invoke(cli, command).stdout
        listed += json.loads(CliRunner().invoke(cli, [*command, "--format", "json"]).stdout)["paths"]
        following = text.split("[NEXT_CMD: ")[1:]
        command = shlex.split(following[0].splitlines()[0][:-1])[3:] if following else []
    assert listed == whole["paths"]


def test_failed_rules_have_their_own_line(project: Path) -> None:
    write_file(project, "docs/mixed.md", f"---\nid: UC-mixed\n---\n`{SEED}` `{SEED}` `CAP-DOCS-old#gone`\n")
    text = _run(project, "paths", "UC-mixed")
    assert "rules=outcome-traces count=3" in text
    assert "[RULE_ERROR: 1 fragment=gone error=missing count=1]" in text


def test_paths_batch_help_shows_a_runnable_seed_request(project: Path) -> None:
    example = '[{"seed":"CAP-DOCS-document-lookup"}]'
    help_text = CliRunner().invoke(cli, ["docs", "graph", "paths", "--help"], terminal_width=80).stdout
    assert f"'{example}'" in help_text
    assert _data(project, "paths", "--batch", example)["results"][0]["exit_code"] == 0


def test_batch_paths_keep_standalone_pages_and_diagnostics(project: Path) -> None:
    from unittest.mock import patch

    from devkit_docs.features.documents.usecases import graph

    write_file(project, "docs/archive.md", f"---\nid: ADR-old\nstatus: superseded\n---\n`{SEED}`")
    write_file(project, "docs/bad.md", "---\nid: [x]\n---\n")
    alias = "CAP-DOCS-old#outcome-traces"
    pairs = [
        (
            {"seed": alias, "direction": "in", "depth": 2, "limit": 1},
            (alias, "--direction", "in", "--depth", "2", "--limit", "1"),
        ),
        ({"seed": "UC-missing"}, ("UC-missing",)),
        ({"seed": SEED, "direction": "in"}, (SEED, "--direction", "in")),
        ({"seed": "ADR-old"}, ("ADR-old",)),
        (
            {"seed": "ADR-old", "history": True, "namespace": "global"},
            ("ADR-old", "--history", "--namespace", "global"),
        ),
        ({"seed": "UC-missing"}, ("UC-missing",)),
        ({"seed": "UC-viewer", "offset": 99}, ("UC-viewer", "--offset", "99")),
    ]
    raw = json.dumps([query for query, _ in pairs])
    with patch.object(graph, "capture_index", wraps=graph.capture_index) as capture:
        result = _data(project, "paths", "--batch", raw, "--strict", code=2)
        capture.assert_called_once()
    assert [row["exit_code"] for row in result["results"]] == [1, 2, 1, 2, 1, 2, 1]
    assert [error["positions"] for error in result["errors"]] == [[2, 6], [4]]
    assert result["notices"][0]["positions"] == list(range(1, 8))
    assert result["results"][2]["data"]["hidden"] == 1
    assert result["results"][-1]["data"]["paths"] == []
    text = ""
    for position, (_, args) in enumerate(pairs, 1):
        code = result["results"][position - 1]["exit_code"]
        expected = _data(project, "paths", *args, "--strict", code=code)
        for key in ("notices", "errors"):
            mapped = [
                {k: v for k, v in item.items() if k != "positions"}
                for item in result[key]
                if position in item["positions"]
            ]
            assert mapped == (expected.pop("notices") if key == "notices" else [expected["error"]] if code == 2 else [])
        assert result["results"][position - 1] == {
            "position": position,
            "exit_code": code,
            "data": None if code == 2 else expected,
        }
        text += f"[REQUEST: position={position}]\n" + _run(project, "paths", *args, "--strict", code=code)
    actual = CliRunner().invoke(cli, ["docs", "graph", "paths", "--batch", raw, "--strict", "-w", str(project)])
    assert actual.stdout == text and actual.exit_code == 2
    assert actual.stderr.count("[WARN]") == 1 and actual.stderr.count("[ERROR]") == 2
    assert (
        actual.stderr.index("requests=1,2,3,4,5,6,7")
        < actual.stderr.index("requests=2,6")
        < actual.stderr.index("requests=4")
    )
    assert "[HISTORY_CMD:" in text
    words = shlex.split(text.split("[NEXT_CMD: ")[1].splitlines()[0][:-1])
    assert "--batch" not in words and "--depth" in words and words[-2:] == ["--offset", "1"]
    assert json.loads(CliRunner().invoke(cli, [*words[3:], "--format", "json"]).stdout)["offset"] == 1


@pytest.mark.parametrize(
    "bad",
    [
        {},
        {"seed": "x", "depth": 4},
        {"seed": "x", "direction": "both"},
        {"seed": "x", "limit": 501},
        {"seed": "x", "limit": 0},
        {"seed": "x", "matrix": "step-element"},
    ],
)
def test_batch_refuses_bad_final_traversal_before_read(project: Path, bad: dict[str, Any]) -> None:
    from unittest.mock import patch

    raw = json.dumps([{"seed": SEED}, bad])
    with patch("devkit_docs.features.documents.usecases.graph.capture_index") as capture:
        error = _data(project, "paths", "--batch", raw, code=2)["error"]
        assert error["code"] == "ARGUMENT_INVALID" and "position=2" in error["message"]
        for flags in (
            (SEED,),
            ("--direction", "out"),
            ("--limit", "50"),
            ("--offset", "0"),
            ("--depth", "1"),
            ("--matrix", "step-element"),
        ):
            assert (
                _data(project, "paths", "--batch", '[{"seed":"x"}]', *flags, code=2)["error"]["code"]
                == "ARGUMENT_INVALID"
            )
        capture.assert_not_called()


def test_batch_budgets_apply_to_each_traversal(project: Path) -> None:
    fragment = "CAP-DOCS-old#" + "a" * 70000
    write_file(project, "docs/large.md", f"---\nid: UC-large\n---\n`{fragment}` and `UC-viewer`.\n")
    raw = json.dumps([{"seed": "UC-large"}] * 2)
    expected = _data(project, "paths", "UC-large")
    assert not expected.pop("notices") and expected["hops"][0]["omitted"]
    rows = _data(project, "paths", "--batch", raw)["results"]
    for row in rows:
        assert row["data"] == expected
        assert len(json.dumps(row["data"], separators=(",", ":")).encode()) <= 65536
        assert _data(project, "detail", row["data"]["hops"][0]["handle"])["occurrences"][0]["omitted"]


@pytest.mark.parametrize(
    ("invalid", "field"),
    [
        ('{"seed":"UC-b","seed":"UC-c"}', "seed"),
        ('{"seed":"UC-b","depth":NaN}', "depth"),
        ('{"seed":"UC-b","limit":-Infinity}', "limit"),
    ],
)
def test_strict_batch_error_locates_the_bad_request(project: Path, invalid: str, field: str) -> None:
    from unittest.mock import patch

    with patch("devkit_docs.features.documents.usecases.graph.capture_index") as capture:
        raw = '[{"seed":"UC-a"},' + invalid + "]"
        error = _data(project, "paths", "--batch", raw, code=2)["error"]
        assert error["code"] == "ARGUMENT_INVALID"
        assert "position=2" in error["message"] and f"field={field!r}" in error["message"]
        capture.assert_not_called()
