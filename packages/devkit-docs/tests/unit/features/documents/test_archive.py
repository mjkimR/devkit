"""The docs-root archive helpers: ``logical_path``, ``archive_counterpart`` and ``archive_root``
(``SPEC-unified-docs-root-archive`` AC-01)."""

from __future__ import annotations

import pytest

from devkit_docs.features.documents import (
    ARCHIVE,
    archivable_directories,
    archive_counterpart,
    archive_root,
    logical_path,
)
from devkit_docs.features.documents.models.namespace import Namespace
from devkit_docs.features.documents.services.namespaces import living_path


def test_archivable_directories_are_the_living_spec_kinds_and_the_roadmap() -> None:
    assert ARCHIVE == "_archive"
    assert sorted(archivable_directories()) == [
        "behavior/capabilities",
        "behavior/usecases",
        "behavior/ux",
        "direction/invariants",
        "reference/operations",
        "system/architecture",
        "system/designs",
        "system/domain",
        "work/roadmap",
    ]


@pytest.mark.parametrize(
    ("path", "logical", "counterpart", "root"),
    [
        (
            "docs/_archive/behavior/capabilities/a/CAP-A-x.md",
            "docs/behavior/capabilities/a/CAP-A-x.md",
            "docs/behavior/capabilities/a/CAP-A-x.md",
            "docs",
        ),
        (
            "docs/packages/pkg/_archive/system/designs/a/DESIGN-x/design.md",
            "docs/packages/pkg/system/designs/a/DESIGN-x/design.md",
            "docs/packages/pkg/system/designs/a/DESIGN-x/design.md",
            "docs/packages/pkg",
        ),
        ("docs/_archive/work/roadmap/MS-x.md", "docs/work/roadmap/MS-x.md", "docs/work/roadmap/MS-x.md", "docs"),
        # Never mapped: packages is not archivable, so a path there joins no namespace.
        ("docs/_archive/packages/pkg/capabilities/a/CAP-A-x.md", None, None, None),
        ("docs/_archive/direction/decisions/ADR-x.md", None, None, None),
        ("docs/_archive/README.md", None, None, None),
        # The legacy milestone archive is its own logical path and has no counterpart.
        ("docs/work/roadmap/_archive/MS-x.md", None, None, None),
        ("docs/packages/pkg/work/roadmap/_archive/MS-x.md", None, None, None),
        # A current path is its own logical path; its counterpart adds the docs-root archive segment.
        ("docs/behavior/capabilities/a/CAP-A-x.md", None, "docs/_archive/behavior/capabilities/a/CAP-A-x.md", None),
        (
            "docs/packages/pkg/behavior/usecases/a/UC-x.md",
            None,
            "docs/packages/pkg/_archive/behavior/usecases/a/UC-x.md",
            None,
        ),
        ("docs/work/roadmap/MS-x.md", None, "docs/_archive/work/roadmap/MS-x.md", None),
        ("docs/direction/decisions/2026-12/20261207-x.md", None, None, None),
        ("specs/2026-12/20261207-x/spec.md", None, None, None),
        ("docs/behavior/capabilities", None, None, None),
        ("docs/_archive/behavior/capabilities", None, None, None),
    ],
)
def test_logical_path_counterpart_and_root(
    path: str, logical: str | None, counterpart: str | None, root: str | None
) -> None:
    assert logical_path(path) == (logical or path)
    assert archive_counterpart(path) == counterpart
    assert archive_root(path) == root


def test_counterparts_round_trip() -> None:
    for path in (
        "docs/behavior/ux/a/UX-x.md",
        "docs/packages/pkg/reference/operations/OPS-x.md",
        "docs/system/architecture/ARCH-x.md",
    ):
        archived = archive_counterpart(path)
        assert archived is not None
        assert archive_root(archived) is not None
        assert archive_counterpart(archived) == path


API = Namespace("api", "services/api")


@pytest.mark.parametrize(
    ("path", "namespaces", "logical", "expected"),
    [
        (
            "docs/packages/api/_archive/behavior/capabilities/a/CAP-A-x.md",
            (API,),
            True,
            "docs/behavior/capabilities/a/CAP-A-x.md",
        ),
        ("docs/_archive/behavior/capabilities/a/CAP-A-x.md", (API,), True, "docs/behavior/capabilities/a/CAP-A-x.md"),
        ("docs/packages/api/_archive/work/roadmap/MS-x.md", (API,), False, "docs/_archive/work/roadmap/MS-x.md"),
        ("docs/_archive/work/roadmap/MS-x.md", None, False, "docs/_archive/work/roadmap/MS-x.md"),
        # An unregistered namespace stays a plain directory of docs/, archived or not.
        (
            "docs/packages/web/_archive/behavior/capabilities/a/CAP-A-x.md",
            (API,),
            True,
            "docs/packages/web/behavior/capabilities/a/CAP-A-x.md",
        ),
        (
            "docs/packages/web/_archive/behavior/capabilities/a/CAP-A-x.md",
            None,
            True,
            "docs/behavior/capabilities/a/CAP-A-x.md",
        ),
        (
            "docs/_archive/packages/api/capabilities/a/CAP-A-x.md",
            (API,),
            True,
            "docs/_archive/packages/api/capabilities/a/CAP-A-x.md",
        ),
    ],
)
def test_living_path_maps_the_logical_path(
    path: str, namespaces: tuple[Namespace, ...] | None, logical: bool, expected: str
) -> None:
    assert living_path(path, namespaces=namespaces, logical=logical) == expected
