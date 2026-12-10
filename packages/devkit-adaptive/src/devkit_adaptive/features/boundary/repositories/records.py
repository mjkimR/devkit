"""Boundary records under ``<git-common-dir>/devkit-adaptive/boundary/<task>.json``: atomic replace, no lock or
history."""

import json
from pathlib import Path

from devkit_core.core.files import atomic_write_text

from devkit_adaptive.features.boundary.models.record import TASK_PATTERN, BoundaryRecord
from devkit_adaptive.features.boundary.repositories.git import common_dir

SUFFIX = ".json"


class Invalid(Exception):
    """A record file that cannot be parsed as a schema 1 record of its task."""

    def __init__(self, task: str, path: Path, reason: str) -> None:
        super().__init__(reason)
        self.task = task
        self.path = path
        self.reason = reason


class Records:
    def __init__(self, repository: Path) -> None:
        self.directory = common_dir(repository) / "devkit-adaptive" / "boundary"

    def path(self, task: str) -> Path:
        return self.directory / f"{task}{SUFFIX}"

    def exists(self, task: str) -> bool:
        return self.path(task).is_file()

    def read(self, task: str) -> BoundaryRecord:
        """The record of ``task``; ``FileNotFoundError`` when none, ``Invalid`` when it cannot be parsed."""
        path = self.path(task)
        try:
            raw = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            raise
        except (OSError, UnicodeError) as exc:
            raise Invalid(task, path, str(exc)) from exc
        try:
            return BoundaryRecord.from_dict(json.loads(raw), task)
        except ValueError as exc:  # json.JSONDecodeError is a ValueError
            raise Invalid(task, path, str(exc)) from exc

    def tasks(self) -> list[str]:
        """Every recorded task, sorted: each ``<task>.json`` file; a temporary file starts with ``.`` and is skipped."""
        if not self.directory.is_dir():
            return []
        return sorted(
            item.name[: -len(SUFFIX)]
            for item in self.directory.iterdir()
            if item.name.endswith(SUFFIX) and not item.name.startswith(".") and item.is_file()
        )

    def read_all(self) -> tuple[list[BoundaryRecord], list[Invalid]]:
        """Every parseable record and every unparseable one, by task; a file whose name is no task ID is invalid."""
        records: list[BoundaryRecord] = []
        invalid: list[Invalid] = []
        for task in self.tasks():
            if not TASK_PATTERN.fullmatch(task):
                invalid.append(Invalid(task, self.path(task), "file name is not a task ID"))
                continue
            try:
                records.append(self.read(task))
            except FileNotFoundError:
                continue  # removed since listing
            except Invalid as exc:
                invalid.append(exc)
        return records, invalid

    def write(self, record: BoundaryRecord) -> Path:
        """Write ``record`` to a temporary file in the record directory and move it into place.

        Non-ASCII characters are written as JSON ``\\u`` escapes, so a surrogate-escaped (non-UTF-8) path round-trips
        through ``read`` unchanged."""
        path = self.path(record.task)
        atomic_write_text(path, json.dumps(record.to_dict(), ensure_ascii=True, sort_keys=False) + "\n")
        return path

    def remove(self, task: str) -> bool:
        """Remove exactly ``task``'s record; ``False`` when there was none."""
        try:
            self.path(task).unlink()
        except FileNotFoundError:
            return False
        return True
