"""Register the docs bundle's change-scoped reference check."""

from devkit_docs.features.governance.usecases.knowledge_reference_change import (
    KnowledgeReferenceChangeRule as _Implementation,
)


class KnowledgeReferenceChangeRule(_Implementation):
    """Report selected declaration changes that break current knowledge citations."""
