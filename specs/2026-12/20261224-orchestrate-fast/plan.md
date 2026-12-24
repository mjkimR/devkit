---
id: PLAN-orchestrate-fast
spec: SPEC-orchestrate-fast
---

# Technical Plan: `SPEC-orchestrate-fast` Active delegation in orchestrate and a fast mode

## 1. Constitution & Invariant Review

- `CAP-DIST-essential-bundle#one-stance-source` requires the carried stance to match the stance document byte for
  byte. Every change therefore stays in the skill-only text before `## Who orchestrates` and from `## Roster` on.
- The stance reads the text after an invocation as the task. The skill-only mode section removes the mode word first,
  so the stance sentence stays true for what remains.
- `CAP-DIST-essential-bundle#review-timing`,
  `CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate` and
  `CAP-DIST-essential-bundle#self-contained-skills` hold unchanged.
- `CAP-DIST-essential-bundle#orchestrate-routing` gains the per-batch comparison of readers and writers and the dispatch behavior. The
  modes and dispatch behavior are a lasting product choice between viable options, so they need a new ADR.
- No accepted ADR rules out a mode. `ADR-essential-delegation-package` keeps `orchestrate` user-invoked, and it stays
  so.

## 2. Architecture Overview & Impact

- **Changed**: `skills/orchestrate/SKILL.md` of the `essential` bundle and its contract tests.
- **Unchanged**: `orchestration.md`, both `orchestration/` pattern directories, the bundle manifest and every other
  package. The SDD and adaptive workflows read the stance document, so they see no difference.
- **Architecture**: unaffected. The change adds no component, dependency or deployed path.
- **Use cases and operations**: unaffected. No use case or runbook covers `orchestrate` dispatch.

Due in the Living Spec stage, not in build:

| Destination | Change |
| --- | --- |
| New ADR | The restored active delegation, its reason and the single `fast` mode; rejected options are the inline exception, a balanced default, levels, a thorough mode and conflict-accepting worktree fan-out |
| `CAP-DIST-essential-bundle#orchestrate-routing` | The comparison of readers and of non-native writers runs once before and once after each batch; a failed required check gets one repair; a requested review goes to a `reviewer`; every unit of hands-on work is handed off; the closed list of the coordinator's own actions replaces the inline exception; each scout gets one question |
| `CAP-DIST-essential-bundle`, new rules | Mode selection, dispatch in both modes and the fast mode additions, each citing its test |
| `bundles/devkit-essential/README.md` | How to invoke `fast:` and `fast`, and what the mode costs |

The ADR must record that active delegation is restored and why. Up to v0.2.1 the skill had no inline exception. Commit
`4e1aee5cb` added one on 2026-12-22 with no recorded reason, against the driver of aggressive parallel delegation in
`ADR-orchestration-stance-as-docs-skill`, section 2. The user asked for the original behavior back.

The new tests of mode selection and dispatch carry no contract marker until those rules exist; the Living Spec stage
adds the markers with the rules.

## 3. Component & Interface Design

| Skill-only part | Content |
| --- | --- |
| `description` | How to select fast mode and its trade-off |
| `## Mode`, before the stance | Selection, removal of the mode word and precedence of outside limits |
| `## Dispatch`, after the roster | Behavior in both modes, including the only list of what the coordinator does itself |
| `## Fast mode` | Everything only fast mode adds |
| `## Routing` | Which subagent takes a handed-off unit; no unrequested review |
| `## Boundaries` | One owner per file; comparison per batch of readers or of writers, with writer status read from the subagent definition |

Selection:

| Arguments | Mode | Task |
| --- | --- | --- |
| `fast: fix the parser` | fast | `fix the parser` |
| `fast` or `fast:` | fast | the task already under discussion |
| `fast refresh is broken` | default | `fast refresh is broken` |
| none | default | the current task |

To drop fast mode later, remove `## Fast mode`, `## Mode` except its line on outside limits, the fast sentence of the
description and the word for the mode in the opening line. Dispatch, Routing and Boundaries stand without them.

## 5. Error Handling & Edge Cases

- The host starts fewer subagents than are ready: queue the rest and name what the limit removed.
- The host blocks the coordinator while subagents run: nothing is lost, because it holds no hands-on unit.
- A result alone blocks progress in fast mode: hand off a sufficient narrower question without redoing the delegated
  unit, which keeps the stance's rule to wait for delegated results.
- A batch comparison finds a change: it cannot name one reader, so the existing rule on uncertain attribution applies.

## 6. Verification & Test Plan

- `test_orchestrate_skill.py` covers AC-01 to AC-08. Write its new assertions first and watch them fail.
- The reader comparison assertion changes from around each assignment to once around each batch, because AC-07 changes
  that contract. The inline assertion gives way to assertions of the hand-off rule and the closed list, and to a
  search of the whole skill for wording that keeps other work with the coordinator. The other existing assertions
  stay as they are or gain tokens.
- The existing essential suites cover packaging, size, self-containment and explicit invocation.
- Run `just lint`, `just check`, `just test-affected` and
  `uv run devkit rules check --phase hygiene` on the skill.
- Text checks cannot show that agents finish sooner. A timing experiment outside this unit decides whether the fast
  wording stays.
