---
id: PLAN-orchestrate-fast
spec: SPEC-orchestrate-fast
---

# Technical Plan: `SPEC-orchestrate-fast` Active delegation in orchestrate

## 1. Constitution & Invariant Review

- `CAP-DIST-essential-bundle#one-stance-source` requires the carried stance to match the stance document byte for
  byte. Every change therefore stays in the description and the skill-only text from `## Roster` on.
- The stance reads the text after an invocation as the task. No mode word changes that text, so the sentence stays true.
- `CAP-DIST-essential-bundle#review-timing`,
  `CAP-DIST-essential-bundle#missing-generic-subagent-in-orchestrate` and
  `CAP-DIST-essential-bundle#self-contained-skills` hold unchanged.
- `CAP-DIST-essential-bundle#orchestrate-routing` gains the per-batch comparison of readers and writers and the
  dispatch behavior. Active delegation without modes is a lasting product choice between viable options, so it needs a
  new ADR.
- `ADR-essential-delegation-package` keeps `orchestrate` user-invoked, and it stays so.

## 2. Architecture Overview & Impact

- **Changed**: `skills/orchestrate/SKILL.md` of the `essential` bundle and its contract tests.
- **Unchanged**: `orchestration.md`, both `orchestration/` pattern directories, the bundle manifest and every other
  package. The SDD and adaptive workflows read the stance document, so they see no difference.
- **Architecture**: unaffected. The change adds no component, dependency or deployed path.
- **Use cases and operations**: unaffected. No use case or runbook covers `orchestrate` dispatch.

Due in the Living Spec stage, not in build:

| Destination | Change |
| --- | --- |
| New ADR | The restored active delegation without modes and its reason; rejected options are the fast mode, the inline exception, a balanced default, levels, a thorough mode and conflict-accepting worktree fan-out |
| `CAP-DIST-essential-bundle#orchestrate-routing` | The comparison of readers and of non-native writers runs once before and once after each batch; a failed required check gets one repair; a requested review goes to a `reviewer`; every unit of hands-on work is handed off; the closed list of the coordinator's own actions replaces the inline exception; steps without a coordinator decision between them are one unit; each scout gets one question |
| `CAP-DIST-essential-bundle`, new rules | Dispatch, unit size and broader delegation on request, each citing its test |
| `bundles/devkit-essential/README.md` | That the skill delegates actively, and that a user can ask for broader delegation in plain words |

The ADR must record that active delegation is restored and why. Up to v0.2.1 the skill had no inline exception. Commit
`4e1aee5cb` added one on 2026-12-22 with no recorded reason, against the driver of aggressive parallel delegation in
`ADR-orchestration-stance-as-docs-skill`, section 2. The user asked for the original behavior back.

The ADR must also record the fast mode as tried and rejected. A `fast:` argument started more subagents. It gained
nothing on three independent questions. On a small defect it took 60 and 47 seconds against 143 and 111 for the draft
default, but in both runs the coordinator had found the cause within its quick lookups, so the gain came from no rule of
that mode. Once the default delegates actively, the owner no longer needs a mode.

The new tests of dispatch behavior carry no contract marker until those rules exist; the Living Spec stage
adds the markers with the rules.

## 3. Component & Interface Design

| Skill-only part | Content |
| --- | --- |
| `description` | What the skill does and that only an explicit invocation starts it |
| `## Dispatch`, after the roster | Precedence of outside limits, broader delegation on request, unit size and the only list of what the coordinator does itself |
| `## Routing` | Which subagent takes a handed-off unit; no unrequested review |
| `## Boundaries` | One owner per file; comparison per batch of readers or of writers, with writer status read from the subagent definition |

## 5. Error Handling & Edge Cases

- The host starts fewer subagents than are ready: queue the rest and name what the limit removed.
- The host blocks the coordinator while subagents run: nothing is lost, because it holds no hands-on unit.
- The cause of a defect lies outside the assigned write scope: the `implementer` stops and reports the path, and the
  coordinator decides the next handoff.
- A batch comparison finds a change: it cannot name one reader, so the existing rule on uncertain attribution applies.

## 6. Verification & Test Plan

- `test_orchestrate_skill.py` covers AC-01 to AC-08. Write its new assertions first and watch them fail.
- The reader comparison assertion changes from around each assignment to once around each batch, because AC-07 changes
  that contract. The inline assertion gives way to assertions of the hand-off rule and the closed list, and to a
  search of the whole skill for wording that keeps other work with the coordinator. Assertions about
  the fast mode go, and one asserts that no mode syntax remains. The other existing assertions stay as they are or
  gain tokens.
- The existing essential suites cover packaging, size, self-containment and explicit invocation.
- Run `just lint`, `just check`, `just test-affected` and
  `uv run devkit rules check --phase hygiene` on the skill.
- Text checks cannot show that agents finish sooner. The timing runs behind the unit-size rule are outside this unit.
