---
reconcile_id: REC-knowledge-curation-generalization
status: resolved
targets:
  - file: docs/behavior/capabilities/documents/CAP-DOCS-docs-bundle.md
    resolution: modified
  - file: docs/behavior/capabilities/harness/CAP-HARN-agent-guidance.md
    resolution: modified
  - file: docs/behavior/capabilities/distribution/CAP-DIST-essential-bundle.md
    resolution: modified
  - file: docs/direction/intents/documents/docs-knowledge.md
    resolution: modified
  - file: docs/reference/development/reference/docs.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-1-containers.md
    resolution: modified
  - file: docs/system/architecture/ARCH-05-2-components.md
    resolution: modified
formal_docs:
  design: "none: The existing skill manifest, lookup commands and evidence format are unchanged in structure."
  domain: "none: Knowledge senses, entry keys and Materials keep the same meaning and identity."
  operations: "none: Optional selection and existing missing-support reporting use the existing distribution and recovery paths."
---

# Reconciliation for `SPEC-knowledge-curation-generalization`

At e5fad2fbb the docs constitution separates read-only lookup from the two permitted triggers.
Global Intent global/intent/docs-knowledge records the user's restriction.
`CAP-DOCS-docs-bundle` and the docs command reference reflect the shared procedure in
`knowledge-writing` and `knowledge-usage`. Independent source support and one sense across topics
preserve `ADR-knowledge-evidence-scope`. No change to Knowledge identity or the evidence format.

`CAP-HARN-agent-guidance` covers the development constitution and `reference-first`.
An ordinary SDD or Adaptive diagnosis leaves Knowledge untouched, including with write access.
Only requested or explicitly enabled curation returns candidates if scope is insufficient.
The context inventory tracks both contract updates. The bounded routing model represents
document reads for authoring and method selection before a trial. No action in that model changes.

`CAP-DIST-essential-bundle` reflects the explicit `kit-knowledge` entry and conditional docs use.
The creator and generated skills retain lookup, consent, timing, the experience topic and approval.
The manifest, README, installation guide, `ARCH-05-1-containers` and `ARCH-05-2-components`
list the skill in the opt-in preset. The default and global selection rules stay unchanged.
The new skill source is a direct entrypoint. Other bundles and tests add no distribution entrypoints.

The installed atlas tests distinguish glossary senses, retrieve the changed offset and verify its references.
For the same offset from an ordinary diagnosis, lookup is read-only. An explicit curation request
or enabled skill review after checks uses the matching sense regardless of the default topic.
With incomplete rights, either returns the permitted source, limits and destination without writing.
The installed consumer and Essential projection tests cover the trigger and invocation boundaries.
There are no delivered planned rules, deferred requirements or changed screens.
