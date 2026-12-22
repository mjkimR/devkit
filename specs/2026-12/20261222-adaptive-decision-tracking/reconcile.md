---
reconcile_id: REC-adaptive-decision-tracking
status: resolved
targets:
  - file: docs/capabilities/delivery/CAP-DLV-adaptive-development.md
    resolution: modified
  - file: docs/usecases/delivery/UC-advance-an-idea.md
    resolution: modified
  - file: docs/development/reference/adaptive.md
    resolution: modified
formal_docs:
  design: "none: The Adaptive skill reads free-form prose without a parser or change to the context and extension formats."
  domain: "none: The review classifies evidence about existing choices without changing choice or premise identity or lifetime."
  operations: "none: An unavailable note limits a report and introduces no recovery action or change of owner."
---

# Adaptive choice review

The Adaptive entry and its current-context and choice-impact references at `ae250900c`
implement the five drafts in `PROP-adaptive-decision-tracking-target`.
`CAP-DLV-adaptive-development` owns the link criteria, coverage and authority limits.
`UC-advance-an-idea` covers immediate and resumed review at steps 3a and 4c and in
scenario 23. The Adaptive command reference illustrates a two-choice and a zero-choice report.
No target carries a planned marker for this change. No work is deferred.

## Scope and evidence

- Design. The diff leaves kernel headings, source checks and extension files untouched.
  No field in `DESIGN-adaptive-extension-schema` changes. The deployed reference and routes
  are covered by the Adaptive bundle projection test and installed-consumer run.
- Domain. `MAT-adaptive-choice-evidence` distinguishes a duplicated label, an indirect
  choice and a possible match from direct evidence. Each choice remains in its original record.
- Operations. The fresh reader reported an inaccessible note without starting recovery work.
  Independent work retained its existing authority.
- Architecture. The source diff adds only conditional guidance and a reference within the
  existing projected skill. There are no package, command, deployment or permission changes.
- Entrypoints. Both contracts already point to the Adaptive entry and its references directory.
  The specific reference files are reached from that entry.
