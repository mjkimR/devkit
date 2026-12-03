---
id: PADR-rule-show
title: Rule lookup command docs show
summary: devkit docs show takes rule IDs and prints, after one collection, each rule's status, existing in-rule decision citations with their status, file entrypoints, evidence tests and its text as written, as a new evidence-feature command beside resolve and evidence.
proposal: PROP-rule-status-lookup
status: draft
created_at: 2026-12-03
---

# [PADR-rule-show] Rule lookup command docs show

## 1. Context & Problem Statement

`PROP-rule-status-lookup` direction 8 asks for one lookup that assembles a rule's text, the decisions it cites with
their status, its evidence tests by node ID without results, its entrypoints and its planned marker; direction 7
says decision links are extracted from in-rule citations and filtered by existence, and entrypoints stay
document-level by default, optional per rule and file-level only. Today an agent assembles this by hand from
`devkit docs resolve` (path, line, name), `devkit docs refs --direction out` (the references inside the rule's
extent, `ADR-rule-references` decision 6), the capability's `entrypoints` frontmatter and `devkit docs evidence`
(tests). This decision fixes the command, its argument set, what each part holds and its output.

## 2. Decision Drivers

- `ARCH-08-1-agent-output`: one fact per line behind a sentinel, one JSON object, a printed document after its
  sentinel lines as written; stable codes; exit `0`/`1`/`2`.
- `resolve` stays collection-free; the feature that computes status serves the lookup
  (`PADR-computed-rule-status`).
- No new authoring syntax unless the existing text cannot carry the fact.
- Missing evidence and missing citations are data, never failures (light checks).

## 3. Considered Options

| Option | Collection | Fit |
| --- | --- | --- |
| A. New `devkit docs show <CAP ID>#<slug>...` in the evidence feature | One per call | One answer per rule; `resolve` unchanged |
| B. `devkit docs resolve --show` | `resolve` gains a mode that collects | Mixes a fast lookup with a 9 s one; the documents feature would need the evidence feature (cycle) |
| C. `devkit docs evidence <rule ID> --full` | One per call | `evidence` is a paged report over many rules; text, decisions and entrypoints per rule bloat it |

Per-rule entrypoints: (a) existing code spans inside the rule's extent that hold a path to an existing workspace
file; (b) an explicit continuation line such as `Entrypoints: <path>` inside the rule; (c) none, document-level only.
Option (a) is recommended to the user (Planning question q1); the outcome below states (a).

## 4. Decision Outcome

Chosen: A, with per-rule entrypoints (a), pending the user's answer to q1.

1. **Command**: `devkit docs show <CAP ID>#<slug>... [-w ROOT] [--format text|json] [-q] [-v] [--strict]`, a
   command of `devkit_docs.features.evidence`. Every argument MUST be a rule ID; each is resolved through the shared
   rule resolution before any collection runs, and a capability ID or another document ID fails with
   `ARGUMENT_INVALID`. Repeated arguments naming the same canonical rule are shown once, in first-argument order.
2. **Collection**: one collection per call, shared by all arguments, with the errors of `devkit docs evidence`
   (`EVIDENCE_COLLECTION_FAILED`, `EVIDENCE_PLUGIN_DISABLED`, `EVIDENCE_COLLECTION_UNAVAILABLE`).
3. **Status and marker**: the rule's computed status (`PADR-computed-rule-status`), its `marker` and `work` from the
   rule record, and `work_status`: the status of the document `work` resolves to through aliases, or none.
4. **Decisions**: the references inside the rule's extent whose target resolves to exactly one decision document
   (an `ADR-` or `PADR-` ID), once each in first-citation order, with that document's status and path. A citation
   that resolves to nothing is left out without a notice; `RULE-document-reference` already reports it.
5. **Entrypoints**: the rule's entrypoints are the single-backtick code spans in its extent (the masked prose
   lines) whose content, read as a workspace-relative path, names an existing file; directories and missing paths
   are left out. A rule with none lists the capability's `entrypoints` frontmatter instead, marked as
   document-level.
6. **Tests**: every collected test of the rule with `counted`, `reason` and `conditional`, in collection order, as
   `devkit docs evidence` reports them; no result.
7. **Text**: the rule's lines from its item line to the end of its extent, as written (marker included).
8. **Text output**: per rule, in order:

   ```text
   [RULE_STATUS: <rule ID> status=<status> marker=planned|partial|- work=<ID|-> work_status=<status|-> counted=<n> excluded=<n> conditional=<n> document_status=<status> path=<path> line=<n> name="<name>"]
   [RULE_DECISION: <rule ID> decision=<ID> status=<status> path=<path>]
   [RULE_ENTRYPOINT: <rule ID> path=<path> source=rule|document]
   [EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=-|skip|xfail conditional=yes|no]
   [RULE_TEXT: <rule ID> lines=<n>]
   <the n lines of the rule as written>
   ```

   then once `[RULE_SHOW: rules=<n> collected=<n> head=<commit|->]`. Zero-count kinds print no line.
9. **JSON**: one object `{"head", "collected", "rules": [{"id", "document", "slug", "name", "path", "line",
   "document_status", "status", "marker", "work", "work_status", "counted", "excluded", "conditional",
   "decisions": [{"id", "status", "path"}], "entrypoints": [{"path", "source"}], "tests": [{"node", "counted",
   "reason", "conditional"}], "text"}], "notices"}`; list keys are always present, absent scalars are `null`.
10. **Exit**: `0` when the lookup is produced, whatever the statuses; `2` on an unresolved or duplicate rule ID
    (`DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`, `DOCS_RULE_DUPLICATE`), `ARGUMENT_INVALID`
    or a collection error; warnings (`DOCS_DOCUMENT_INVALID`) exit `0`, `1` under `--strict`.
11. **No new check**: no `RULE-*` check is added for decision citations that do not exist;
    `RULE-document-reference` already reports every unresolved prose citation (`materials/planning-evidence.md`).

## 5. Consequences

- Good: one call answers "what does this rule say, why, where is it built and what verifies it"; `resolve`, `refs`
  and `evidence` keep their contracts.
- Good: rule-level entrypoints reuse the existing "end a rule with its check or test path" practice; no new syntax.
- Bad: every call pays one collection; `docs show` is unusable where the project opted out of the plugin
  (`EVIDENCE_PLUGIN_DISABLED`), where `resolve` and `refs` still work.
- Bad: a test path cited as a rule's check is listed as a rule entrypoint, beside source paths.
- Neutral: a file path in the rule text that does not exist is silently left out; no rule reports it.

## 6. Confirmation

Unit tests of decision extraction (resolved, unresolved, superseded, repeated citations) and entrypoint extraction
(file, directory, missing path, fenced span, none falling back to the frontmatter); integration tests of text and
JSON output, `RULE_TEXT` line counts, argument validation before collection and exit codes with a fake collection;
an e2e run of `devkit docs show` on a fixture workspace with one marked test.
