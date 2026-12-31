"""Load the installed documentation entry point check beside its guide."""

from devkit_docs.features.governance.usecases.docs_entrypoint import DocsEntrypointRule as _Implementation


class DocsEntrypointRule(_Implementation):
    """Require the installed version of each shared area README."""
