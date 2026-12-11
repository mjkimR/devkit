---
id: FB-target-docs-scaffold-for-existing-proposal
title: No command scaffolds target-docs.md for a proposal drafted without it
scope: repo
kind: friction
category: other
target: devkit spec proposal new --with-target-docs
origin: agent
severity: noise
recurring: false
status: open
created_at: 2026-12-11
---

# [FB-target-docs-scaffold-for-existing-proposal] No command scaffolds target-docs.md for a proposal drafted without it

Tooling gap in the proposal CLI.

## 1. Friction / Question (friction, question)

- **Context**: First Planning turn of a Backlog draft whose bundle held only `proposal.md`.
- **Expectation**: The Planning reference says rule drafts go in `target-docs.md`, "scaffolded by
  `devkit spec proposal new <slug> --with-target-docs`".
- **Actual**: `new` scaffolds a new bundle only; no `devkit spec proposal` subcommand adds `target-docs.md` to an
  existing proposal, so the frontmatter (`id`, `proposal`, `targets`) was copied by hand from an older spec's file.
- **Workaround (or Interpretation Chosen)**: Hand-written `target-docs.md` modeled on an existing one; `devkit rules
  check` passed.
- **Suggestion**: Let `devkit spec proposal new <slug> --with-target-docs` (or a small subcommand) add only the
  missing `target-docs.md` to an existing draft, or name the manual path in the Planning reference.
