---
sources:
  CAP-DLV-pilot-debrief: fad344645f67fd6e08699bab7c56f1669807cefa
  UC-debrief-an-agent-session: db59c3aeb82081c0367ecd78f3da360949a54d29
title: Debrief an agent session
---

# Debrief an agent session

<!-- handbook:provenance -->
> Snapshot of devkit `v0.4.0` at source commit `dcbf48eec3e8`, generated 2026-12-30. The Living Spec under `docs/` prevails on any conflict; this page is not updated between refreshes.
<!-- /handbook:provenance -->

[Handbook](../README.md)

If your agent keeps asking the same question or quietly works around a failing tool, use `/pilot-debrief` to
trace the cause within this session. Select the catalog bundle with `uv run devkit add pilot-debrief`.
You can request a debrief even if you did not start an observation log.

## Capture moments as you work

For a long session, use `/pilot-debrief start` with up to three areas of focus. Start a message with `!pd` to flag
a specific moment. The agent reports where it keeps short observations. It uses
`.devkit/transient/pilot-debrief/<run>/observations.md` only if Git ignores the path and does not track it.
Otherwise the observations stay in the conversation.

## Choose what to do

Run `/pilot-debrief` to stop observation. The agent compares the visible conversation, any observations, the
working-tree diff and verification results. It checks adherence to instructions, workarounds and blockers,
your corrections and unnecessary round trips. The report names any gaps caused by conversation compaction.
The agent never opens host transcripts.

Review the groups of incidents with a common cause. Select feedback to record, dismiss a group with a reason,
or request a proposed fix separately. On an SDD project with `spec-feedback` available, that skill records the
selected feedback. Otherwise it stays in the report unless you name a destination. The observation log stays
in place until you remove it.

## Sources

- [UC-debrief-an-agent-session](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/usecases/delivery/UC-debrief-an-agent-session.md)
- [CAP-DLV-pilot-debrief](https://github.com/mjkimR/devkit/blob/v0.4.0/docs/behavior/capabilities/delivery/CAP-DLV-pilot-debrief.md)
