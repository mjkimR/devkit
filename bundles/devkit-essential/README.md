# devkit-essential

## Overview

The `essential` content bundle for `devkit sync` provides the generic development subagents, the orchestration stance
document and opt-in user-invoked workflow skills, so a lightweight or catalog-only repository gets generic delegation
without the document rules. Layer: Content bundles (`bundles/`) in `ARCH-05-1-containers`. Boundary: requires nothing
outside `bundles/`; the wheel imports nothing and declares no runtime dependency, and devkit-docs and devkit-catalog
require it with an exact pin.

## Provides

| Preset | Default | Contents |
| --- | --- | --- |
| `essential:subagents` | yes (`auto_select = true`) | Generic subagents `role-worker`, `scout`, `reviewer`, `implementer` and `moonshot-designer`; `.devkit/managed/essential/orchestration.md` and its `orchestration/` directory, plus `.devkit/managed/essential/moonshot.md` |
| `essential:skills` | no | User-invoked skills `kit-orchestrate`, `kit-moonshot`, `kit-decision-brief`, `kit-code-sweep`, `kit-review-triage`, `kit-polish-skill`, `kit-retro`, `kit-product-review`, `kit-skillify`, `kit-knowledge` and `kit-docs-enrich` |

The bundle adds no line to the root `AGENTS.md` block and needs no `devkit get-context`. Select
`essential:skills` when you want its skills. A user-global skill of the same name can shadow the project copy, so make
the check in `CAP-DIST-essential-bundle` first.

## Install and Quick Start

Usually installed through devkit-docs or devkit-catalog; see [INSTALL_GUIDE](../../guides/INSTALL_GUIDE.md) for the
full dependency set. Direct form:

```bash
uv add --dev "devkit-essential @ git+https://github.com/mjkimR/devkit.git@<tag>#subdirectory=bundles/devkit-essential"
uv run devkit sync                                   # deploys essential:subagents
```

To tune model levels or target agents, set `agents` and `[subagents]` in `.devkit/config.toml`; to customize a
subagent's host settings or base prompt, run `uv run devkit override create essential:<subagent>`. Projects upgrading
from a release that shipped the subagents in the `docs` bundle rename `docs:<subagent>` role keys and overrides to
`essential:<subagent>` (no alias; see `CAP-DIST-essential-bundle`).

## Select a collaboration pattern

For an open choice, start at `.devkit/managed/essential/orchestration.md`. For a known method, read the
corresponding file in `.devkit/managed/essential/orchestration/` directly. A coordinator can split a review
with `review-lenses.md` and give each reviewer just its checks and evidence requirements.
Follow a named pattern even for sequential work. Simple or sequential work without a specified or necessary
method can skip the pattern files.

| Decision | File |
| --- | --- |
| Divide independent work | `parallel-lanes.md` |
| Verify an artifact independently | `builder-verifier.md` |
| Rank attempts with a reproducible evaluator | `best-of-n.md` |
| Compare independent proposals on shared criteria | `council.md` |
| Review distinct failure modes | `review-lenses.md` |

The standalone `kit-orchestrate` and `kit-moonshot` skills each carry matching files under `orchestration/`.
Keep both copies identical to the bundle patterns. The shared stance appears inline in
`kit-orchestrate/SKILL.md` and in `kit-moonshot/orchestration.md` relative to the skills directory.

## Delegate a task

With the skills preset installed, `$kit-orchestrate` hands the hands-on work of a task to subagents and keeps the plan,
the decisions and the integration of results.

> $kit-orchestrate Fix the failing parser test and update its documentation.

Without a task it uses the one under discussion, or asks for one. It has no modes or options. To start more subagents,
say so in plain words:

> $kit-orchestrate Compare these three storage options. Delegate as broadly as you can.

If you have several independent tasks, ask for leads:

> $kit-orchestrate with lead: fix the parser crash, speed up the import and update the setup guide.

Each task gets its own lead, and the leads run at the same time. A lead hands the investigation, edits and checks of
its task to its own subagents and returns one result. Without the request, `$kit-orchestrate` assigns subagents directly.

One subagent finds the cause of a defect, fixes it and runs the check. A failed check is repaired as long as
the attempts make progress. Otherwise the coordinator changes the approach, and then reports what stays broken. A very
small task can take longer than without the skill.

## Explore a breakthrough

The same `essential:skills` selection provides both `/kit-orchestrate` and `/kit-moonshot`.
To add it alongside the default `essential:subagents`, use this command.

```bash
uv run devkit add essential:skills
```

For an installed global tool, use `devkit add --global essential:subagents essential:skills` instead.
Global selection needs the roles explicitly.

Use `/kit-moonshot` on the current problem or supply a task. For example, in Codex, try the following prompt.

> $kit-moonshot Can we eliminate the manual reconciliation step while keeping every confirmed order and preventing duplicate charges? Design only.

Invoke `/kit-moonshot` on its own. It uses the shared orchestration rules for parallel work, separate
write scopes and evidence collection. Invoking both skills runs one competition with one coordinator.
Moonshot controls what each worker sees, the experiment budget, independent scoring and when to stop.

For a working candidate, specify the checks and the permitted workspace. Try the following prompt.

> $kit-moonshot Explore alternatives to the nightly job. Build and benchmark candidates in temporary directories. Leave the live project untouched.

The coordinator checks for misleading measurements before comparing attempts. For example, if a design
removes a nightly job, measure when the same result becomes available and include work moved to support.
By default, two conventional attempts get the baseline and acceptance check. An independent designer gets an extreme
goal and binding constraints. Missing that goal is expected.

A separate worker tests the riskiest assumption even if a conventional fix succeeds first. If it holds,
the same worker builds a candidate in isolation, measures it and revises it while evidence justifies the effort.
For design-only work the worker traces cases, looks for counterexamples and revises the plan. For example,
try a lost payment acknowledgement and a retry to see whether the proposed mechanism prevents duplicate charges.
A successful first test alone cannot win. The coordinator scores full candidates independently and reports
partial gains and how to reproduce them before cleanup.

The default is four assignments per round for up to two rounds. Deeper exploration defaults to two
conventional attempts, two designers and two experimenters for up to three rounds. Specify the number
of conventional attempts, moonshot teams or rounds in plain language. Only omitted settings keep their defaults.

> $kit-moonshot Explore alternatives to the nightly job with three conventional attempts and five moonshot teams per round. Run up to five rounds.

Each moonshot team pairs a designer with a separate experimenter. This example takes 13 assignments per round.
Limited concurrency queues the extra work. If the requested counts conflict with a hard budget, the coordinator
uses your stated priority or asks once which setting to change.

“Up to five rounds” allows an early stop on verified success. “Exactly five rounds” continues exploring
fresh hypotheses after a success and compares verified candidates across rounds. If a binding limit or
lack of new evidence ends the search early, the coordinator reports why.
At the limit, expect an extension question only if a specific experiment could change the result.
The skill respects existing edit permissions and leaves unverified changes unapplied.

To commission one design from another workflow, read `.devkit/managed/essential/moonshot.md` when dispatching
the `moonshot-designer` subagent. Keep the workflow's own budget, permissions and reporting. The optional skill carries
the same guidance in `references/core.md` for use outside a project. Keep both copies identical.
If a host lacks the designer, the competition reports the missing coverage and cannot select a winner.

## Review and fix code

`$kit-orchestrate` collects check results but starts no code review on its own. Invoke `$kit-review-triage` when the change is ready.

> $kit-review-triage Review the working-tree diff.

The skill fixes verified P1 and P2 findings. It also fixes a P3 that takes a few harmless lines and leaves
the other P3 findings as suggestions. A pass without a P1 ends after the fixes and checks. A P1 in the
first pass triggers one follow-up on the repairs.

> $kit-orchestrate $kit-review-triage Review and fix the parser changes using independent reviewers.
>
> $kit-review-triage Review the parser changes and report only.

## Review the last task

With the skills preset installed, invoke `$kit-retro` after a task or narrow it with `$kit-retro kit-polish-skill`
or `$kit-retro repeated tool calls`. To focus on upcoming work, use `$kit-retro start` and later `$kit-retro` in the
same conversation. No setup or observation log is required. The response ranks defects (P1), worthwhile
improvements (P2) and minor friction (P3). A P3-only result recommends leaving things alone.

For user-global installation, run `devkit add --global essential:skills`. If that preset is already selected,
run `devkit sync --global` after updating the package.

## Review a product decision

With the skills preset installed, use `$kit-product-review` on its own to investigate a problem or assess a proposal.
The review requires no subagents and grants no permission to implement changes.

> $kit-product-review validate — Should we let customers switch bookings without cancelling first?
> Check what happens if someone else takes the last spot.

For independent alternatives, invoke both skills on a host with the generic subagents available.

> $kit-orchestrate $kit-product-review full — Rethink booking changes. Compare the current flow with alternatives,
> including recovery when the last spot disappears. Suggest a reversible experiment.

The coordinator gives `scout` the current product to inspect and `moonshot-designer` only the goal, outcomes and constraints.
It checks each alternative against the evidence and reports any role it had to replace. The full review identifies
the strongest evidence against its recommendation and the test that could change it.

## Curate Knowledge

Invoke `$kit-knowledge` in Codex or `/kit-knowledge` to create or update Knowledge in the current project.
For example, use `/kit-knowledge explain the benchmark slowdown` for work in this conversation
or `/kit-knowledge MAT-example` for a specific material. The skill checks the evidence, updates
a matching entry where possible and reports what readers can verify. Without project docs support
it leaves findings unsaved. Installing the skill never enables automatic curation.

## Find missing guidance

Try `$kit-docs-enrich Intent for failed imports` in Codex or `/kit-docs-enrich drift in the import guide`.
A kind, area, path, question or deliberate broad pass starts immediately. A broad pass samples one reader path.
With just `/kit-docs-enrich`, you get one recommendation and a choice of focus before the review starts.
The skill works without devkit or a docs directory. A Knowledge focus alone requests lookup only.

The review shows up to five ranked groups across numbered fixes and open decisions. For example, it can offer
to link an error to existing recovery steps and ask whether a retry exception should cover manual imports.
You see what each choice changes. Ask for “details for 2” to inspect the sources and exact draft for that item.

Even when tests show exactly what happens, you may get a question about what to preserve.
Should one bad row force an uploader to retry the whole file? Expect one question at a time,
usually up to three to start. Answer in your own words or skip an item, a topic or the whole interview.
Only choices you explicitly make for future cases can support an Intent proposal.

Invocation alone leaves files untouched. “Apply all” covers only the displayed fixes.
Use “apply except 2” or “only 2” to narrow the batch. Answering a question selects no fixes.
You can authorize a specific repair up front, such as fixing broken links in one guide.
The agent rechecks the sources, follows your project workflow and tests whether readers can find the answer.

## Structure and Verification

- `src/devkit_essential/bundles/essential/bundle/`: the bundle manifest, `subagents/`, `orchestration.md`, `orchestration/`, `moonshot.md` and
  `skills/`.
- `tests/integration/bundles/essential/`: bundle, preset, subagent, skill, global-eligibility and one-sync-upgrade
  tests.

```bash
just test essential
```

## Documentation

- `CAP-DIST-essential-bundle`: presets, subagent placement, the stance document, the skills and the upgrade from the
  `docs` bundle.
- `CAP-DIST-agent-projections`: subagent host status, native settings, role-file specialization, `moonshot-designer` briefs
  and built-in model-level mappings.
- `CAP-DIST-sync-and-transactions`: `[subagents]` configuration keys and level precedence.
- `CAP-DIST-content-packages`: the wheel's dependency position.
- `ARCH-05-4-distribution-components`: distribution components.
- Reference: [distribution](../../docs/reference/development/reference/distribution.md).


## Create a repository skill

Invoke `$kit-skillify` in Codex or `/kit-skillify` with the current task, a focus or a description.

- Capture what worked with `$kit-skillify regenerate API fixtures` during a repair.
- Design a future task with `$kit-skillify design a skill to check generated fixtures against a baseline`.
- Combine both with `$kit-skillify capture this repair and add a performance comparison next time`.

The creator finishes any current work and checks first. It describes how to verify each untried step
or assumption without running the proposed work. The skill lives in your repository’s bundle even when
the creator is global. Successful distribution tells you the skill is available. Check individual steps
against their own success criteria.

Unless you already chose, the creator asks once per new skill about learning. The default is OFF.
Either way, the skill consults applicable Knowledge and runs its own checks without the creator.
With explicit ON it also reviews actual work after checks, saves and reports verified nonconflicting
additions within scope and asks for one decision on conflicts, changed judgments and procedure changes.
Existing skills keep their behavior. To switch later, request an edit to the owning skill and approve
the change before syncing it.
