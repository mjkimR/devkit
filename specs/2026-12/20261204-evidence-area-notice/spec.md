---
id: SPEC-evidence-area-notice
title: Notice when devkit docs evidence --area matches no capability
summary: 'devkit docs evidence --area reports zero rules silently when its text matches no capability area; add a notice naming the existing area values (Source feedback: FB-evidence-area-filter-no-match-silent).'
status: in-progress
created: 2026-12-04
related_capabilities: [CAP-DOCS-contract-evidence]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-evidence-area-notice] Notice when devkit docs evidence --area matches no capability

## 1. Problem Statement & Motivation

`devkit docs evidence --area <text>` keeps the capabilities whose frontmatter `area` contains the text
(`CAP-DOCS-contract-evidence` section 3.3 rule 4). Agents often pass a capability ID area prefix such as `WT` or
`CMP`, which matches no frontmatter `area`. The command then prints `[EVIDENCE_SUMMARY: rules=0 ...]` with no notice,
which reads like an area without rules. The agent cannot tell a typo or a prefix from an empty area without a
second lookup.

## 2. Source feedback

- `FB-evidence-area-filter-no-match-silent`: the whole feedback, with its first suggestion (a notice with a stable
  code naming the existing area values). Its alternative suggestion, matching the capability ID area prefix, was
  rejected by the user.

## 3. User Stories

- **US-1**: As an agent reporting rule evidence per area, I want `devkit docs evidence --area` to tell me when its
  text matches no capability and which area values exist, so that I can rerun with a correct value instead of
  reading `rules=0` as an empty area.

## 4. Non-Goals

1. **Scope Excluded**: matching the capability ID area prefix (`CAP-<AREA>-`) or changing the case-insensitive
   substring match of `--area` in any other way.
2. **Scope Excluded**: a no-match notice for `devkit docs list --area`, whose filter combines with kind, status,
   file and `--where` filters; it keeps its current behavior.
3. **Scope Excluded**: an error or a nonzero exit for an unmatched `--area`; an empty selection stays a produced
   report.

## 5. Acceptance Criteria & Behavioral Contracts

The fixture project has capability CAP-A-x (area `alpha`, rules `first` and `second`) and CAP-B-y (area `beta`,
rule `only`).

### [AC-01] An unmatched area reports a notice naming the existing areas

- **Given** the fixture project
- **When** an agent runs `devkit docs evidence --area WT`
- **Then** stdout is exactly the `[EVIDENCE_SUMMARY: rules=0 ...]` and `[PAGE: total=0 ...]` lines, stderr holds
  one `[NOTICE]` block with code `EVIDENCE_AREA_NO_MATCH` whose text names `--area WT` and the areas `alpha, beta`,
  and the exit code is `0`

### [AC-02] The notice is data in JSON and never changes the exit

- **Given** the fixture project
- **When** an agent runs `devkit docs evidence --area WT --format json --strict`
- **Then** the exit code is `0`, `summary.rules` is `0`, and `notices` holds exactly one object with `code`
  `EVIDENCE_AREA_NO_MATCH` and `level` `NOTICE`

### [AC-03] Matching semantics are unchanged

- **Given** the fixture project
- **When** an agent runs `devkit docs evidence --area BET` and then `devkit docs evidence --area CAP-A`
- **Then** the first run reports rule CAP-B-y#only with no `EVIDENCE_AREA_NO_MATCH` notice, and the second
  reports `rules=0` with the `EVIDENCE_AREA_NO_MATCH` notice, because a capability ID prefix is not matched

### [AC-04] The notice names the areas of the selection

- **Given** the fixture project
- **When** an agent runs `devkit docs evidence CAP-A-x --area beta --format json`
- **Then** the exit code is `0`, `summary.rules` is `0`, and the `EVIDENCE_AREA_NO_MATCH` notice names `alpha` and
  not `beta`

## 6. Assumptions

- The notice level is `NOTICE`, as for `DOCS_LIST_STATUS_UNKNOWN`. `ARCH-08-1-agent-output` section 6 states that
  `--strict` counts warnings only and notices never change the exit code, so the exit stays `0` under `--strict`.
- "The existing area values" are the distinct non-empty `area` values of the capabilities whose rules the `ID`
  arguments (or, without `ID`, every current capability) select before `--area` applies, sorted. A capability with
  no rule ID adds no rule to the selection and so no area.
- `--uncovered` applies after `--area`; an `--area` that matches but whose rules are all covered emits no notice.
- `devkit docs show` takes no `--area`; `devkit docs list --area` uses the same substring match, which this change
  keeps, so the two filters stay consistent in what they match.
