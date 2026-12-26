"""The inputs of a model run and their digests (``CAP-DOCS-invariant-models#inputs``).

The names are ``rule:<slug>`` for each rule in the manifest's ``model`` list, ``subject``, ``file:<name>`` for each
``.tla`` and ``.cfg`` file, ``manifest`` (the ``model`` list and the run entries) and ``checker`` (version and SHA-256).
The ``uncovered`` list is no input. An input that does not exist (a listed rule the document lost) has no digest.

The digest of a rule or of the subject section ignores what changes no meaning of it: line breaks and repeated spaces,
the item number, the rule's marker, a leading ``Replaces **<name>**.`` sentence and the document part of a reference to
another document. The digest of a file covers its bytes.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable, Mapping

from devkit_docs.features.documents import Document, Rule, visible_lines
from devkit_docs.features.documents.models.ids import rule_id
from devkit_docs.features.documents.models.markdown import body_start
from devkit_docs.features.documents.models.model import BODY
from devkit_docs.features.invariant_models.models.manifest import Manifest
from devkit_docs.features.invariant_models.models.pin import CheckerPin
from devkit_docs.features.invariant_models.models.source import ModelSource

SUBJECT = "subject"
MANIFEST_INPUT = "manifest"
CHECKER = "checker"

_PLACEHOLDER = "<document>"
_SUBJECT_HEADING = re.compile(r"##[ \t]+(?:[0-9]+(?:\.[0-9]+)*\.?[ \t]+)?Subject(?:[ \t]+#+)?[ \t]*\r?")
_SECTION_HEADING = re.compile(r"##(?:[ \t]|\r?$)")
_ITEM_NUMBER = re.compile(r"[0-9]+\. +")
# The item line up to the marker's bracket (``documents.models.rules``): bold name, explicit ID, one colon or none.
_BEFORE_MARKER = re.compile(r"[0-9]+\. +\*\*.+?\*\*(?:[ \t]*\{#[^}\n]*\})?:?[ \t]+(?=\[(?:planned|partial)[\]: \t])")
# On normalized text: the head of a rule, then the sentence naming the rule it replaces.
_BOLD = r"\*\*(?:(?!\*\*).)+\*\*"
_HEAD = rf"{_BOLD}(?: ?\{{#[^}}]*\}})?:?"
_REPLACES = re.compile(rf"^(?P<head>{_HEAD}) ?Replaces \*\*(?P<name>(?:(?!\*\*).)+)\*\*\.")
_REPLACES_OPENING = re.compile(rf"^{_HEAD} ?Replaces \*\*")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_digest(value: object) -> str:
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def joint_digest(inputs: Mapping[str, str]) -> str:
    """The one digest over all ``inputs`` together: the sorted name and digest pairs."""
    return _json_digest(sorted(inputs.items()))


def _line_starts(text: str) -> list[int]:
    starts = [0]
    starts.extend(match.end() for match in re.finditer("\n", text))
    return starts


def _normalized(document: Document, text: str, start: int, end: int, cuts: Iterable[tuple[int, int, str]] = ()) -> str:
    """``text[start:end]`` on one line with single spaces, ``cuts`` (offsets and replacement) applied and the ID of
    every other document in a reference replaced by one placeholder. A reference to ``document`` itself stays."""
    own = {document.id, *document.aliases}
    replaced = [
        (ref.start, ref.end, _PLACEHOLDER)
        for ref in document.references
        if ref.field == BODY and ref.target not in own and start <= ref.start and ref.end <= end
    ]
    parts: list[str] = []
    position = start
    for cut_start, cut_end, replacement in sorted([*replaced, *cuts]):
        parts += (text[position:cut_start], replacement)
        position = cut_end
    parts.append(text[position:end])
    return " ".join("".join(parts).split())


def _marker_cut(document: Document, rule: Rule, text: str, start: int) -> list[tuple[int, int, str]]:
    """The bracket of the rule's marker on its item line."""
    if rule.marker is None:
        return []
    line = text[start:].split("\n", 1)[0].removesuffix("\r")
    before = _BEFORE_MARKER.match(line)
    if before is None:  # the parser found a marker, so its shape is known; keep the text rather than guess
        return []
    close = line.find("]", before.end())
    end = close + 1 if close >= 0 else len(line)
    return [(start + before.end(), start + end, "")]


def rule_text(document: Document, rule: Rule, text: str) -> str:
    """The normalized text of ``rule``, its leading ``Replaces`` sentence included."""
    starts = _line_starts(text)
    start = starts[rule.line - 1]
    end = starts[rule.end_line] if rule.end_line < len(starts) else len(text)
    normalized = _normalized(document, text, start, end, _marker_cut(document, rule, text, start))
    return _ITEM_NUMBER.sub("", normalized, count=1)


def replaced_name(document: Document, rule: Rule, text: str) -> str | None:
    """The bold name in the leading ``Replaces **<name>**.`` sentence of ``rule``, or ``None`` without one."""
    match = _REPLACES.match(rule_text(document, rule, text))
    return match.group("name") if match is not None else None


def names_no_single_rule(document: Document, rule: Rule, text: str) -> bool:
    """Whether ``rule`` opens with a ``Replaces`` sentence that is not exactly ``Replaces **<name>**.``."""
    normalized = rule_text(document, rule, text)
    return _REPLACES_OPENING.match(normalized) is not None and _REPLACES.match(normalized) is None


def subject_text(document: Document, text: str) -> str | None:
    """The normalized subject section: the text below the H2 ``Subject`` (``## Subject`` or ``## 1. Subject``) up to
    the next H2, subsections included; ``None`` when the document has no such heading."""
    offset, first_line = body_start(text)
    start: int | None = None
    end = len(text)
    for line in visible_lines(text, start=offset, first_line=first_line, mask_links=False):
        if start is None:
            if _SUBJECT_HEADING.fullmatch(line.text):
                start = line.offset + len(line.text)
        elif _SECTION_HEADING.match(line.text):
            end = line.offset
            break
    return _normalized(document, text, start, end) if start is not None else None


def run_inputs(source: ModelSource, manifest: Manifest | None, pin: CheckerPin | None) -> dict[str, str]:
    """The digest of each present input by name; without a readable ``manifest`` or a valid ``pin`` the inputs that
    depend on it are left out."""
    document, text = source.document, source.text
    found: dict[str, str] = {}
    if manifest is not None:
        listed = set(manifest.model)
        for rule in document.rules:
            if rule.slug and rule_id(document.id, rule.slug) in listed:
                content = _REPLACES.sub(r"\g<head>", rule_text(document, rule, text), count=1)
                found[f"rule:{rule.slug}"] = sha256(content.encode("utf-8"))
        runs = sorted((run.to_dict() for run in manifest.runs), key=lambda run: str(run["config"]))
        found[MANIFEST_INPUT] = _json_digest({"model": sorted(manifest.model), "run": runs})
    subject = subject_text(document, text)
    if subject is not None:
        found[SUBJECT] = sha256(subject.encode("utf-8"))
    for name, content in source.model_files.items():
        found[f"file:{name}"] = sha256(content)
    if pin is not None:
        found[CHECKER] = _json_digest({"version": pin.version, "sha256": pin.sha256})
    return found


def changed_inputs(before: Mapping[str, str], after: Mapping[str, str]) -> list[str]:
    """The names whose digests differ, an input that one side lacks included, in order."""
    return sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
