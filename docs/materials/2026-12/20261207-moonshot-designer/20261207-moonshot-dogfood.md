---
id: MAT-moonshot-dogfood
created_at: 2026-12-07
---

# [MAT-moonshot-dogfood] Moonshot dogfood run on its own proposal

The first Planning turn of `SPEC-moonshot-designer` ran the proposed procedure on this proposal once: the moonshot
output (section 1), the divergence classification against the Planning design (section 2) and the run record
(section 3).

## Run conditions

- A fresh `general-purpose` subagent received only the proposal's intent, its success outcomes, the owner's modest
  expectation and the three hard invariants (secrets and personal data, destructive operations, published
  compatibility contracts). It was told not to read the repository and made zero tool calls.
- It was not fully unanchored: Claude Code loads `CLAUDE.md` and `AGENTS.md` into a `general-purpose` subagent
  (`MAT-moonshot-isolation-evidence`), so the root `AGENTS.md` and the user's global instructions were in its
  context. Its output shows no repository-specific concept beyond what the brief named.
- The main design compared against is `proposal.md` as drafted plus the Planning resolutions of this turn taken
  before the comparison (brief-only input, dedicated subagent, record in `materials/`).

## 1. Moonshot output

The subagent's return; only heading levels and line wrapping changed.

### 1.1 Design: "Amnesiac Twin + Rule Ledger"

**Core mechanism.** For a substantial change, a second planner (the *Twin*) designs the same change without access
to the project's rules. A *Reconciler* then compares the two plans and labels each difference. Every label is
recorded against the rule it involves, so over time each rule builds a fitness record.

**Who runs what, and when**

1. **Trigger.** Planning classifies a change as substantial. A dial `p` (starting at about 0.5) decides at random
   whether the Twin runs. Randomizing on purpose matters: the changes that skip the Twin become a control group, so
   the data shows whether Twin runs actually change outcomes.
2. **Pre-registration (cheap, and the unusual part).** Before the main planner sees anything from the Twin, it
   writes 3–5 lines predicting where the Twin's design will differ from its own. This turns "new perspective" into
   something measurable: a difference the planner predicted was never anchored away.
3. **Twin run.** The Twin is one agent call. It gets only:
   - the intent statement
   - the code it will touch
   - a machine list of published compatibility contracts
   - the three hard invariants

   It gets no ADRs, specs, conventions, architecture docs or check output. Its brief is to design what a strong
   engineer new to the project would build, and to name the one structural assumption it is least sure of.
4. **Reconciler.** This agent has the full rule corpus. It compares the main plan and the Twin plan difference by
   difference and gives each one exactly one label:
   - **R (rule-anchored):** the main plan differs because rule X says so. The rule must be cited by ID.
   - **C (context-saved):** the Twin is wrong because it lacked context. The Reconciler states whether that context
     lives in rule X or is *tacit*, meaning written down nowhere. A tacit C is itself a finding: a missing rule or
     doc.
   - **B (better idea):** the Twin's idea is better and no rule blocks it.
   - **S (surprise):** this tag goes on top of any label when the pre-registration did not predict the difference.
5. **Surfacing and decision.** The Reconciler's output becomes one table attached to the normal plan-approval step,
   not a new gate.
   - **B rows:** the planner may adopt them freely, with a note.
   - **R rows:** these become *rule-challenge cards*. Each card offers *keep rule*, *amend rule (spawn a rule-change
     task)* or *one-off exception*, and only the human chooses. No rule text changes inside the planning flow.
   - **C rows:** listed in the table without a card, as the evidence that a rule earned its place.
6. **Learning (append-only ledger).** Each run writes one record: run ID, change kind, every difference with its
   label, rule IDs, S flag, decision, and later the outcome. The outcome is filled in at review or integration: was
   the adopted difference kept or reverted? Records hold rule IDs and one-line paraphrases only; no code excerpts,
   environment values or personal data.
   - **Rule fitness:** each rule accumulates *saves* (C labels) and *costs* (R cards decided against it, or R rows
     whose Twin idea was adopted later).
   - **Sunset candidates:** a rule with zero saves over N appearances and at least one cost goes into a periodic
     human review queue. Nothing is removed automatically.
   - **Tuning `p`:** the dial is adjusted per change kind from the ledger's adoption rate and S rate, like a bandit.
     Kinds where the Twin never surprises decay toward a floor of about 0.1. It never reaches zero, so drift stays
     detectable.

**Cost.** Each run is one extra planning call, one reconciliation call and a few lines of prediction. Human time is
spent only on R cards. The owner's modest expectation ("an occasional idea") holds by default, and the dial makes
that a measured setting rather than a guess.

### 1.2 Assumptions

- Rules can be referenced by stable IDs, and prose rules can be filtered out of the Twin's context mechanically.
- Code embeds fewer rules than the docs do. This is only partly true, so the Twin still inherits some anchoring from
  the code itself.
- Published contracts and the hard invariants can be listed separately from ordinary rules, so withholding the rest
  from the Twin is safe.
- The Reconciler can name a single cause per difference reliably enough. Errors average out in the ledger, and a
  human sees every R card anyway.
- The volume of substantial changes is high enough for per-rule statistics to mean something within months. If it
  is not, the ledger stays anecdotal.
- A Twin plan is never implemented directly; only its differences can enter the main plan, so its blind spots cannot
  reach the code.
- Plan approval already exists, so the table and cards ride on it without adding a step.

### 1.3 Ideas a rule-following team would be least likely to reach

1. **Twin failures prove a rule is worth keeping (the C label).** The rule-blind alternative's *mistakes* are
   evidence too. Each rule gets a fitness record from both directions (saves versus costs) instead of being audited
   only for whether it is followed. Tacit-context saves expose rules that should exist but don't.
2. **Measuring novelty by pre-registration.** The main planner predicts the Twin's differences before seeing them, so
   only unpredicted differences count as a new perspective. This gives a cheap, quantitative way to tell a genuinely
   new view from noise, and it is the metric for widening or narrowing the practice.
3. **Randomized triggering with a control group and a dial that never reaches zero.** The practice is run as an
   ongoing experiment instead of a fixed procedure. That makes the decision to widen or narrow it rest on causal
   data, which is unusual for a team whose habit is that every applicable rule always fires.

## 2. Divergence classification

Each difference between the moonshot design and the Planning design, classified by the proposal's classes: (a)
rule-forced, (b) the moonshot lacked context, (c) the moonshot design is genuinely better. Five divergences fit none of
the three: the moonshot had the context and no rule forced the Planning choice, but its idea is no better for this
proposal's sizing. They are marked "no better" here; that gap is a question for the user.

| # | Moonshot design | Planning design | Class | Raised |
| --- | --- | --- | --- | --- |
| D1 | The Twin also reads the code it will touch | Brief only; no repository read | no better: code embodies the conventions the hypothesis withholds, and the moonshot itself flags that assumption as "only partly true" | no |
| D2 | A random dial `p` triggers the Twin, leaving a control group | Default run at proposal depth, skip with a one-line reason (user decision 3) | (b): the brief did not carry the settled default or the absence of mechanical gates | no |
| D3 | The Planning thread pre-registers predicted differences; unpredicted ones get a surprise tag | No prediction step | no better: an extra writing step in every run for a metric the modest goal does not need | no |
| D4 | A difference the Twin got wrong for want of context that is written nowhere is itself a finding (a missing rule or document) | Lacked-context divergences are counted and dropped | (c): cheap, uses the existing feedback path, and turns the moonshot's failures into Living Spec gaps | yes |
| D5 | A better idea no rule blocks is adopted by the planner with a note; only rule-anchored rows go to the human with keep, amend or exception | Every genuinely better divergence goes to the user with keep the rule, one-off exception or ADR revision candidate | (c): the three choices only make sense when a rule blocks the idea; for an unblocked idea they are empty | yes |
| D6 | A separate Reconciler agent with the full rule corpus labels each difference | The Planning runner, which already holds the rules, compares | no better: one more agent call per run for no new information | no |
| D7 | The outcome (kept or reverted) is filled in later at review or integration | The record closes when Planning folds the answers | no better: a cross-stage follow-up the owner's sizing excludes | no |
| D8 | An append-only ledger gives each rule a fitness record and queues sunset candidates; the dial is tuned like a bandit | One line per run: divergences n, raised m, adopted k | no better: per-rule statistics and tuning are heavy machinery for an occasional idea | no |

No divergence was rule-forced. On this proposal the Planning design was shaped by the user's settled decisions and
sizing rather than by repository rules, so the run tested the classification more than the rule-anchoring hypothesis.

## 3. Run record

The user adopted both raised divergences in the first answer round (historical Git `c91edc6ed86fb5a17c2e9b53e4a4826822261764:docs/proposals/PROP-moonshot-designer/envelopes/answer-01.yaml`): D5 as q1 and D4 as
q2.

divergences 8, raised 2, adopted 2, isolation: brief only
