---
id: MAT-invariant-planning-options
title: Options for the open questions on invariant documents
summary: "Evidence, compared options and a recommendation for Q4 to Q9 of the invariant documents proposal: citations, rule loading, stale models, the domain boundary, running models and their location."
created_at: 2026-12-25
---

# [MAT-invariant-planning-options] Options for the open questions on invariant documents

Repository facts are from commit `0864d2b40`, trial facts from the prototype that `MAT-invariant-documents-trial`
describes. Q4 follows from a decision in force. Q5, Q7 and Q9 have one option that fits the current conventions. Q6 and
Q8 are open choices.

## Q4. Citations of a moved rule

**Facts**

- `ADR-capability-rule-ids` clause 8, decided by the user, allows no rule alias. The author updates every citation in the
  same change.
- `devkit rules check` reports a stale citation in current documents, accepted ADRs included, as an error. Contract
  markers in tests are checked at collection. Completed specs, `materials/`, bundle text and source comments are not
  checked.
- An accepted ADR may get reference repairs. A completed spec is never rewritten.
- The trial removed 14 rule IDs. Outside this proposal, 4 citations name them: 3 in one ADR and 1 in another document. No
  test and no completed spec cites them. Other subjects can cost more: the repository holds 4,696 rule citations, 2,211 of
  them in tests and 1,207 in completed specs.

| Option | Gain | Cost |
| --- | --- | --- |
| A. Rewrite current citations, leave history | No new mechanism; the checks find what is left | An old ID in a completed spec stops resolving, as after a rename today |
| B. Rule alias | Old IDs keep resolving | Reverses clause 8; two names for one rule |

**Recommendation**: A. The spec that moves a subject keeps the list of old and new IDs, so a reader of history can find
the new rule.

## Q5. Loading the followed rules

**Facts**

- `devkit docs show <CAP ID>` prints two lines and no rule text. It follows no frontmatter relation.
- The 67 request ownership rules are a file of 16 KB. Printing them with the status and entrypoint lines of
  `devkit docs show` would take an estimated 31 to 96 KB.
- In the trial, agents answered about equally well with the current and the trial documents.

| Option | Gain | Cost |
| --- | --- | --- |
| A. Only list IDs in `invariants:` | Nothing to build | An agent that uses `show` alone does not learn of them |
| B. `show <CAP ID>` prints ID, path and rule count of each followed document | One short line each; the agent opens the file it needs | One more step for the agent |
| C. `show <CAP ID>` prints all followed rules | No further step | 16 KB or more per followed document, also when the task does not touch them |

**Recommendation**: B, with one sentence in the docs context: before changing behavior that a capability covers, read the
invariant documents that it follows.

## Q6. A model older than the rule text

**Facts**

- Digests have precedents: remark anchors report drift as a notice, override drift warns or blocks by configuration. No
  decision covers digests of rule text.
- The trial model names all rule IDs and fails if their number differs, but nothing compares it with the document. A
  changed wording stays unnoticed.

| Option | Gain | Cost |
| --- | --- | --- |
| A. Review instruction only | Nothing to build | Depends on a reader's attention |
| B. Digest per rule, mismatch is a warning | Names the changed rules | A warning can stay for long |
| C. Digest per rule, mismatch is an error | A rule cannot change without a new model run | A wording repair also needs the run, and so Java |

Only a passing model run writes the digests. They then mean "the model passed against this text". They do not mean that
model and text say the same, which stays a review question.

**Recommendation**: C. It applies only to a document that has a model.

## Q7. The line to `domain/`

**Facts**

- Four domain documents exist. None contains a MUST. The domain instruction already tells authors to cite the owner of a
  rule and not to copy it.
- 15 of their sentences still decide which changes are allowed, 11 of them in `DOMAIN-feedback-lifecycle`. An example is
  that a recurrence reopens neither dismissed nor resolved feedback.

| Option | Gain | Cost |
| --- | --- | --- |
| A. Domain says what a concept or state means and how concepts relate; the invariant document says which changes are allowed | Matches the current ownership table | Some sentences move when their subject moves |
| B. Lifecycles move to invariant documents as a whole | One place per lifecycle | Splits the vocabulary between two kinds |
| C. Domain documents keep lifecycles including allowed changes | Nothing moves | Rules of one subject stay in two kinds, which this proposal wants to end |

**Recommendation**: A. If no domain document defines a subject's states, the invariant document defines them in its
subject section. A definition stands in one of the two, and the other cites it.

## Q8. Running a model

**Facts**

- `devkit rules check` has no rule that starts another program. A changed `.tla` file under `docs/` selects no model run
  in `just test-affected`.
- The repository uses no Java. A pinned download with a SHA-256 has a precedent in `scripts/fetch_model.py`.
- TLC exits with 0 for a property that holds, 12 for a violated invariant and 13 for a violated temporal property. It has
  no way to declare an expected failure. 39 of the 54 trial configurations must fail.
- `Decisions.tla` runs in about 1.5 seconds, all 54 configurations in about 4 minutes with five processes.
- TLA+ v1.8.0 was published on 2026-12-24, and GitHub lists a SHA-256 for it. For v1.7.4 GitHub lists none; the trial
  computed its own. GitHub marks neither release as immutable, so only a recorded digest detects a replaced file.

| Option | Gain | Cost |
| --- | --- | --- |
| A. Script and `just` recipe in this repository | Smallest | Consuming projects build their own; Q6 option C has no shared writer |
| B. pytest helper | Runs with the tests | Each developer needs Java for the tests, or skipped models look like passed ones |
| C. `devkit docs model check <INV ID>` | One command here and in consuming projects; writes the digests of Q6 | A new command with contract and tests |

**Recommendation**: C.

- A file `model.toml` beside the model lists the checker version, its SHA-256 and the expected result of each
  configuration.
- The project supplies the checker file, and the command verifies its digest. The command downloads nothing. This
  repository gets a fetch recipe like the one for its embedding model.
- If Java or the checker is missing, the command fails and says what is missing. It never reports a model as passed or
  skipped.
- The author runs it after changing a rule or a model. CI runs it when either changed. `devkit rules check` compares
  digests only and needs no Java.
- Start with v1.7.4, on which all results rest. A later version is a change of one file and one full run.

## Q9. Location of a model

**Facts**

- A `.tla` file in a directory beside the prototype's document is an error of `RULE-id-convention`. The kind must declare
  its support path.
- Domain and operations documents keep support in a directory with the document's name beside the document.

| Option | Gain | Cost |
| --- | --- | --- |
| A. `docs/invariants/<area>/INV-<slug>/model/` beside `INV-<slug>.md` | Follows the existing pattern; moves and is archived with the document | The kind needs a support path |
| B. A directory per document that also holds the document | One place | Differs from capabilities; every document gets a directory |
| C. Under `tests/` | Near other checks | The rules and their model lie apart |

**Recommendation**: A.
