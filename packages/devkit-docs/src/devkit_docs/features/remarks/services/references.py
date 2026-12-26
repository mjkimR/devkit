"""How a remark's IDs resolve against the document index (``CAP-DOCS-volatile-remarks#authored-resolution``).

A target is a document ID or alias (``DocumentIndex.canonical``), a rule citation ``<document ID>#<slug>``
(``DocumentIndex.lookup_rule``) or a handed-off ``PROP-<slug>`` (``documents.services.handoff``); ``tracked_by`` is a
document ID or a handed-off proposal. Body IDs are the single-backtick code spans holding exactly an ID or a rule
citation, as ``RULE-document-reference`` reads them; they are checked for the ``unresolved`` signal only.
"""

from __future__ import annotations

import re
from collections.abc import Iterator

from devkit.advisory import AdvisoryError

from devkit_docs.features.documents import Document, DocumentIndex
from devkit_docs.features.documents.models.ids import CITATION_SOURCE, ID_SOURCE, is_id, split_citation
from devkit_docs.features.documents.models.markdown import visible_lines
from devkit_docs.features.documents.services.handoff import handed_off

_CITED = re.compile(rf"(?<!`)`({ID_SOURCE})`(?!`)")
_CITED_RULE = re.compile(rf"(?<!`)`{CITATION_SOURCE}`(?!`)")


def target_document(index: DocumentIndex, written: str) -> Document | None:
    """The document ``written`` resolves to: the document an ID or alias names, a rule citation's capability, or the
    spec a handed-off ``PROP-<slug>`` maps to; ``None`` when it resolves to no document or rule."""
    found = index.canonical(written)
    if found is not None:
        return found[0]
    if split_citation(written) is not None:
        try:
            return index.lookup_rule(written)[0]
        except AdvisoryError:
            return None
    spec = handed_off(index, written)
    if spec is not None:
        mapped = index.canonical(spec)
        return mapped[0] if mapped is not None else None
    return None


def tracked_document(index: DocumentIndex, written: str) -> Document | None:
    """The document a ``tracked_by`` value resolves to (a document ID, alias or handed-off proposal), else ``None``."""
    return target_document(index, written) if is_id(written) else None


def renewed_id(index: DocumentIndex, written: str) -> str:
    """``written`` with a handed-off ``PROP-<slug>`` replaced by its ``SPEC-<slug>``; any other value unchanged."""
    return handed_off(index, written) or written


def body_ids(body: str) -> Iterator[str]:
    """Each backtick-quoted ID or rule citation of the prose of ``body``, in reading order, as written."""
    for line in visible_lines(body):
        matches = [*_CITED.finditer(line.text), *_CITED_RULE.finditer(line.text)]
        for match in sorted(matches, key=lambda match: match.start()):
            yield match.group(0).strip("`")
