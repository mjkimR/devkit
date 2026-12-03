"""devkit_docs.features.evidence: contract markers and the rule evidence collected from them.

A test names the capability rules it verifies with ``@pytest.mark.contract("<CAP ID>#<slug>")``. The pytest plugin
``devkit_docs.adapters.pytest_plugin`` validates every marker at collection through ``usecases.validate`` and, with
``--collect-only --contract-index PATH``, writes the collected index through ``usecases.index``.
``usecases.collect`` obtains that index from one collection run and ``usecases.report`` builds ``devkit docs
evidence`` on it. Contract: ``CAP-DOCS-contract-evidence`` (``docs/capabilities/documents/``).
"""
