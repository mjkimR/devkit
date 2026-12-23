---
id: ADR-blockers-overlay
title: Typed blockers overlay for the area rollup
summary: For an area's blockers, we add a typed devkit.docs.blockers group called only by devkit docs area --blockers, with a devkit-spec provider on the active-work branch pass, to keep devkit-docs workflow-neutral and show/list unchanged, accepting a third group.
proposal: SPEC-area-blockers-overlay
status: accepted
created_at: 2026-12-09
---

# [ADR-blockers-overlay] Typed blockers overlay for the area rollup

Superseded in part by `ADR-paired-development-installation`: the distribution registering the blockers provider only.

Superseded in part by `ADR-cli-leaf-pruning`: the clauses that only `devkit docs area` given `--blockers` calls the blocker providers and computes blockers; only the `blockers` option of `AreaRollupUseCase` does.

## 1. Context & Problem Statement

`devkit docs area` (`ADR-area-rollup`) rolls up one capability area, with active work as an opt-in layer. What holds
an area's documents up (a question waiting for the user, an unresolved problem, a prerequisite not landed, feedback
filed as blocking) is delivery state that devkit-spec and devkit-agt own, recorded in envelopes on branch tips and in
unit frontmatter. devkit-docs must not import devkit-spec and reads no work status or branch itself
(`ARCH-05-2-components`, `CAP-DOCS-document-lookup#no-overlay-without-a-provider`). At the Planning head an index-only
reading finds no blocker in any area, while the active-work branch pass already reaches the units whose envelopes
hold two pending questions.

## 2. Decision Drivers

- devkit-docs stays workflow-neutral: no devkit-spec import, no branch read.
- `devkit docs show` and `devkit docs list` output stays unchanged.
- The source can see pending questions and unresolved problems, which live only on branch tips.
- One owner for the unit-to-document mapping and the discovery bound.
- Typed, validated provider results (`ADR-active-work-overlay`).

## 3. Considered Options

- **A. A typed `devkit.docs.blockers` group called only by `area --blockers`, with a devkit-spec provider on the
  active-work branch pass** (selected): a third group and its architecture text, no change to `show` or `list`.
- **B. A `blocker` kind on active-work items**: no new group, but changes `show` and `list --active-work` output and
  filter semantics.
- **C. A text field through `devkit.docs.status_overlay`**: untyped and paid on every `list` call; the option
  `ADR-active-work-overlay` rejected for work.
- **D. An index-only provider**: no branch reads, but reports nothing at the Planning head and cannot see questions
  or problems.
- **E. Keep blockers out of devkit-docs**: no change; agents keep reading envelopes and dependency lists by hand.

## 4. Decision Outcome

Chosen option A, because it meets the source driver that D cannot, keeps `show` and `list` unchanged unlike B, stays
typed unlike C, and reuses the active-work discovery and path mapping as the single owner.

- devkit-docs calls every `devkit.docs.blockers` provider only when `devkit docs area` is given `--blockers`. →
  `CAP-DOCS-document-lookup#blocker-providers` (MUST)
- Without the flag the rollup calls no blocker provider and shows `blockers=-`. →
  `CAP-DOCS-document-lookup#area-blockers` (MUST)
- A blocker attaches to a document only on an exact indexed path, and with no provider the layer is empty without a
  notice. → `CAP-DOCS-document-lookup#blocker-matching` and
  `CAP-DOCS-document-lookup#no-blockers-without-a-provider` (MUST)
- Computing blockers writes nothing, fetches nothing and moves no Git ref, and only `area --blockers` computes them.
  → `CAP-DOCS-document-lookup#blockers-are-read-only` (MUST)
- devkit-spec's provider reads the units and sources the active-work provider reads, within its bound, and attaches
  each unit blocker to that work's active-work paths. →
  `CAP-DLV-proposal-planning#blocker-sources` (MUST)
- The provider reports what holds a unit by the envelope hold rule (pending questions, unresolved problems,
  malformed worker envelopes), `depends_on` targets that are not completed SPECs in the checkout, and open `critical`
  or `blocked` feedback of the checkout whose target names an indexed document. →
  `CAP-DLV-proposal-planning#pending-questions-as-blockers`, `CAP-DLV-proposal-planning#held-units-as-blockers`,
  `CAP-DLV-proposal-planning#unfinished-dependencies` and `CAP-DLV-proposal-planning#blocking-feedback` (MUST)
- `devkit.docs.blockers` joins the public entry-point groups, with its provider in `devkit_spec.features.scope`. →
  `ARCH-05-2-components` Entry-point groups

## 5. Consequences

- Positive: an agent reads an area's blockers in one command; `show`, `list` and the default `area` lines other than
  `blockers=-` are unchanged; the group keeps devkit-docs workflow-neutral.
- Negative: a third `devkit.docs.*` group to name in the architecture text; the provider repeats the branch pass
  when `--active-work` and `--blockers` are combined.
- Risks: blockers inherit the active-work path mapping (`CAP-DLV-proposal-planning#active-proposals`).
- Follow-up: if another command needs blockers, a new decision extends the consumers; if both layers are routinely
  combined and the repeated pass exceeds its bound, share one discovery result between the providers.

## 6. Confirmation

Tests of the devkit-docs loader and `area --blockers` with fake providers, the devkit-spec provider on a fixture
repository, `devkit rules check` and the architecture checks, restating the IDs in Decision Outcome.
