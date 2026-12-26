"""What ``RULE-invariant-model`` finds in a model: a broken manifest, a missing pin or a stale run record
(``CAP-GOV-spec-rules#model-freshness``, ``#model-manifest``).

The public module of the feature. It computes on content the caller has read, so a rule run stays on its snapshot; it
reads no file, starts no program and never looks at the checker file.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from devkit_docs.features.invariant_models.models.errors import (
    CHECK_COMMAND,
    ModelCheckerUndeclaredError,
    ModelManifestInvalidError,
)
from devkit_docs.features.invariant_models.models.pin import checker_pin
from devkit_docs.features.invariant_models.models.record import RecordFormatError, RunRecord, parse_record
from devkit_docs.features.invariant_models.models.source import (
    MANIFEST,
    RECORD,
    ModelSource,
    is_model_file,
    model_directory,
)
from devkit_docs.features.invariant_models.services.inputs import changed_inputs, joint_digest, run_inputs
from devkit_docs.features.invariant_models.services.validation import read_manifest

__all__ = ["ModelFinding", "ModelSource", "is_model_file", "model_directory", "model_findings"]


@dataclass(frozen=True)
class ModelFinding:
    """One error of a model: ``file`` is the name of the model file it concerns, ``None`` for the configuration."""

    message: str
    remediation: str
    file: str | None


def model_findings(source: ModelSource, raw_pin: Mapping[str, object] | None) -> list[ModelFinding]:
    """The errors of the model ``source`` with the ``[tool.docs.models]`` table ``raw_pin``; empty when the record
    belongs to the present inputs. While the manifest or the pin is invalid no run can happen, so the record is not
    compared."""
    document_id = source.document.id
    manifest, problems = read_manifest(source)
    found = [
        ModelFinding(
            f"{ModelManifestInvalidError.code}: the model of {document_id}: {problem}",
            f"Correct {source.directory}/{MANIFEST} or the file the message names, then run `{_command(document_id)}`",
            MANIFEST,
        )
        for problem in problems
    ]
    try:
        pin = checker_pin(raw_pin)
    except ModelCheckerUndeclaredError as exc:
        found.append(ModelFinding(f"{exc.code}: the model of {document_id}: {exc.message}", f"{exc.fix}", None))
        return found
    if found:
        return found
    stale = _stale(source, run_inputs(source, manifest, pin))
    if stale is None:
        return []
    remediation = (
        "Carry a changed rule into the model first, then run the command the message names and commit the "
        f"{RECORD} it writes; never edit the record by hand"
    )
    return [ModelFinding(f"{stale}; run `{_command(document_id)}`", remediation, RECORD)]


def _command(document_id: str) -> str:
    return f"{CHECK_COMMAND} {document_id}"


def _stale(source: ModelSource, present: Mapping[str, str]) -> str | None:
    """Why the run record of ``source`` is no evidence for the ``present`` inputs, or ``None``."""
    document_id = source.document.id
    data = source.files.get(RECORD)
    if data is None:
        return f"the model of {document_id} has no run record {RECORD}"
    try:
        record: RunRecord = parse_record(data)
    except RecordFormatError as exc:
        return f"the run record {RECORD} of {document_id} {exc}, so it counts as missing"
    if record.document != document_id:
        return f"the run record {RECORD} of {document_id} belongs to {record.document}"
    changed = changed_inputs(record.inputs, present)
    if changed:
        return f"the model of {document_id} has not passed since these inputs changed: {', '.join(changed)}"
    if record.digest != joint_digest(present):
        return (
            f"the run record {RECORD} of {document_id} holds the digest of each input, but no single run covered the "
            "present combination (two recorded runs were merged)"
        )
    return None
