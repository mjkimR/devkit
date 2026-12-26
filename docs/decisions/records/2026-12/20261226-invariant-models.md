---
id: ADR-invariant-models
title: Check invariant documents with TLA+ models
summary: For invariant documents about states, we run a TLA+ model by a devkit command and fail the rules check when a rule changed since the last passing run, to find gaps by a check, accepting Java for authors of modelled rules.
proposal: SPEC-invariant-documents
status: accepted
created_at: 2026-12-25
---

# [ADR-invariant-models] Check invariant documents with TLA+ models

## 1. Context & Problem Statement

An invariant document about states has to give every combination of state and event an outcome, also when sessions run at
the same time or stop halfway. A reader does not find all such cases. In the trial a TLA+ model reported 42 undecided cases
of request ownership in its first version, and orders of events in which two tasks own one request
(`MAT-invariant-model-trial`). A model helps only while it matches the rule text, and nothing in the repository runs one or
notices that a rule changed. The wheels need Python only; TLA+ needs Java.

## 2. Decision Drivers

- As much as possible is decided by a check and not by a reader's attention.
- A changed rule without a new model run is visible.
- Consuming projects use the same way without building a runner.
- A project without models needs neither Java nor a download.
- A missing tool never looks like a passed check.

## 3. Considered Options

For running a model:

- **A. A `devkit` command with an expected result per configuration (selected)**: one way for all projects, and one writer
  of the run record. A new command with a contract to maintain.
- **B. A script in this repository**: the smallest change. Each consuming project builds its own runner, and nothing
  writes a record that a shared check can read.
- **C. A pytest helper**: runs with the tests. All developers need Java, or skipped models look like passed ones.

For a changed rule:

- **D. The rules check fails until the model has passed again (selected)**: no stale model. A wording repair needs a run.
- **E. A warning**: lighter, and it can stay for long.
- **F. A review instruction**: nothing to build; depends on attention.

For the checker, a Python state search was weighed against TLA+ in the trial. TLA+ is an established language and covers
interruption and order without a search written for each subject. Lean suits proofs about pure functions and is no default.

## 4. Decision Outcome

Chosen options: A and D, because they put the decision into a check for every project (first three drivers), while the
project-supplied checker keeps Java away from projects without models.

1. A subject with states gets a TLA+ model by default. A review decides whether a subject has states.
2. A devkit command runs every configuration and compares it with its expected result, including the runs that must fail
   (user). → `CAP-DOCS-invariant-models#model-run` (MUST), `CAP-DOCS-invariant-models#expected-result` (MUST).
3. The project supplies and pins the checker file; devkit downloads nothing (user). One pin in `.devkit/config.toml` with
   version and SHA-256 serves all models of a project (user); the same entry names the file's path. → `CAP-DOCS-invariant-models#project-checker` (MUST).
4. A missing Java or checker is a failure (user). → `CAP-DOCS-invariant-models#unavailable-checker` (MUST).
5. Only a complete passing run writes the record: one digest over all inputs together and one for each input. The joint
   digest makes a merge of two separate runs fail until the model has run again. → `CAP-DOCS-invariant-models#run-record` (MUST).
6. `devkit rules check` compares the record with the files and fails on a difference, without starting a program (user).
   → `CAP-GOV-spec-rules#model-freshness` (MUST).
7. Model files live in `<INV ID>/model/` beside the document (user).
   → `CAP-DOCS-document-model#invariant-support` (MUST).
8. The manifest names the rules that the model represents and those it does not. A rule in neither list is an error, so
   nobody overlooks a new rule. Only a change to a represented rule needs a new run.
   → `CAP-DOCS-invariant-models#manifest` (MUST), `CAP-DOCS-invariant-models#inputs` (MUST).
9. This repository starts with TLA+ v1.7.4, on which the trial's results rest (user).

## 5. Consequences

- Good: a rule of a modelled subject cannot change unnoticed.
- Good: runs that must fail show that a property can fail at all.
- Good: a rewritten ID of another document, a moved line break or a removed `[planned]` marker with its
  `Replaces` sentence needs no run by itself.
- Neutral: `ADR-opt-in-contract-links` stays in force. The lists say what a model represents and not how a rule is verified
  otherwise; tests stay optional links.
- Bad: if a rule changes only in which other document it cites, the check does not notice it.
- Bad: an author who changes a modelled rule needs Java and the checker, also for a wording repair. The request ownership
  model takes about four minutes with five processes.
- Bad: a passing run can be recorded for a changed rule that the author did not carry into the model. The record cannot
  show this; a reviewer compares rule and model.
- Risk: a release asset on GitHub can be replaced. The recorded SHA-256 detects this.
- Follow-up: reconsider the warning (option E) if authors rerun models mainly for wording repairs.

## 6. Confirmation

`RULE-invariant-model` compares the record at each commit. Tests of the command use a stand-in for the checker, so the suite
needs no Java. The full CI, which runs nightly and before a release, runs the real models with the real checker. Agreement of model and rules is review only.
