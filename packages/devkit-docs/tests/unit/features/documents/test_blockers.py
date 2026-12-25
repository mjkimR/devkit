"""The ``devkit.docs.blockers`` contract: provider calls, result validation, exact path matching, first-provider
deduplication, failure isolation and skipped sources (``SPEC-area-blockers-overlay`` AC-01 and AC-02)."""

from __future__ import annotations

from pathlib import Path

import pytest
from docs_support.active_work import install
from docs_support.blockers import BLOCKERS_GROUP, blocker, reporting
from docs_support.types import Write

from devkit_docs.features.documents import Blockers, DocumentIndex, collect_blockers
from devkit_docs.features.documents.models.blockers import provider_result

X = "docs/behavior/capabilities/a/CAP-A-x.md"
Y = "docs/behavior/capabilities/a/CAP-A-y.md"


def _doc(identifier: str) -> str:
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: active\n---\n# [{identifier}] T\n"


@pytest.fixture
def index(workspace: Path, write: Write) -> DocumentIndex:
    write(X, _doc("CAP-A-x"))
    write(Y, _doc("CAP-A-y"))
    return DocumentIndex.load(workspace)


def _held(found: Blockers) -> list[tuple[str, tuple[str, ...]]]:
    return [(item.id, item.documents) for item in found.items]


@pytest.mark.contract("CAP-DOCS-document-lookup#blocker-providers", "CAP-DOCS-document-lookup#blocker-matching")
def test_blockers_attach_by_exact_indexed_path_in_id_order(
    index: DocumentIndex, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[tuple[Path, int]] = []

    def first(root: Path, documents: list[object]) -> object:
        seen.append((root, len(documents)))
        return reporting(
            blocker("B2", "question", "Which\n  order?", "dev-q:q/envelopes/worker-01.yaml", Y, X),
            blocker("B1", "problem", "Broke", "q/envelopes/worker-02.yaml", X, "docs/behavior/capabilities/a/"),
            blocker("B3", "dependency", "depends on SPEC-z (planned)", "q/spec.md", "docs/nowhere.md", f"{X}#first"),
        )(root, documents)

    install(monkeypatch, group=BLOCKERS_GROUP, a=first)
    found = collect_blockers(index)
    assert seen == [(index.root, 2)]
    assert _held(found) == [("B1", ("CAP-A-x",)), ("B2", ("CAP-A-x", "CAP-A-y"))]
    assert found.items[1].to_dict() == {
        "id": "B2",
        "kind": "question",
        "summary": "Which order?",
        "source": "dev-q:q/envelopes/worker-01.yaml",
        "documents": ["CAP-A-x", "CAP-A-y"],
    }
    assert found.notices == ()


@pytest.mark.contract("CAP-DOCS-document-lookup#blocker-matching")
def test_a_blocker_id_several_providers_report_is_kept_from_the_first(
    index: DocumentIndex, monkeypatch: pytest.MonkeyPatch
) -> None:
    install(
        monkeypatch,
        group=BLOCKERS_GROUP,
        a=reporting(blocker("B1", "problem", "From a", "a.yaml", X)),
        b=reporting(blocker("B1", "feedback", "From b", "b.md", Y), blocker("B4", "feedback", "Only b", "b.md", Y)),
    )
    found = collect_blockers(index)
    assert [(item.id, item.kind, item.summary, item.documents) for item in found.items] == [
        ("B1", "problem", "From a", ("CAP-A-x",)),
        ("B4", "feedback", "Only b", ("CAP-A-y",)),
    ]


@pytest.mark.contract("CAP-DOCS-document-lookup#no-blockers-without-a-provider")
def test_no_provider_gives_an_empty_overlay(index: DocumentIndex, monkeypatch: pytest.MonkeyPatch) -> None:
    install(monkeypatch, group=BLOCKERS_GROUP)
    found = collect_blockers(index)
    assert found.items == () and found.notices == ()


@pytest.mark.parametrize(
    "broken",
    [
        None,
        lambda _root, _documents: (_ for _ in ()).throw(RuntimeError("provider broke")),
        lambda _root, _documents: ["not", "a", "mapping"],
        reporting(blocker("B9", "severity", "S", "s.md", X)),
        reporting({"id": "B9", "kind": "problem", "summary": "S", "source": "s.md", "paths": X}),
        reporting(blocker("B9", "problem", "", "s.md", X)),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-lookup#blocker-provider-failure-isolation")
def test_a_failing_provider_is_left_out_whole(
    index: DocumentIndex, monkeypatch: pytest.MonkeyPatch, broken: object
) -> None:
    install(
        monkeypatch,
        group=BLOCKERS_GROUP,
        a=broken,  # type: ignore[arg-type]
        b=reporting(blocker("B1", "problem", "P", "p.yaml", X)),
    )
    found = collect_blockers(index)
    assert _held(found) == [("B1", ("CAP-A-x",))]
    (notice,) = found.notices
    assert notice.code == "DOCS_OVERLAY_FAILED" and notice.level == "WARNING"
    advisory = notice.to_dict()["advisory"]
    assert advisory["details"] == ["extension: a"] and "blocker provider a left out" in notice.message
    assert notice.fix == "Fix or uninstall the package that registers the named extension"


@pytest.mark.contract("CAP-DOCS-document-lookup#skipped-blocker-sources-reported")
def test_skipped_sources_add_one_notice_per_provider(index: DocumentIndex, monkeypatch: pytest.MonkeyPatch) -> None:
    install(
        monkeypatch,
        group=BLOCKERS_GROUP,
        a=reporting(
            blocker("B1", "problem", "P", "p.yaml", X), skipped=(("dev-q", "budget exceeded"), ("plan-r", "unreadable"))
        ),
        b=reporting(skipped=(("dev-s", "ambiguous"),)),
    )
    found = collect_blockers(index)
    assert _held(found) == [("B1", ("CAP-A-x",))]
    first, second = found.notices
    assert first.code == second.code == "DOCS_BLOCKERS_PARTIAL" and first.level == "NOTICE"
    assert first.to_dict()["advisory"]["details"] == ["dev-q: budget exceeded", "plan-r: unreadable"]
    assert second.to_dict()["advisory"]["details"] == ["dev-s: ambiguous"]


def test_provider_result_reads_the_documented_shape() -> None:
    result = provider_result({"items": [blocker("B1", "feedback", " Two\tlines\n here ", "fb.md", X, Y)]})
    (item,) = result.items
    assert (item.summary, item.paths, result.skipped) == ("Two lines here", (X, Y), ())
    assert provider_result({}).items == ()


@pytest.mark.parametrize(
    ("returned", "problem"),
    [
        (None, "returned NoneType, expected a mapping"),
        ({"items": {}}, "items must be a list"),
        ({"items": ["B1"]}, r"items\[0\] must be a mapping"),
        ({"items": [blocker("", "problem", "S", "s", X)]}, r"items\[0\].id must be nonempty text"),
        ({"items": [blocker("B1", "blocked", "S", "s", X)]}, r"items\[0\].kind must be one of problem, question"),
        ({"items": [blocker("B1", "problem", "  ", "s", X)]}, r"items\[0\].summary must be nonempty text"),
        ({"items": [blocker("B1", "problem", "S", "", X)]}, r"items\[0\].source must be nonempty text"),
        ({"items": [{**blocker("B1", "problem", "S", "s"), "paths": X}]}, r"items\[0\].paths must be a list"),
        ({"items": [blocker("B1", "problem", "S", "s", "")]}, r"items\[0\].paths\[0\] must be nonempty text"),
        ({"items": [{**blocker("B1", "problem", "S", "s"), "paths": [3]}]}, r"items\[0\].paths\[0\] must be"),
        ({"items": [], "skipped": [{"source": "x"}]}, r"skipped\[0\].reason must be nonempty text"),
        ({"items": [], "skipped": ["x"]}, r"skipped\[0\] must be a mapping"),
    ],
)
def test_provider_result_names_the_first_problem(returned: object, problem: str) -> None:
    with pytest.raises(ValueError, match=problem):
        provider_result(returned)
