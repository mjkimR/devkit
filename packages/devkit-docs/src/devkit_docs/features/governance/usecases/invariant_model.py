"""``RULE-invariant-model``: the TLA+ model of an invariant document has passed for the present rules
(``CAP-GOV-spec-rules#model-freshness``, ``#model-manifest``, ``#model-check-targets``).

The rule checks every invariant document that is not retired and has a ``model/`` directory, in every docs root. It
reads files through the run's cache, so a snapshot run judges the snapshot; it starts no program and never reads the
checker file. ``devkit_docs.features.invariant_models.services.freshness`` decides what is stale.

One finding is reported at one place: at the document when the run targets it or a snapshot deletes a file of its
model, else at a targeted model file (the one the finding concerns when it is targeted), else at
``.devkit/config.toml`` when the run targets it, since the checker pin is an input of every model.

Not fixable: only a passing run of ``devkit docs model check`` writes the record.
"""

from __future__ import annotations

from devkit_agt.features.rules import Phase, RuleContext, Severity, Violation, match_path
from devkit_agt.features.rules.services.builtins import BaseRule

from devkit_docs.features.documents import RETIRED, Document, Kind, living_status
from devkit_docs.features.documents.repositories.config import read_docs_config
from devkit_docs.features.governance import document_index
from devkit_docs.features.invariant_models.services.freshness import (
    ModelFinding,
    ModelSource,
    is_model_file,
    model_directory,
    model_findings,
)

RULE_ID = "RULE-invariant-model"
CONFIG = ".devkit/config.toml"


def _source(ctx: RuleContext, document: Document) -> ModelSource | None:
    """The model of ``document`` as the run sees it; ``None`` when no file lies in its ``model/`` directory."""
    directory = model_directory(document.path)
    paths = [ctx.cache.relative_name(path) for path in ctx.cache.find_files(ctx.workspace_root / directory, None)]
    if not paths:
        return None
    files: dict[str, bytes] = {}
    links: set[str] = set()
    for path in paths:
        name = path.removeprefix(f"{directory}/")
        if "/" in name or not is_model_file(name):
            continue
        if (ctx.workspace_root / path).is_symlink():
            links.add(name)
        else:
            files[name] = ctx.cache.read_bytes(path)
    text = ctx.cache.read_bytes(document.path).decode("utf-8")
    return ModelSource(document, text, directory, files, frozenset(links))


def _places(ctx: RuleContext, document: Document) -> list[str]:
    """Where the findings of ``document``'s model may be reported, the preferred place first; empty when the run
    concerns neither the document, its model nor the configuration."""

    def excluded(path: str) -> bool:
        return any(match_path(pattern, path) for pattern in ctx.exclude)

    if ctx.is_file_targeted(document.path):
        return [document.path]
    prefix = f"{model_directory(document.path)}/"
    deleted = ctx.snapshot.deleted if ctx.snapshot is not None else ()
    if not excluded(document.path) and any(path.startswith(prefix) and not excluded(path) for path in deleted):
        return [document.path]
    named = [path for path in ctx.changed_files if path.startswith(prefix)]
    if named:
        return named
    if not excluded(document.path) and not excluded(CONFIG) and (CONFIG in ctx.changed_files or CONFIG in deleted):
        return [CONFIG]
    return []


def _place(finding: ModelFinding, directory: str, places: list[str]) -> str:
    concerned = f"{directory}/{finding.file}"
    return concerned if concerned in places else places[0]


class InvariantModelRule(BaseRule):
    def __init__(self) -> None:
        super().__init__(
            id=RULE_ID,
            name="invariant-model",
            description="The model of an invariant document has a valid manifest and a run record that belongs to the "
            "present rules, model files and checker.",
            phase=Phase.LINTER,
            severity=Severity.ERROR,
            guide="guide.md",
            related=("docs:invariant-writing",),
        )

    def check(self, ctx: RuleContext) -> list[Violation]:
        found: list[Violation] = []
        for document in document_index(ctx).documents:
            if document.kind is not Kind.INVARIANT or living_status(document.status) == RETIRED:
                continue
            places = _places(ctx, document)
            source = _source(ctx, document) if places else None
            if source is None:
                continue
            # Read only for a model: without one the pin concerns nobody.
            pin = read_docs_config(ctx.workspace_root).models
            found.extend(
                Violation(
                    rule_id=self.id,
                    file=_place(finding, source.directory, places),
                    line=1,
                    message=finding.message,
                    remediation=finding.remediation,
                )
                for finding in model_findings(source, pin)
            )
        return found
