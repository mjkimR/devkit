---
id: FB-discovery-scratch-in-deep-research-namespace
title: The discovery skill keeps scratch in the deep-research skill's transient directory
scope: repo
kind: change-request
category: other
target: packages/devkit-catalog/src/devkit_catalog/deep_research/bundle/skills/discovery/SKILL.md
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-11
---

# [FB-discovery-scratch-in-deep-research-namespace] The discovery skill keeps scratch in the deep-research skill's transient directory

Nature: a skill writes runtime scratch into a sibling skill's namespace.

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: discovery keeps scratch under `.devkit/transient/deep-research/`, the directory the sibling deep-research skill allocates its runs in; CAP-DLV-idea-discovery states the same path.
- **Proposed Procedure**: Give discovery its own directory (for example `.devkit/transient/discovery/`) and update CAP-DLV-idea-discovery and the orchestration reference.
- **Expected Benefit**: Run directories of the two skills no longer share a namespace, so cleanup or inspection of one cannot touch the other.
- **Cost & Risk**: Changes a runtime path and a capability rule; existing scratch under the old path is orphaned (transient, low cost).
- **Attempted**: Hypothesis.

## Diagnostic Details

- **Reproduction**: Read discovery SKILL.md line 18 and CAP-DLV-idea-discovery line 73.
- **Expected / Actual**: Expected per-skill scratch; actual a shared directory.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: skills/discovery/SKILL.md; skills/discovery/references/orchestration.md; skills/deep-research/references/workspace.md; CAP-DLV-idea-discovery; CAP-DLV-deep-research.

## Evidence

```text
discovery/SKILL.md:18: "Keep scratch under `.devkit/transient/deep-research/`; ..."
CAP-DLV-idea-discovery.md:73: "under `.devkit/transient/deep-research/` and verify ignored/untracked paths ..."
deep-research/references/workspace.md: research_run="$(mktemp -d .devkit/transient/deep-research/run-XXXXXX)"
```
- **Disposition**: dismissed (user): runs are already separated by name; reopen on a cross-skill cleanup incident.
