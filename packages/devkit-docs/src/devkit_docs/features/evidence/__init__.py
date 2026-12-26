"""devkit_docs.features.evidence: contract markers and the rule evidence collected from them.

A test names the rules it verifies with ``@pytest.mark.contract("<document ID>#<slug>")``, the rules of a capability or
an invariant document (every kind whose table row has ``rules``). The pytest plugin
``devkit_docs.adapters.pytest_plugin`` validates every marker at collection through ``usecases.validate`` and, with
``--collect-only --contract-index PATH``, writes the collected index through ``usecases.index``.
``usecases.collect`` obtains that index from one collection run; ``usecases.report`` builds ``devkit docs evidence``
and ``usecases.show`` builds ``devkit docs show`` on it, each rule's status computed by ``services.status``.
Contract: ``CAP-DOCS-contract-evidence`` (``docs/behavior/capabilities/documents/``).
"""
