"""The files of one model beside its invariant document, as a reader captured them."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from devkit_docs.features.documents import Document

MODEL_DIRECTORY = "model"
MANIFEST = "model.toml"
RECORD = "record.json"
MODULE_SUFFIX = ".tla"
CONFIG_SUFFIX = ".cfg"


def model_directory(document_path: str) -> str:
    """The workspace-relative model directory of the invariant document at ``document_path``: ``<INV ID>/model``
    beside it, whether or not it exists."""
    return f"{document_path.removesuffix('.md')}/{MODEL_DIRECTORY}"


def is_model_file(name: str) -> bool:
    """Whether ``name``, directly in a model directory, is read: a ``.tla`` or ``.cfg`` file, the manifest or the
    record."""
    return name.endswith((MODULE_SUFFIX, CONFIG_SUFFIX)) or name in (MANIFEST, RECORD)


@dataclass(frozen=True)
class ModelSource:
    """``text`` is the text ``document`` was parsed from; ``files`` holds the content of each regular model file
    (``is_model_file``) by name, ``links`` the names of those that are symbolic links and are not read."""

    document: Document
    text: str
    directory: str
    files: Mapping[str, bytes]
    links: frozenset[str] = field(default=frozenset())

    @property
    def model_files(self) -> dict[str, bytes]:
        """The ``.tla`` and ``.cfg`` files, by name in order: what TLC reads."""
        return {
            name: content
            for name, content in sorted(self.files.items())
            if name.endswith((MODULE_SUFFIX, CONFIG_SUFFIX))
        }
