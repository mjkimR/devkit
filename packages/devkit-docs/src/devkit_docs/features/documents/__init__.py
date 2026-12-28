"""devkit_docs.features.documents: the document model of spec-driven development.

IDs and rule IDs (``ids``), the kind definition table (``kinds``), the docs-root archive and logical path
(``archive``), documents, references and rules
(``model``), the parser
(``parse_document``), the Markdown body scanner (``markdown``) and the
workspace index (``DocumentIndex``; ``in_remark_store`` names the remark-store paths it never reads), the active-work overlay its providers feed (``collect_active_work``,
``CAP-DOCS-document-lookup`` section 3.7), the blockers overlay its providers feed (``collect_blockers``, section 3.9) and the decision outcome traces with their computed state
(``outcome_traces``, ``decision_traces``, ``trace_state``). Contract: ``CAP-DOCS-document-model`` (``docs/behavior/capabilities/documents/``).
"""

from devkit_docs.features.documents.models.active_work import WorkItem
from devkit_docs.features.documents.models.archive import (
    ARCHIVE,
    archivable_directories,
    archive_counterpart,
    archive_root,
    logical_path,
)
from devkit_docs.features.documents.models.blockers import Blocker
from devkit_docs.features.documents.models.ids import PREFIXES, Kind, is_id, kind_of
from devkit_docs.features.documents.models.kinds import (
    LIVING_SPEC_STATUSES,
    RETIRED,
    FormatScope,
    KindDefinition,
    KindTableError,
    Summary,
    by_prefix,
    definition,
    definitions,
    living_status,
    relation_prefixes,
)
from devkit_docs.features.documents.models.markdown import VisibleLine, visible_lines
from devkit_docs.features.documents.models.milestones import (
    MILESTONE_ARCHIVED_STATUSES,
    MILESTONE_CURRENT_STATUSES,
    MILESTONE_STATUSES,
    milestone_path_valid,
)
from devkit_docs.features.documents.models.model import Document, Issue, Reference, Rule
from devkit_docs.features.documents.models.parse import (
    body_references,
    field_node,
    field_nodes,
    knowledge_entries,
    parse_document,
)
from devkit_docs.features.documents.models.rules import PARTIAL, PLANNED
from devkit_docs.features.documents.models.traces import OutcomeTrace, TraceTarget, outcome_traces
from devkit_docs.features.documents.repositories.index import (
    SOURCE_DIRECTORIES,
    TERMINAL_STATUSES,
    DocumentIndex,
    in_remark_store,
    in_source_directory,
    is_document_file,
    is_document_path,
)
from devkit_docs.features.documents.repositories.traces import decision_traces
from devkit_docs.features.documents.services.active_work import ACTIVE_WORK_GROUP, ActiveWork, collect_active_work
from devkit_docs.features.documents.services.blockers import BLOCKERS_GROUP, Blockers, collect_blockers
from devkit_docs.features.documents.services.rewrite import rewrite
from devkit_docs.features.documents.services.traces import (
    RESTATED,
    STALE,
    TRACE_STATES,
    replacement,
    targets_into,
    trace_state,
)
from devkit_docs.features.documents.services.ux import Step, UseCase, UxDocument, use_case, ux_document

__all__ = [
    "ACTIVE_WORK_GROUP",
    "ARCHIVE",
    "BLOCKERS_GROUP",
    "LIVING_SPEC_STATUSES",
    "MILESTONE_ARCHIVED_STATUSES",
    "MILESTONE_CURRENT_STATUSES",
    "MILESTONE_STATUSES",
    "PARTIAL",
    "PLANNED",
    "PREFIXES",
    "RESTATED",
    "RETIRED",
    "SOURCE_DIRECTORIES",
    "STALE",
    "TERMINAL_STATUSES",
    "TRACE_STATES",
    "ActiveWork",
    "Blocker",
    "Blockers",
    "Document",
    "DocumentIndex",
    "FormatScope",
    "Issue",
    "Kind",
    "KindDefinition",
    "KindTableError",
    "OutcomeTrace",
    "Reference",
    "Rule",
    "Step",
    "Summary",
    "TraceTarget",
    "UseCase",
    "UxDocument",
    "VisibleLine",
    "WorkItem",
    "archivable_directories",
    "archive_counterpart",
    "archive_root",
    "body_references",
    "by_prefix",
    "collect_active_work",
    "collect_blockers",
    "decision_traces",
    "definition",
    "definitions",
    "field_node",
    "field_nodes",
    "in_remark_store",
    "in_source_directory",
    "is_document_file",
    "is_document_path",
    "is_id",
    "kind_of",
    "knowledge_entries",
    "living_status",
    "logical_path",
    "milestone_path_valid",
    "outcome_traces",
    "parse_document",
    "relation_prefixes",
    "replacement",
    "rewrite",
    "targets_into",
    "trace_state",
    "use_case",
    "ux_document",
    "visible_lines",
]
