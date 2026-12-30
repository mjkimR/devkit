---
id: MAT-handoff-observations
title: "Planning handoffs and observed Development reads"
summary: "Seven paired histories and one raw delivery trace distinguish shared evidence, truncation recovery and repeated retrieval."
created_at: 2026-12-30
---

# [MAT-handoff-observations] Planning handoffs and observed Development reads

## Paired histories

The audit through `338aa84fb` paired Planning and Development workers with handoff and specification commits.
The histories cover December 22–23 and 30, 2026. Only the last unit used the newer discovery instructions.
See `measurements/handoff.csv` for the seven revision pairs.
The proposal supplied the specification and the blueprint survived identity edits in all seven.
Development filled plan and task skeletons. All 42 distinct acceptance IDs counted per unit appeared in task files.
An ID match alone cannot establish implementation coverage.
All seven checked the active specification list. Six older workflows required discovery checks.
The 89 startup command records through specification included eight ranked searches.

## Delivery comparison

For each reader match source lines of at least 32 trimmed UTF-8 bytes unique in the historical snapshot.
Count once per command and measure later repetitions with o200k_base including the newline.
Sum the startup rows of `measurements/tokens.csv` separately from raw-start and whole-phase rows.
Stored commands yielded 11,325 repeated tokens out of 60,758 matched tokens.
For the one raw trace the stored estimate was 1,133/13,496 versus 184/13,343 delivered.
Result 2 contained the full spec and blueprint lines 1–78 and 169–261.
Results 5 and 6 supplied lines 72–141 and 137–176. Other checks shared those calls.

## Replay against the trace

At `5879ca31e`, `measurements/replay.csv` preserves three separate groups.
Raw covers 15 returned blocks. Stored includes the same unit among seven. Child covers 35 implementation histories.
Keep every distinct matched line by its first step and charge all replacement labels.
Contiguous pointers saved 160 tokens on the raw trace. A four-response window saved 166.
Retained source references saved 147. The window reduced 78,798 total tool-output tokens to 78,632.
No calls disappeared. A later diagnostic filled only lines 79–141 and 142–168 in the same calls.
It saved 205 tokens while preserving other output. It requires knowing the actual gap.

| Isolated reading | Tokens | Reads | Seconds to first test outline |
|---|---:|---:|---:|
| Original ranges | 7,159 | 3 | 13.07 |
| Fill only the gap | 6,954 | 2 | 10.84 |
| Whole pair | 6,944 | 1 | 6.94 |

All three readers covered the checked exceptions. Each variant had one observation.
The whole pair would add 4,800 characters to the original mixed response and risk another cut.
The isolated times cannot estimate time to first product edit. Raw histories remain private.
