---
sources:
  CAP-VIEW-repository-viewer: 714ff56ec8662477c87d54af98535af4408df145
  UC-read-formal-document: 2bd8b13407cba68b858ba881c6be5724a67cac08
title: Read a formal document
---

# Read a formal document

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

1. In [the viewer](../areas/viewer.md), open a design, domain, operations or invariant document in **Files**.
   For a proposal or spec, choose its bundle in **Proposals** or **Specs**. Clear the filters if the list is empty.
2. Check the canonical ID, status and source above the body. A retired document is available for historical context.
3. Follow an incoming or outgoing reference to see related work. Historical origin appears separately.
   Missing or ambiguous IDs stay visible without a link.
4. Open an independent document by ID or select a supporting file from the parent's inventory.
   Use **Back** to return to where you were reading.

If the reference index is incomplete, you can still read the body and the available rows. Reload to retry.
If **Files** cannot open a folder, it shows the error and clears the previous folder’s listing. A supporting file that fails to open shows an error beside its entry.
For a missing or unsupported file, check its path and source. Use raw view or download when available.
Changing repositories cancels pending reads.

## Sources

- [UC-read-formal-document](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/viewer/UC-read-formal-document.md)
- [CAP-VIEW-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md)
