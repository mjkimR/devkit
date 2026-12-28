"""``RULE-document-summary``: documents carry a short English ``summary``, the main signal of document search.

``devkit docs search`` embeds a document's ID and ``summary``. An Adaptive workspace can rely on its ID alone for embedding.
Knowledge pages and glossaries always need a summary. Their other English fields belong to ``RULE-spec-format``.

- Capabilities, use cases, decisions, architecture documents, proposals (``proposal.md``) and formal specs MUST
  have a ``summary``: a non-empty string. A file that still carries the skeleton marker (a spec just created by
  ``devkit spec new`` or a handoff) is exempt until it is written.
- Any ``summary``, required or not, MUST be English: no letter outside the Latin script (digits, punctuation and
  symbols are free), and at most ``max_length`` characters (setting, default 300), one or two sentences.

Current documents only (history when explicitly targeted); materials are free-form and exempt. Not
fixable: a summary is written, never generated.
"""

from __future__ import annotations

from dataclasses import dataclass

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation
from devkit_agt.features.rules.services.builtins import BaseRule

from devkit_docs.base.layout import SKELETON_MARKER
from devkit_docs.features.documents import Document, Kind, Summary, definition
from devkit_docs.features.documents.services.workspace import workspace_of
from devkit_docs.features.governance import document_index, field_line, is_material, reportable
from devkit_docs.features.governance.services.summary import summary_problem

RULE_ID = "RULE-document-summary"
REMEDIATION = (
    "Write `summary:` in the frontmatter: one or two English sentences saying what the document defines"
    " (the title and body may stay in any language)"
)


@dataclass(frozen=True)
class DocumentSummarySettings:
    max_length: int = 300


def required(document: Document) -> bool:
    """Whether ``document``'s kind needs a summary (its ``summary`` in the kind table; a proposal or spec only for its
    anchor file)."""
    row = definition(document.kind)
    if row.summary is Summary.ANCHOR:
        return document.path.rsplit("/", 1)[-1] == row.anchor
    return row.summary is Summary.ALWAYS


class DocumentSummaryRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="document-summary",
            description="Searchable documents carry a short English summary, the main signal of document search.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            settings=DocumentSummarySettings(),
            guide="guide.md",
        )

    def validate_settings(self, settings: DocumentSummarySettings) -> None:
        if settings.max_length <= 0:
            raise ValueError("max_length must be a positive integer")

    def check(self, ctx: RuleContext) -> list[Violation]:
        index = document_index(ctx)
        found: list[Violation] = []
        for document in index.documents:
            if is_material(document) or not reportable(ctx, index, document):
                continue
            problem = self._problem(ctx, document)
            if problem is not None:
                text = ctx.cache.read_text(document.path)
                line = field_line(text, "summary") if "summary" in document.frontmatter else 1
                found.append(
                    Violation(
                        rule_id=self.id,
                        file=document.path,
                        line=line,
                        message=problem,
                        remediation=(
                            "Write one or two English sentences in summary and keep translations in the body"
                            if document.kind is Kind.KNOWLEDGE
                            else REMEDIATION
                        ),
                    )
                )
        return found

    def _problem(self, ctx: RuleContext, document: Document) -> str | None:
        value = document.frontmatter.get("summary")
        if "summary" not in document.frontmatter:
            if not required(document):
                return None
            if document.kind is not Kind.KNOWLEDGE and SKELETON_MARKER in ctx.cache.read_text(document.path):
                return None
            if workspace_of(document_index(ctx), document).kind == "adaptive":
                return None
            return f"{document.id} has no summary"
        limit = ctx.settings(self, document.path).max_length
        problem = summary_problem(value, limit)
        if problem is None:
            return None
        if problem.blank:
            return "summary must be a non-empty string"
        if problem.foreign:
            return f"summary must be English; it contains {problem.foreign}"
        return f"summary has {problem.length} characters; keep it to one or two sentences ({limit} at most)"
