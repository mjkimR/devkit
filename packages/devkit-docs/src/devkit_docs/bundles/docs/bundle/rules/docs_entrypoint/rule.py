"""Load the installed documentation entry point check beside its guide."""

from devkit_docs.features.governance.usecases.docs_entrypoint import DocsEntrypointRule as _Implementation


class DocsEntrypointRule(_Implementation):
    """Warn about missing project documentation entry points."""
