---
id: FB-adaptive-research-suggestion-substring
title: Research entry test flags unrelated conversational wording
scope: repo
kind: friction
category: other
target: packages/devkit-adaptive/tests/integration/bundles/test_adaptive_dev.py
origin: agent
severity: workaround
recurring: false
status: resolved
created_at: 2026-12-22
---

# [FB-adaptive-research-suggestion-substring] Research entry test flags unrelated conversational wording

## 1. Friction

A substring assertion covers unrelated prose in the adaptive entry.
The check protects the separation of adaptive tasks from research invocation.
It also rejected a sentence about treating informal suggestions as notes.
Using "informal ideas" preserved the intended meaning.
Scope the check to recommending a research entry and include a neutral input example.

## Evidence

`just test adaptive` failed in `test_no_file_names_or_suggests_the_research_entry` on the
substring `suggest` in `suggestions`. The same test passed after the wording change.

## Disposition

Resolved by `SPEC-close-sweep-follow-ups`. The test forbids a paragraph or list item that proposes a
research run and proves with two neutral examples that other uses of the words pass.
