---
id: FB-wave-replay-script-shipped-inline
title: spec-orchestrate's recovery reference ships an inline Python wave-replay script importing internal modules
scope: repo
kind: suggestion
category: missing-capability
target: packages/devkit-spec/src/devkit_spec/bundles/spec/bundle/skills/spec-orchestrate/references/recovery.md
origin: agent
severity: noise
recurring: false
status: dismissed
created_at: 2026-12-11
---

# [FB-wave-replay-script-shipped-inline] spec-orchestrate's recovery reference ships an inline Python wave-replay script importing internal modules

## 2. Suggestion / Change Request (suggestion, change-request)

- **Current Procedure**: recovery.md instructs the Host to pipe a ~60-line Python script into the interpreter that runs devkit; the script imports devkit_spec.features.entrypoints.repositories.bundle and devkit_spec.base.errors, and test_wave_recovery.py runs the shipped script.
- **Proposed Procedure**: Expose the replay as a CLI subcommand (for example `devkit spec wave replay --unit <dir>`) and make recovery.md call it.
- **Expected Benefit**: No internal-module imports in bundle text, no interpreter selection step, smaller reference; the replay gets ordinary CLI error handling.
- **Cost & Risk**: New command surface to maintain; test_wave_recovery.py moves to the command.
- **Attempted**: Hypothesis.

## Diagnostic Details

- **Reproduction**: Read recovery.md step 2 and its script.
- **Expected / Actual**: Expected a command; actual an inline script coupled to internal module paths.
- **Versions**: revision 6c0ba69e7 (main).
- **Conditions**: In-repository spec/catalog bundle sources at the revision; observed by an independent skill-polish critique.
- **Workarounds Attempted**: Not attempted.
- **Related Assets**: skills/spec-orchestrate/references/recovery.md; packages/devkit-spec/tests/integration/features/worker/test_wave_recovery.py. Related, different symptom: FB-wave-replay-traceback-on-corrupt-history (resolved).

## Evidence

```text
recovery.md:15: "Run this read-only script on stdin as `<python> - "$tasks"`, where `<python>` is the interpreter that runs `devkit` and imports `devkit_spec`"
recovery.md:23: from devkit_spec.base.errors import WaveGraphInvalidError
recovery.md:24: from devkit_spec.features.entrypoints.repositories.bundle import parse_wave_handoffs, task_prose
```
- **Decision (user)**: deferred; the item stays `open` as the Backlog follow-up. A new CLI surface is not justified now, and `test_wave_recovery.py` runs the shipped script, so script breakage fails a test. Restart when the script breaks without that test catching it or the replay needs a CLI for another reason.

## Disposition

- **Disposition**: Dismissed (user decision), replacing the deferral that nothing rechecks: `test_wave_recovery.py` runs the shipped script and catches its breakage. Record a new item when the script breaks without that test catching it or a second consumer of wave replay appears.
