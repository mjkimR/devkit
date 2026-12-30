---
id: KN-delivery-truncation
type: method
title: Check delivery before counting redundant reads
summary: A command history can overstate repeated input when tool responses were truncated.
when:
- Estimating recoverable input tokens from repeated source ranges or large command outputs.
terms:
- context clipping
- duplicate reads
- truncation recovery
- session logs
---

# [KN-delivery-truncation] Check delivery before counting redundant reads

Match original ranges against the actual returned blocks for the same reader and revision.
Check whether a later read fills a gap before counting the overlap.
When only stored command output survives, keep the estimate separate from delivered model input.

One handoff showed 1,133 repeated tokens in stored matches and 184 in returned matches.
The first response delivered both ends of a blueprint. Later reads supplied its missing middle.
In a separate sample, 14 of 16 full-file repeats followed outputs of at least 10,000 tokens.
The size is a signal to inspect delivery. It establishes no fixed truncation threshold.

Evidence: `MAT-handoff-observations` | Delivery comparison | 338aa84fb | 2026-12-30 | One paired raw and stored trace
Evidence: `MAT-residual-output` | Repeat signals | d118cace4 | 2026-12-30 | Stored commands only for the 28 workers
