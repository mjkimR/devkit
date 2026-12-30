---
sources:
  CAP-DOCS-document-lookup: 5760ddfb4eb9e2c3acff25445b0c56fa9a5b4815
  CAP-VIEW-repository-viewer: 714ff56ec8662477c87d54af98535af4408df145
  UC-read-area-status: c413395e03f2fcfbcc083aa21e9fab3d3b60cecc
title: Read an area's status
---

# Read an area's status

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

To see where an area stands, select a repository in [the viewer](../areas/viewer.md) with
`devkit-viewer[docs]` installed. The release variant is `viewer-docs`.

1. Open **Areas** and select an area. The summary spans every namespace in this working tree.
2. Read the notices first. For each capability, compare its rule count with the planned and partial counts.
   Continue to other documents, related decisions with trace counts and operations guides.
3. Select a document ID to open it in **Files**. **Back to area** reloads the same area.

The viewer uses its own installed version of `devkit-docs`. A repository pinned to another version may
compute different totals. The view skips test collection, active work and blockers.
For test links, see [rule evidence](../areas/documents.md).

If the list is empty, the repository has no indexed areas. If a selected area disappears, use **Refresh**
and choose again. If status is unavailable, check the cause shown in the tab. Other tabs still work.

## Sources

- [UC-read-area-status](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/viewer/UC-read-area-status.md)
- [CAP-VIEW-repository-viewer](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/viewer/CAP-VIEW-repository-viewer.md)
- [CAP-DOCS-document-lookup](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/documents/CAP-DOCS-document-lookup.md)
