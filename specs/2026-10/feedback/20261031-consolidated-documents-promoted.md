---
id: FB-consolidated-documents-promoted
title: Documents feedback, promoted
summary: Document lookup, writing guidance, IDs, references, invariant links and frontmatter.
target: docs/behavior/capabilities/documents/
status: promoted
created_at: 2026-10-31
aliases:
  - FB-compacted-documents-promoted
  - FB-lock-bump-command-misses-new-devkit-commits
  - FB-choices-invalid-invariant-links
  - FB-living-spec-writing-at-size-limit
  - FB-ownership-guides-missing-from-file-lookup
  - FB-direction-records-references-unchecked
---

# [FB-consolidated-documents-promoted] Documents feedback, promoted

## FB-lock-bump-command-misses-new-devkit-commits

- **Symptom**: Documented devkit lock bump names the wrong package and keeps a cached commit
- **Response**: S-Lane fix of `docs/development/setup.md`
- **Reason**: the documented bump names `devkit-agt` and `devkit-advisory` with `--refresh`.

## FB-choices-invalid-invariant-links

- **Symptom**: Strict choice lookup follows invalid invariant links and drops valid siblings
- **Response**: `SPEC-decision-lookup-accuracy` checked follower and target kinds while retaining valid choices.
- **Reason**: One malformed invariant link should not hide valid siblings.

## FB-living-spec-writing-at-size-limit

- **Symptom**: living-spec-writing has no room left under its tested size limit
- **Response**: `SPEC-author-guidance-clarity` shortened the writing guidance without removing instructions.
- **Reason**: The existing size limit left no room for maintenance.

## FB-ownership-guides-missing-from-file-lookup

- **Symptom**: File lookup misses request ownership for two backlog guides
- **Response**: `SPEC-decision-lookup-accuracy` linked both backlog guide paths to the request ownership rules.
- **Reason**: An agent starting from either file needs to find the governing rules.

## FB-direction-records-references-unchecked

- **Symptom**: Broken references in direction records pass the rules check
- **Response**: `SPEC-decision-lookup-accuracy` added rule and decision citation checks in project Intent records.
- **Reason**: A broken citation could leave a decision without a usable source.
