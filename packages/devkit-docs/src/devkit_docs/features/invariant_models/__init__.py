"""devkit_docs.features.invariant_models: the TLA+ models of invariant documents.

A model lives in ``<INV ID>/model/`` beside its document: the ``.tla`` and ``.cfg`` files, the author's manifest
``model.toml`` and ``record.json``, which only a complete passing run writes. ``models`` hold the manifest, the checker
pin, the record, the reading of TLC's output and the codes; ``services.inputs`` computes the digests of a run's inputs
and ``services.validation`` checks a manifest against its document; ``repositories`` read the files, find the checker
and run TLC on a copy; ``usecases.check`` is ``devkit docs model check``.

``services.freshness`` compares the record with the present files for ``RULE-invariant-model``. It is the module other
features import; it reads no file and starts no program.
Contract: ``CAP-DOCS-invariant-models`` (``docs/behavior/capabilities/documents/``).
"""
