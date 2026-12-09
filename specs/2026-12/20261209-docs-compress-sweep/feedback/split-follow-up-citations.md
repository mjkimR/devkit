---
id: FB-split-follow-up-citations
title: Citations outside the docs-compress-sweep write scope still route through pointers
scope: repo
kind: change-request
category: docs-mismatch
target: docs/domain/delivery/DOMAIN-feedback-lifecycle.md
origin: agent
severity: noise
recurring: false
status: resolved
created_at: 2026-12-09
---

# [FB-split-follow-up-citations] Citations outside the docs-compress-sweep write scope still route through pointers

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: `SPEC-docs-compress-sweep` moved sections to `CAP-DLV-project-policy`,
  `CAP-DLV-backlog-and-milestones`, `CAP-DLV-delivery-workflows` §4.8, `CAP-DOCS-docs-bundle` and
  `CAP-DIST-in-repo-bundles` §7, leaving pointer lines. Documents outside its write scope still cite the old places.
- **Proposed Procedure**: retarget, in one editorial change: `DOMAIN-feedback-lifecycle` owner citations of the
  `CAP-HARN-agent-guidance` feedback capture policy to `CAP-DLV-project-policy`; the bodies of
  `UC-route-development-intent` (Backlog actions, milestone order) to `CAP-DLV-backlog-and-milestones`,
  `UC-drive-development-to-integration` (final verification) to `CAP-DLV-delivery-workflows` §4.8 and
  `UC-snapshot-bundle-sources` (provider replacement, override preservation) to `CAP-DIST-in-repo-bundles` §7; add
  `CAP-DOCS-docs-bundle` to the devkit-docs container contracts in `ARCH-05-1-containers`; replace the instruction and
  template counts in `packages/devkit-docs/README.md` with a citation of `CAP-DOCS-docs-bundle`; drop the `auto_select`
  list copy in `ARCH-08-2-resource-taxonomy` for a citation of `CAP-DIST-content-packages` (finding DG6).
- **Expected Benefit**: readers reach the owner in one hop; no list copy drifts.
- **Cost & Risk**: editorial only; low.
- **Attempted**: not attempted; outside the granted write scope.

## Diagnostic Details

- **Reproduction**: `git grep -n 'CAP-HARN-agent-guidance' docs/domain docs/usecases` after the sweep.
- **Expected / Actual**: canonical owners cited / pointer sections cited.
- **Versions**: branch `dev-docs-compress-sweep`.
- **Conditions**: the sweep's write scope admitted use case frontmatter only and no `docs/domain/` or
  `docs/architecture/` edits beyond `ARCH-08-2-resource-taxonomy` link labels.
- **Workarounds Attempted**: the citations resolve through the pointer lines.
- **Related Assets**: `SPEC-docs-compress-sweep` reconcile.md Deferred work.

## Evidence

```text
DOMAIN-feedback-lifecycle lines 33-49, 74, 114 name "CAP-HARN-agent-guidance Feedback capture policy";
CAP-HARN-agent-guidance now holds "Feedback capture policy: `CAP-DLV-project-policy`." as one line.
ARCH-05-1-containers:128 lists only CAP-DOCS-document-model for devkit-docs.
```

## Disposition

Resolved by `SPEC-docs-sweep-follow-ups`. `DOMAIN-feedback-lifecycle` cites `CAP-DLV-project-policy` for the
feedback capture policy; `UC-route-development-intent` cites `CAP-DLV-backlog-and-milestones`,
`UC-drive-development-to-integration` `CAP-DLV-delivery-workflows` §4.8 and `UC-snapshot-bundle-sources`
`CAP-DIST-in-repo-bundles` §7; `ARCH-05-1-containers` lists `CAP-DOCS-docs-bundle`; `packages/devkit-docs/README.md`
cites `CAP-DOCS-docs-bundle` instead of counts; `ARCH-08-2-resource-taxonomy` cites `CAP-DIST-content-packages` instead
of the `auto_select` list. Verified by `devkit rules check --ci` and the spec's AC-01 and AC-02 reads.
