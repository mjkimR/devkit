"""devkit_docs.features.documents: the document model of spec-driven development.

IDs and rule IDs (``ids``), the kind definition table (``kinds``), the docs-root archive and logical path
(``archive``), documents, references and capability rules
(``model``), the parser
(``parse_document``), the Markdown body scanner (``markdown``) and the
workspace index (``DocumentIndex``) and the active-work overlay its providers feed (``collect_active_work``,
``CAP-DOCS-document-lookup`` section 3.7). Contract: ``CAP-DOCS-document-model`` (``docs/capabilities/documents/``).
"""

from devkit_docs.features.documents.models.active_work import WorkItem
from devkit_docs.features.documents.models.archive import (
    ARCHIVE,
    archivable_directories,
    archive_counterpart,
    archive_root,
    logical_path,
)
from devkit_docs.features.documents.models.ids import PREFIXES, Kind, is_id, kind_of
from devkit_docs.features.documents.models.kinds import (
    LIVING_SPEC_STATUSES,
    RETIRED,
    FormatScope,
    KindDefinition,
    KindTableError,
    Layout,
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
from devkit_docs.features.documents.models.parse import body_references, field_node, parse_document
from devkit_docs.features.documents.models.rules import PARTIAL, PLANNED
from devkit_docs.features.documents.repositories.index import (
    SOURCE_DIRECTORIES,
    TERMINAL_STATUSES,
    DocumentIndex,
    in_feedback,
    in_source_directory,
    is_document_file,
)
from devkit_docs.features.documents.services.active_work import ACTIVE_WORK_GROUP, ActiveWork, collect_active_work
from devkit_docs.features.documents.services.rewrite import rewrite

__all__ = [
    "ACTIVE_WORK_GROUP",
    "ARCHIVE",
    "LIVING_SPEC_STATUSES",
    "MILESTONE_ARCHIVED_STATUSES",
    "MILESTONE_CURRENT_STATUSES",
    "MILESTONE_STATUSES",
    "PARTIAL",
    "PLANNED",
    "PREFIXES",
    "RETIRED",
    "SOURCE_DIRECTORIES",
    "TERMINAL_STATUSES",
    "ActiveWork",
    "Document",
    "DocumentIndex",
    "FormatScope",
    "Issue",
    "Kind",
    "KindDefinition",
    "KindTableError",
    "Layout",
    "Reference",
    "Rule",
    "Summary",
    "VisibleLine",
    "WorkItem",
    "archivable_directories",
    "archive_counterpart",
    "archive_root",
    "body_references",
    "by_prefix",
    "collect_active_work",
    "definition",
    "definitions",
    "field_node",
    "in_feedback",
    "in_source_directory",
    "is_document_file",
    "is_id",
    "kind_of",
    "living_status",
    "logical_path",
    "milestone_path_valid",
    "parse_document",
    "relation_prefixes",
    "rewrite",
    "visible_lines",
]
