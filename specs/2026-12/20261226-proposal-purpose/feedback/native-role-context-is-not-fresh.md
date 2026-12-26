---
id: FB-native-role-context-is-not-fresh
title: A native Claude Code role can start with copied coordinator messages
scope: repo
kind: friction
category: isolation
target: packages/devkit-development/src/devkit_spec/bundles/development/bundle/skills/spec-delegate/SKILL.md
origin: agent
severity: blocked
recurring: false
status: resolved
created_at: 2026-12-26
---

# [FB-native-role-context-is-not-fresh] A native Claude Code role can start with copied coordinator messages

## 1. Friction

- **What happened**: The replay of AC-06 in `SPEC-proposal-purpose` needed a `challenger` that did not know the expected
  finding. The host copied user messages from the coordinator session into the role's context, and they came close to
  stating it. The `code-reviewer` reported the same kind of copy.
- **Why it matters**: `spec-delegate` step 1 treats a `native` spawn as an isolated fresh context. A blind check built on
  that is not blind, and only the role's own disclosure shows it.
  The later `reconcile-reviewer` of the same Unit disclosed the copy too.
- **Workaround**: The payload asked the role to list every other input that informed it. For the blind check, the Host
  started a separate process with an exported tree and read-only tools; that reader disclosed no such messages.
- **Proposed**: Have `spec-delegate` say that a native spawn may carry coordinator messages, ask for that disclosure when
  a check must be blind, and name a separate session as the route for one.

## 2. Disposition

Resolved by `SPEC-decision-context`. `spec-delegate` step 1 says that a fresh context can still hold copied messages and
links "Brief an agent" in `context/settled-decisions.md`, which has the caller ask for every other input, call a check blind
only if none bears on the result and names a separate session as the way without the copy.

- **Evidence**: `packages/devkit-development/tests/integration/bundles/test_settled_decisions_guidance.py` pins both texts.
  In the reader check of that spec the role listed its copied coordinator messages when asked, and the check was not
  called blind.
- **Remaining**: the host still copies messages. That lies outside this repository.
