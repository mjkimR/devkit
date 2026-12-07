---
id: SPEC-moonshot-isolation-criterion
title: Moonshot native isolation criterion and follow-ups
summary: Define the Claude Code native isolation criterion for the moonshot subagent from the live probe, keep the row native, repair the promoted ADR's draft citations and list moonshot in the devkit-docs README and install guide.
status: in-progress
created: 2026-12-07
related_capabilities: [CAP-DIST-agent-projections]
related_usecases: []
workflow: sdd-spec-feature
---

# [SPEC-moonshot-isolation-criterion] Moonshot native isolation criterion and follow-ups

## 1. Problem Statement & Motivation

`SPEC-moonshot-designer` landed the `moonshot` subagent with its `claude-code` row of `CAP-DIST-agent-projections`
marked `native`, on documented behavior only: the capability says no live run has confirmed which sources reach the
child and that the row becomes `emulated` if any repository-derived source remains. A live probe of the landed
subagent has since run. The child held only `WebSearch`, `WebFetch` and the hand-back tool, and no `CLAUDE.md`,
`AGENTS.md`, memory, skill listing, agent-type list, MCP instructions, devkit document ID or devkit command. It did hold
Claude Code's appended environment block: a git status snapshot with the branch and recent commit subjects, the
working directory, the platform, the date and the model id. Claude Code documents no per-subagent setting that
removes that block.

Under the old wording the recent commit subjects would count as a repository-derived source and turn the row
`emulated`. The user decided to keep the row `native` and to redefine what `native` withholds, accepting the
environment block as residue. Three follow-ups of the same spec close with it: the open feedback about the missing
live check, the promoted ADR's citations of rule drafts that have since landed as rule IDs, and the
`devkit-docs` README and install guide, which list the docs bundle's subagents without `moonshot`.

## 2. User Stories

- **US-1**: As a Host deciding whether a moonshot run on Claude Code is brief-only, I want the capability to state
  what `native` withholds and what residue it accepts, so that I can judge a later probe against a fixed criterion.
- **US-2**: As a reader of `ADR-brief-only-moonshot-subagent`, I want its restatement trace to cite the landed rule
  IDs, so that `devkit docs refs` connects the decision to its rules.
- **US-3**: As an installer reading the `devkit-docs` README or the bundle recommendations, I want `moonshot` listed
  with the other docs-bundle subagents, so that I know what the bundle projects.

## 3. Non-Goals

1. **Scope Excluded**: The `codex` and `antigravity` rows of the moonshot host table, the moonshot contract's host
   settings and body, and its projection test stay unchanged; the contract states no isolation criterion.
2. **Scope Excluded**: No project or user setting changes; `includeGitInstructions: false` and
   `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS` are not adopted (the user rejected removing the git snapshot session-wide).
3. **Scope Excluded**: The decision of `ADR-brief-only-moonshot-subagent` stays unchanged; only its citations are
   repaired.
4. **Scope Excluded**: The `spec-sync` tooling gap of `FB-promoted-adr-keeps-draft-citations-after-landing` stays
   open; this spec repairs one instance by hand.
5. **Scope Excluded**: No new live probe runs in this spec; the Host's probe of the landed subagent is the evidence.

## 4. Acceptance Criteria & Behavioral Contracts

### [AC-01] The capability states the native criterion and its confirmation

- **Given** the Moonshot Subagent section of `CAP-DIST-agent-projections` after this change
- **When** a reader reads the paragraph under the moonshot host table
- **Then** the `claude-code` row still reads `native`, and the paragraph names the five withheld classes (repository
  instruction files, memory, repository documents, skills and MCP instructions, file and shell tools), names Claude
  Code's appended environment block as accepted residue no per-subagent setting removes, states that a live probe
  confirmed the criterion, and states that a later probe finding repository instructions, documents, memory or file
  tools turns the row `emulated`
- **And** `rg -c "No live run" docs/capabilities/distribution/CAP-DIST-agent-projections.md` exits `1` with no count.

### [AC-02] The probe evidence is retained as a material

- **Given** the materials directory of `SPEC-moonshot-designer`
- **When** `uv run devkit rules check docs/materials/2026-12/20261207-moonshot-designer` runs
- **Then** it exits `0`, and a material `MAT-moonshot-live-isolation-probe` there records the tools, the absent and
  present sources the probe reported, and the official documentation pages on the git snapshot, `omitClaudeMd` and
  auto memory, and `CAP-DIST-agent-projections` cites it.

### [AC-03] The live-check feedback is resolved

- **Given** `FB-moonshot-live-isolation-check-not-run`
- **When** this spec completes
- **Then** its frontmatter reads `status: resolved` and it ends with one Disposition line naming
  `SPEC-moonshot-isolation-criterion`, the outcome (row kept `native` under the redefined criterion) and the
  verification evidence.

### [AC-04] The ADR cites landed rule IDs

- **Given** `ADR-brief-only-moonshot-subagent`
- **When** `rg -n "\*\* drafts?\b" docs/decisions/2026-12/20261207-brief-only-moonshot-subagent.md` runs
- **Then** it exits `1`, every former draft citation reads `<CAP ID>#<slug>` for a rule that
  `uv run devkit docs show` resolves, and `git diff 940b182d5` on the ADR changes no line outside the citations
- **And** `FB-promoted-adr-keeps-draft-citations-after-landing` stays `status: open`.

### [AC-05] moonshot is listed with the docs-bundle subagents

- **Given** `packages/devkit-docs/README.md` and `guides/install/bundle-recommendations.md`
- **When** a reader looks for the docs bundle's subagents
- **Then** each file names `moonshot` in the same sentence or table entry that names `role-worker`, `scout`,
  `reviewer` and `implementer`, with one added phrase each.

### [AC-06] Repository checks pass

- **Given** the final head of this spec
- **When** `uv run devkit rules check --ci --base 940b182d5` and `uv run devkit sync --check` run
- **Then** both exit `0`.

## 5. Source feedback

- `FB-moonshot-live-isolation-check-not-run`: resolved by this spec (AC-01, AC-02, AC-03).
- `FB-promoted-adr-keeps-draft-citations-after-landing`: one instance repaired by hand (AC-04); the feedback stays
  open for its `spec-sync` target.

## 6. Assumptions

- The moonshot contract's YAML comment ("omitClaudeMd keeps CLAUDE.md and AGENTS.md out: the child sees its prompt
  and the web") states the host settings, not the isolation criterion, so the contract is left unchanged and no sync
  runs.
- The ADR does not attribute the absence of memory to `omitClaudeMd`, so no such correction applies; its Consequences
  bullet that memory "may still reach" the subagent states the uncertainty at decision time and is not a citation.
- The material goes beside `MAT-moonshot-isolation-evidence` in the `SPEC-moonshot-designer` materials directory, as
  the evidence it completes, instead of a new directory for this spec.
