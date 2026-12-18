# Deployed guidance walkthrough

Source `adc51ccce2c36be38c5ab523318615b90c54b3ba`. The bundle integration test installed
`adaptive-dev:core` in the Codex and Claude Code projections. All 68 bundle tests passed.
I followed the projected `/adaptive-dev` entry at steps 3 and 8 in the Codex fixture
(`test_kernel_selection_deploys_0/.agents/skills/adaptive-dev/SKILL.md`).
Its evidence reference matched source blob `6f4e600ab341d52b4fcea79ec8b38676284c2453` byte for byte.
At d2e315909 the representative check already rejected wrong answers and noise.
The deployed comparison now also covers displaced costs and the eligible incumbent on a tie.

This was a manual walkthrough of the installed instructions with local probes.
No autonomous model evaluation, real upstream investigation or user project change took place.
The fixture, upstream regression, timing inputs for E3 and E3b and resource limits are synthetic.
The commands and measured results below ran in the worktree on macOS 15.7 arm64 with Python 3.9.13.

## E1 and E2

The supplied profile put the bottleneck in traversal. A hypothetical child exception in upstream
test v1 predicted that pruning `skip` would lose `skip/child/restore/nested`.
I treated upstream access and reuse permission as unavailable, sent no private terms, excluded reuse
and compared independent local methods. The fixture models that exception by directory name.
The target was lower whole-command time with the full expected set.

All writes stayed under the worktree's ignored `.devkit/transient/trials/`.
There, `python3 compare.py` built two trees, each with a root hit, a root miss, 1,200 excluded hits
and a restored nested hit. It ran `python3 search.py METHOD main` in fresh processes.
The same script with the candidate disabled (`base`) read every file before filtering.
The `first` method traversed the same directories but opened only eligible files.

| Method | Observed matches before timing | Four alternating pairs, elapsed ms including setup |
| --- | --- | --- |
| base | root, skip/child/restore/nested | 33.5, 35.6, 33.9, 36.6 |
| prune | root | rejected at the correctness check |
| first | root, skip/child/restore/nested | 17.0, 20.1, 16.9, 18.4 |

Only this fixture showed the measured difference. The reserved tree moved the child to `other`.
The command `python3 search.py first hold` printed `first root skip/other/restore/nested` (19.7 ms).

## E3 and E3b

I stopped a paper comparison after two overlapping pairs (17/18 and 19/18 ms).
An index that took 12 ms to build and 9 ms to query also failed to establish a gain.
I kept the verified method without claiming improvement and used the separate tree to check correctness.
For the selection exercise, against 34 ms, the first result took 18 ms and the second took 25 ms.
I selected first both there and with an 18 ms tie, keeping the same script
(SHA-256 `5bda03a7bbe4793cdd788c7e7e0eb444a1a7839057a6a589a55b853b9040779e`).
I reran the exact instruction `python3 search.py first hold` and observed the same first-method output.
These are scratch fixture commands, available only for this worktree's lifetime.

## E4–E6

- E4. A fresh Python process read a synthetic current-facts extract with the owner, source digest,
  Python version, failed case, retry condition and expected command output. It checked source and
  environment, skipped unchanged pruning and replayed the method that examines child rules.
  It printed `first root skip/child/restore/nested`. The worktree was clean with no user edits.
  This exercised recovery from facts without a transcript. It did not test the context parser.
- E5. With a synthetic 10 ms ceiling and no remaining runs, I retained first, reported the 19.7 ms
  reserved run and the 9.7 ms gap. A further comparison needs an authorized run with a distinct method.
  If the target environment is inaccessible, its usage remains unverified until access returns.
- E6. I replaced Serach with Search in the fixture label using `sed` and verified it directly with
  `grep -x Search`, which printed Search and exited 0. No experiment or research intervened.
