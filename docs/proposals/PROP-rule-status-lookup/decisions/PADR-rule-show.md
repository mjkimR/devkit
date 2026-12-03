---
id: PADR-rule-show
title: Rule lookup command docs show
summary: devkit docs show takes rule IDs and prints, after one collection, each rule's status, in-rule decision citations with their status, opt-in rule and document entrypoints, evidence tests and its text, degrading to marker status when collection fails.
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
- No new authoring syntax unless the existing text cannot carry the fact; an existing rule must not change meaning.
- Missing evidence and missing citations are data, never failures (light checks).

## 3. Considered Options

| Option | Collection | Fit |
| --- | --- | --- |
| A. New `devkit docs show <CAP ID>#<slug>...` in the evidence feature | One per call | One answer per rule; `resolve` unchanged |
| B. `devkit docs resolve --show` | `resolve` gains a mode that collects | Mixes a fast lookup with a 9 s one; the documents feature would need the evidence feature (cycle) |
| C. `devkit docs evidence <rule ID> --full` | One per call | `evidence` is a paged report over many rules; text, decisions and entrypoints per rule bloat it |

Per-rule entrypoints: (a) existing code spans inside the rule's extent that hold a path to an existing workspace
file; (b) an explicit, opt-in indented continuation line `Entrypoints: <path>, <path>` (each path a code span) inside
the rule; (c) none, document-level only. The Planning challenger measured (a) at the Planning head: 94 of 685 rules
hold a file-path code span, and of the 112 paths 84 are test files and 17 configuration files the rule talks about,
one matches only on a case-insensitive filesystem and two are ignored runtime files. (a) would list them as where the
rule is built. (b) has no false positives and no migration (no rule uses it today); (c) defers direction 7's
per-rule option. (b) is recommended to the user (Planning question q1); the outcome below states (b).

Collection failure: (i) fail the whole lookup (exit `2`), as `devkit docs evidence` does; (ii) degrade: print the
lookup without tests and with only marker-derived status, plus a warning. Under (i) a consumer that opted out of the
plugin, a devkit installed as a standalone tool, or a workspace with one test module that fails to import cannot read
any rule through `show`.

## 4. Decision Outcome

Chosen: A, per-rule entrypoints (b) pending the user's answer to q1, collection failure (ii) pending q2.

1. **Command**: `devkit docs show <CAP ID>#<slug>... [-w ROOT] [--format text|json] [-q] [-v] [--strict]`, a
   command of `devkit_docs.features.evidence`. Every argument MUST be a rule ID resolved through the shared rule
   resolution. All arguments are resolved before any collection runs, and every failing argument is reported
   (`DOCS_ID_UNRESOLVED`, `DOCS_ID_DUPLICATE`, `DOCS_RULE_UNRESOLVED`, `DOCS_RULE_DUPLICATE`, or `ARGUMENT_INVALID`
   for a capability ID or another document ID) before the command exits `2` without collecting. Repeated arguments
   naming the same canonical rule are shown once, in first-argument order, with the first argument's alias.
2. **Collection**: one collection per call, shared by all arguments. IF the collection fails
   (`EVIDENCE_COLLECTION_FAILED`, `EVIDENCE_PLUGIN_DISABLED` or `EVIDENCE_COLLECTION_UNAVAILABLE`), THEN the command
   MUST still print the lookup of every rule, with `status` `planned` or `partial` when the rule has that marker and
   none otherwise, null counts and no tests, and report the warning `RULE_EVIDENCE_UNCOLLECTED` naming the
   collection's code and its `[ACTION]`; exit `0` (`1` under `--strict`). The meaning of `implemented` and
   `unverified` is unchanged: they are never shown without a collection.
3. **Status and marker**: the rule's computed status (`PADR-computed-rule-status`), its `marker` and `work` from the
   rule record, and `work_status`: the status of the document `work` resolves to through aliases, or none.
4. **Decisions**: the references inside the rule's extent whose target resolves to exactly one document of kind
   `decision` (ADR) or `proposal-decision` (PADR), once each in first-citation order, with that document's status
   and path. A citation that resolves to nothing is left out without a notice; `RULE-document-reference` already
   reports it.
5. **Entrypoints**: a rule MAY carry one indented continuation line in its extent that starts with `Entrypoints:`
   followed by comma-separated code spans, each a file path under the path contract of
   `CAP-TRACE-code-entrypoints` (files only). The lookup lists those that exist as `source=rule`, then always the
   capability's `entrypoints` frontmatter as `source=document`. A listed path that violates the contract, names a
   directory or does not exist is left out with the warning `RULE_ENTRYPOINT_INVALID` naming the rule, line and path
   (surface only: no `RULE-*` check, never blocking). The evidence feature reuses
   `devkit_docs.features.governance.services.entrypoint_paths` for the contract, through the new edge
   `feature_dependencies.evidence += devkit_docs.features.governance` (acyclic: governance does not depend on
   evidence). Rule-level paths are not part of `devkit docs list --file` or `RULE-code-entrypoints`.
6. **Tests**: every collected test of the rule with `counted`, `reason` and `conditional`, in collection order, as
   `devkit docs evidence` reports them; no result.
7. **Text**: the rule's lines from its item line to the end of its extent, as written (marker included).
8. **Text output**: first the result lines of every rule in order, then the summary, then the rule texts:

   ```text
   [RULE_STATUS: <rule ID> status=<status|-> marker=planned|partial|- work=<ID|-> work_status=<status|-> counted=<n|-> excluded=<n|-> conditional=<n|-> document=<CAP ID> document_status=<status> path=<path> line=<n> name="<name>"]
   [RULE_DECISION: <rule ID> decision=<ID> status=<status> path=<path>]
   [RULE_ENTRYPOINT: <rule ID> path=<path> source=rule|document]
   [EVIDENCE_TEST: <node ID> rule=<rule ID> counted=yes|no reason=-|skip|xfail conditional=yes|no]
   [RULE_SHOW: rules=<n> collected=<n|-> head=<commit|->]
   [RULE_TEXT: <rule ID> lines=<n>]
   <the n lines of the rule as written>
   ```

   `RULE_STATUS` appends `alias=<alias>` when the argument used one, as `[CAP_RULE: ...]` does. Zero-count kinds
   print no line. Only the `RULE_TEXT` blocks, last in the output, hold raw lines.
9. **JSON**: one object `{"head", "collected", "rules": [{"id", "document", "slug", "name", "path", "line",
   "document_status", "alias", "status", "marker", "work", "work_status", "counted", "excluded", "conditional",
   "decisions": [{"id", "status", "path"}], "entrypoints": [{"path", "source"}], "tests": [{"node", "counted",
   "reason", "conditional"}], "text"}], "notices"}`; list keys are always present, absent scalars are `null`.
10. **Exit**: `0` when the lookup is produced, whatever the statuses and including a degraded lookup; `2` on any
    argument error of decision 1; warnings (`RULE_EVIDENCE_UNCOLLECTED`, `RULE_ENTRYPOINT_INVALID`,
    `DOCS_DOCUMENT_INVALID`) exit `0`, `1` under `--strict`.
11. **No new check**: no `RULE-*` check is added for decision citations that do not exist;
    `RULE-document-reference` already reports every unresolved prose citation (`materials/planning-evidence.md`).
12. **Head**: `head` is the workspace's HEAD commit; the lookup reads the working tree, uncommitted edits included,
    as `devkit docs evidence` does.

## 5. Consequences

- Good: one call answers "what does this rule say, why, where is it built and what verifies it"; `resolve`, `refs`
  and `evidence` keep their contracts.
- Good: `show` stays usable where collection is unavailable; planned and partial rules still show their status.
- Good: rule-level entrypoints are explicit and opt-in, so no existing rule changes meaning; paths follow the one
  path contract.
- Bad: every call pays one collection; an agent batching several rules passes them in one call.
- Bad: one new feature edge (evidence → governance) and two warning codes.
- Neutral: rule-level paths are not found by `devkit docs list --file`; the reverse query stays document-level.

## 6. Confirmation

Unit tests of decision extraction (ADR and PADR, unresolved, superseded, repeated citations) and of the
`Entrypoints:` line (file, directory, missing, contract violation, absent, fenced lookalike); integration tests of
text and JSON output, `RULE_TEXT` blocks last, every argument error reported before collection, the degraded lookup
on each collection code and exit codes with a fake collection;
an e2e run of `devkit docs show` on a fixture workspace with one marked test.
