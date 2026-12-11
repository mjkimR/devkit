---
id: FB-target-docs-scaffold-for-existing-proposal
title: No command scaffolds target-docs.md for a proposal created without it
scope: repo
kind: friction
category: missing-capability
target: devkit spec proposal new --with-target-docs
origin: agent
severity: workaround
recurring: false
status: open
created_at: 2026-12-11
---

# [FB-target-docs-scaffold-for-existing-proposal] No command scaffolds target-docs.md for a proposal created without it

## 1. Friction / Question (friction, question)

- **Context**: A Planning turn on a proposal drafted without `target-docs.md` needed rule drafts. The proposal adds capability rules, so `target-docs.md` is required.
- **Expectation**: The planning reference says `target-docs.md` is "scaffolded by `devkit spec proposal new <slug> --with-target-docs`".
- **Actual**: `new` refuses an existing bundle, and no other `devkit spec proposal` subcommand writes `target-docs.md`.
- **Workaround (or Interpretation Chosen)**: The file was written by hand from the template string in the scaffold source.
- **Suggestion**: Let `devkit spec proposal new <slug> --with-target-docs` (or a small subcommand) add only `target-docs.md` to an existing bundle. Otherwise the planning reference should say to copy the template when the bundle lacks the file.

## Evidence

```text
devkit spec proposal --help: accept, accept-plan, check, handoff, new, padr, report, settle-conflicts
planning.md step 3: "in target-docs.md (scaffolded by devkit spec proposal new <slug> --with-target-docs)"
Template source: packages/devkit-spec/src/devkit_spec/features/proposals/usecases/scaffold.py _target_docs()
```
