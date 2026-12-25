"""The ``devkit.docs.active_work`` contract: provider calls, exact path matching, order, isolation and skipped
sources (``SPEC-active-work-cli-overlay`` AC-04 and AC-05)."""

from __future__ import annotations

from pathlib import Path

import pytest
from docs_support.active_work import install, item, returning
from docs_support.types import Write

from devkit_docs.features.documents import DocumentIndex, collect_active_work
from devkit_docs.features.documents.models.active_work import provider_result

X = "docs/behavior/capabilities/a/CAP-A-x.md"
Y = "docs/behavior/capabilities/a/CAP-A-y.md"


def _doc(identifier: str) -> str:
    return f"---\nid: {identifier}\ntitle: T\nsummary: S.\nstatus: active\n---\n# [{identifier}] T\n"


@pytest.fixture
def index(workspace: Path, write: Write) -> DocumentIndex:
    write(X, _doc("CAP-A-x"))
    write(Y, _doc("CAP-A-y"))
    return DocumentIndex.load(workspace)


@pytest.mark.contract(
    "CAP-DOCS-document-lookup#active-work-providers", "CAP-DOCS-document-lookup#document-level-matching"
)
def test_items_attach_by_exact_indexed_path_in_order(index: DocumentIndex, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[Path, int]] = []

    def first(root: Path, documents: list[object]) -> object:
        seen.append((root, len(documents)))
        return returning(
            item(
                "SPEC-b", "spec", "in-progress", "dev-b", (X, "reconcile"), ("docs/behavior/capabilities/a/", "targets")
            ),
            item("PROP-c", "proposal", "accepted", None, ("docs/nowhere.md", "owns"), (X, "owns")),
            item("PROP-f", "proposal", "accepted", None, (f"{X}#first", "targets")),
        )(root, documents)

    install(
        monkeypatch,
        a=first,
        b=returning(item("SPEC-b", "spec", "planned", None, (X, "targets"), (Y, "targets"))),
    )
    work = collect_active_work(index)
    assert seen == [(index.root, 2)]
    assert [(entry.id, entry.status, entry.ref, entry.via) for entry in work.of("CAP-A-x")] == [
        ("PROP-c", "accepted", None, "owns"),
        ("SPEC-b", "in-progress", "dev-b", "reconcile"),
    ]
    assert [(entry.id, entry.status) for entry in work.of("CAP-A-y")] == [("SPEC-b", "planned")]
    assert work.notices == ()


@pytest.mark.contract("CAP-DOCS-document-lookup#no-overlay-without-a-provider")
def test_no_provider_gives_an_empty_overlay(index: DocumentIndex, monkeypatch: pytest.MonkeyPatch) -> None:
    install(monkeypatch)
    work = collect_active_work(index)
    assert dict(work.items) == {} and work.notices == ()


@pytest.mark.parametrize(
    "broken",
    [
        None,
        lambda _root, _documents: (_ for _ in ()).throw(RuntimeError("provider broke")),
        lambda _root, _documents: ["not", "a", "mapping"],
        returning({"id": "SPEC-b", "kind": "task", "status": "x", "ref": None, "paths": []}),
        returning(item("SPEC-b", "spec", "planned", None, (X, "body"))),
    ],
)
@pytest.mark.contract("CAP-DOCS-document-lookup#provider-failure-isolation")
def test_a_failing_provider_is_left_out_whole(
    index: DocumentIndex, monkeypatch: pytest.MonkeyPatch, broken: object
) -> None:
    install(monkeypatch, a=broken, b=returning(item("PROP-c", "proposal", "accepted", None, (X, "targets"))))  # type: ignore[arg-type]
    work = collect_active_work(index)
    assert [entry.id for entry in work.of("CAP-A-x")] == ["PROP-c"]
    (notice,) = work.notices
    assert notice.code == "DOCS_OVERLAY_FAILED" and "extension: a" in notice.to_dict()["advisory"]["details"]


@pytest.mark.contract("CAP-DOCS-document-lookup#skipped-sources-reported")
def test_skipped_sources_add_one_notice_per_provider(index: DocumentIndex, monkeypatch: pytest.MonkeyPatch) -> None:
    install(monkeypatch, a=returning(skipped=(("dev-q", "budget exceeded"), ("dev-r", "unreadable: bad tree"))))
    (notice,) = collect_active_work(index).notices
    assert notice.code == "DOCS_ACTIVE_WORK_PARTIAL" and notice.level == "NOTICE"
    assert notice.to_dict()["advisory"]["details"] == ["dev-q: budget exceeded", "dev-r: unreadable: bad tree"]


def test_provider_result_reads_the_documented_shape() -> None:
    work = provider_result({"items": [item("SPEC-b", "spec", "", "dev-b", (X, "reconcile"))]})
    assert work.items[0].paths == ((X, "reconcile"),) and work.skipped == ()
    with pytest.raises(ValueError, match="items must be a list"):
        provider_result({"items": {}})
    with pytest.raises(ValueError, match=r"skipped\[0\].reason"):
        provider_result({"items": [], "skipped": [{"source": "x"}]})
