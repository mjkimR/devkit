"""The run record ``record.json``: which inputs the model last passed with.

``{"version": 1, "document": "<INV ID>", "digest": "<sha256>", "inputs": {"<name>": "<sha256>"}}``, written with sorted
keys, two-space indentation and a final newline. ``digest`` covers all inputs together: a merge of two records that
passed separately keeps valid single digests but not this one.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass

from devkit_docs.features.invariant_models.models.pin import SHA256

VERSION = 1
_KEYS = {"version", "document", "digest", "inputs"}


class RecordFormatError(ValueError):
    """The bytes are no run record this version reads; the message says why."""


@dataclass(frozen=True)
class RunRecord:
    document: str
    digest: str
    inputs: Mapping[str, str]


def _is_digest(value: object) -> bool:
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def parse_record(data: bytes) -> RunRecord:
    """The record in ``data``; ``RecordFormatError`` when it is unreadable, malformed or of another version."""
    try:
        value = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError) as exc:
        raise RecordFormatError(f"is no valid JSON ({exc})") from None
    if not isinstance(value, dict):
        raise RecordFormatError("is no JSON object")
    version = value.get("version")
    if type(version) is not int or version != VERSION:
        raise RecordFormatError(f"has the version {version!r}, not {VERSION}")
    document, digest, inputs = value.get("document"), value.get("digest"), value.get("inputs")
    if (
        set(value) != _KEYS
        or not isinstance(document, str)
        or not _is_digest(digest)
        or not isinstance(inputs, dict)
        or not all(_is_digest(item) for item in inputs.values())
    ):
        raise RecordFormatError("is malformed: expected version, document, digest and inputs with SHA-256 digests")
    return RunRecord(document, str(digest), inputs)


def render_record(record: RunRecord) -> str:
    """The file text of ``record``."""
    value = {
        "version": VERSION,
        "document": record.document,
        "digest": record.digest,
        "inputs": dict(record.inputs),
    }
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
