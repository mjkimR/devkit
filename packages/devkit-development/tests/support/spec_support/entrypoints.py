from __future__ import annotations

import json
from pathlib import Path

from devkit_docs.features.documents import Document, DocumentIndex

from spec_support.types import Write

BUNDLE = "specs/2026-10/20261001-one"
CAP = "docs/behavior/capabilities/x/CAP-X-one.md"
USECASE = "docs/behavior/usecases/x/UC-two.md"
CAP_TEXT = "---\nid: CAP-X-one\ntitle: One\nstatus: active\nentrypoints:\n  - src/declared/\ncreated_at: 2026-10-01\n---\n\n# body\n"
USECASE_TEXT = "---\nid: UC-two\nstatus: active\n---\n"
TASKS = "\n".join(
    [
        "---",
        "id: TASKS-one",
        "---",
        "",
        "- [x] **Task 1**: engine",
        "  - **_Boundary**: `src/pkg/`, `src/pkg/sub/c.go`, `src/declared/a.go` (note)",
        "  - _Requirements: AC-01_",
        "- [ ] **Task 2**: docs",
        "  - _Boundary: docs/behavior/capabilities/, N/A, src/**/*.go, src/missing.go",
        "  - _Requirements: AC-02_",
        "```",
        "- [ ] fenced task",
        "  - _Boundary: src/fenced",
        "```",
        "",
    ]
)
RECONCILE = "\n".join(
    [
        "---",
        "reconcile_id: REC-one",
        "status: resolved",
        "targets:",
        f"  - file: {CAP}",
        "    resolution: modified",
        f"  - file: {USECASE}",
        "    resolution: modified",
        "  - file: docs/decisions/ADR-x.md",
        "    resolution: modified",
        "  - file: docs/behavior/capabilities/x/CAP-X-gone.md",
        "    resolution: waived",
        "    rationale: no longer relevant to this change",
        "---",
        "",
        "# Reconciliation",
        "",
    ]
)


def fixture(write: Write) -> None:
    """Derivation fixture: two bearing documents, one decision, a waived target and mixed boundaries."""
    write(CAP, CAP_TEXT)
    write(USECASE, USECASE_TEXT)
    write("docs/decisions/ADR-x.md", "---\nid: ADR-x\n---\n")
    write("src/declared/a.go", "package a\n")
    write("src/pkg/b.go", "package b\n")
    write("src/pkg/sub/c.go", "package c\n")
    write(f"{BUNDLE}/spec.md", "---\nid: SPEC-one\nstatus: completed\n---\n")
    write(f"{BUNDLE}/tasks.md", TASKS)
    write(f"{BUNDLE}/reconcile.md", RECONCILE)


def documents(root: Path) -> dict[str, Document]:
    return {document.path: document for document in DocumentIndex.load(root).documents}


def managed_receipt(write: Write, *paths: str, seeded: tuple[str, ...] = ()) -> None:
    """Write a valid ownership receipt without installing unrelated assets."""
    write(
        ".devkit/installation.json",
        json.dumps(
            {
                "schema": 1,
                "packages": [],
                "selection": {"agents": [], "presets": {}},
                "assets": [],
                "files": {path: {"sha256": "0" * 64, "mode": 0o644} for path in paths},
                "seeded": [{"bundle": "docs", "id": "seed", "path": path} for path in seeded],
            }
        ),
    )
