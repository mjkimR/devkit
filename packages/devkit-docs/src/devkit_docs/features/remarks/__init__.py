"""devkit_docs.features.remarks: volatile remarks, situational facts kept as one id-less file per remark.

A remark lives at ``<docs-root>/remarks/<area>/<remark-id>.md`` (``docs/`` or a registered namespace's docs root),
outside the document index. ``models`` hold the remark, its file format and its codes; ``repositories.store`` the
docs roots, the scan, the anchor files and the locked atomic writes; ``services`` the anchor digests, the ID
resolution and the non-blocking signals; ``usecases`` the ``add``, ``list`` and ``renew`` operations and the public
area read (``usecases.area``); ``cli.commands`` the ``devkit docs remarks`` group. No module reads Git.
Contract: ``CAP-DOCS-volatile-remarks`` (``docs/behavior/capabilities/documents/``).
"""
