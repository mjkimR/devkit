---
name: spec-ux-review
description: Review drafted screens before code by walking each linked use case through them and scoring each screen on a six-item rubric.
---

# spec-ux-review: UX Walkthrough Review

The `ux-reviewer` role runs this skill isolated and read-only: an optional delegation before code, never a stage
(when: the `spec` skill's `references/effort.md`). It reviews the Screens drafts of `target-docs.md` in Planning
(recorded at `spike`), or of `spec.md` at spec depth before the plan (recorded inside `specify` for
`sdd-spec-feature`, `characterize` for `sdd-spec-bugfix`), so its fixes precede `plan.md` and `tasks.md`.

## Inputs

- The Screens drafts in the UX template's shape (`ux-writing`), with their use case step citations.
- The use cases the drafts list in `usecases`, as they will read after the change.
- `docs/reference/background/ux-objects.md` and the selected namespace's `docs/packages/<name>/reference/background/ux-objects.md` when they
  exist, and the register rows drafted with the screens.
- The Evidence each draft links (wireframe, mock-up or screenshot), when present.

## Steps

### Step 1: Walkthrough

Walk each linked use case's main success scenario, then each extension, through the screens its steps cite. At
every step answer, citing the deciding screen content:

1. Will the actor try to do the right thing here?
2. Will the actor notice that the control for it is available?
3. Will the actor connect the control with the goal?
4. After the action, will the actor see progress toward the goal?

A "no" is a finding naming the use case, step key and screen.

### Step 2: Rubric

Score each screen 0, 1 or 2 on every item; every score below 2 gets evidence (the draft's section, node or row) and
a finding:

- **R1 task fit**: the primary task and the facts to commit to it are present; secondary items have a place.
- **R2 one primary region**: no competing primary regions and no information dumping.
- **R3 states**: every state offers a next action or says why none exists.
- **R4 feedback**: every interaction gives feedback; irreversible ones confirm or can be undone.
- **R5 terms**: labels use the use case's and the glossary's terms.
- **R6 objects**: representations and calls to action match the root and selected namespace `reference/background/ux-objects.md`
  registers plus the drafted rows for the role; not applicable, with the reason, only when neither the file nor
  drafted rows exist or no steering slot is free.

### Step 3: Link items, by hand

`RULE-ux-links` and `RULE-ux-coverage` do not read drafts outside `docs/behavior/ux/`; check their items on the drafts:

- `usecases` and Step cells agree with the step citations, and every step is covered.
- Targets name drafted or existing screens; every screen has an exit and is reachable from an entry; a modal closes.

Label each such finding `link check (reviewer judgment)` in its `issue` and keep it out of the rubric; the rules
confirm it at `living-spec-draft`. For screens already in `docs/behavior/ux/` that the drafts link and leave unchanged, report
rule results as inputs; never re-judge them.

## Report

Findings carry no severity. Record one `ux-review` envelope per round, naming the last commit; when the reviewed
`spec.md` is uncommitted, state that in an assumption:

```bash
devkit workflow envelope new --unit <dir> --kind ux-review --stage <specify|characterize|spike> \
  --summary "<use cases walked; rubric per screen, e.g. UX-a R1=2 R2=1 R3=2 R4=2 R5=2 R6=n/a>" \
  --head $(git rev-parse HEAD) --assume "reviews the uncommitted Screens section of spec.md" --findings-file - <<'YAML'
- issue: "<UC> 2: the actor cannot tell the draft was saved (walkthrough question 4)"
  evidence: "spec.md Screens > <screen> > Interactions row Save"
  failure_condition: "<when the actor fails>"
  suggested_action: "<recommended change to the draft>"
YAML
```

- At most two rounds per unit for independent reviewers; a second round reviews the revised drafts and the first round's findings.
- In Development at `build-verify`, the implementer closes the last round with a further `ux-review` envelope
  repeating each finding with `resolution: resolved`, or `resolution: waived` and a `waiver` reason.
- Include findings already folded into the draft at `specify` or `characterize`, citing the retained draft change
  and its implementation verification; draft fixes are reported in this Development closure.
- Treat the implementer's closure as a closing record, not another independent reviewer round.

```bash
devkit workflow envelope new --unit <dir> --kind ux-review --stage build-verify \
  --summary "implementer closure of ux-review-01; verified implementation against revised Screens" \
  --head <implementation-sha> --findings-file <last-round-findings-with-resolutions.yaml>
```

- In Planning open findings go to the user at `plan-accept` (the `spec` skill's `references/planning.md`).

## Completion

- [ ] Every linked use case was walked, main scenario and extensions, and every screen scored on R1-R6.
- [ ] The envelope holds the findings without severity, and the independent reviewer round count is at most two.
