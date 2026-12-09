"""Every use case of this repository parses into numbered steps and keyed extensions (AC-08)."""

from __future__ import annotations

from pathlib import Path

from devkit_docs.features.documents import DocumentIndex, Kind
from devkit_docs.features.governance.services.ux import use_case

ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "docs/usecases").is_dir())


def test_every_use_case_of_this_repository_parses() -> None:
    index = DocumentIndex.load(ROOT)
    usecases = [d for d in index.documents if d.kind is Kind.USECASE and d.path.startswith("docs/usecases/")]
    assert len(usecases) >= 10
    for document in usecases:
        parsed = use_case(index, document, (ROOT / document.path).read_text(encoding="utf-8"))
        keys = [step.key for step in parsed.main]
        assert keys == [str(n) for n in range(1, len(keys) + 1)] and keys, document.path
        assert any(step.extension for step in parsed.steps), document.path
        if document.id == "UC-read-decision-supersession":
            screen = ("UX-view-decision",)
            panel = ("UX-view-decision", "UX-decision-supersession")
            expected = {
                "1": screen,
                "2": screen,
                "3": panel,
                "4": panel,
                "5": screen,
                "3a": panel,
                "3b": panel,
                "4a": screen,
            }
            assert {step.key: step.screens for step in parsed.steps} == expected, document.path
        elif document.id == "UC-read-formal-document":
            browse = ("UX-browse-formal-documents",)
            relations = ("UX-formal-document-relations",)
            artifact = ("UX-read-supporting-artifact",)
            expected = {
                "1": browse,
                "2": browse,
                "3": browse,
                "4": ("UX-formal-document-relations", "UX-browse-formal-documents"),
                "5": ("UX-formal-document-relations", "UX-browse-formal-documents", "UX-read-supporting-artifact"),
                "6": ("UX-browse-formal-documents", "UX-formal-document-relations", "UX-read-supporting-artifact"),
                "2a": browse,
                "3a": browse,
                "3b": browse,
                "4a": relations,
                "4b": relations,
                "5a": artifact,
                "*a": ("UX-browse-formal-documents", "UX-read-supporting-artifact"),
            }
            assert {step.key: step.screens for step in parsed.steps} == expected, document.path
        elif document.id == "UC-read-area-status":
            area = ("UX-area-status",)
            keys = ("1", "2", "3", "4", "5", "1a", "1b", "3a", "*a")
            assert {step.key: step.screens for step in parsed.steps} == dict.fromkeys(keys, area), document.path
        else:
            assert all(step.screens == () for step in parsed.steps), document.path
