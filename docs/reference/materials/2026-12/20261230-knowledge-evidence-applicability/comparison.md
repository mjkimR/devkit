# Desk comparison of prompts and examples

At `47c64342e89fdc02a6b709b824e80bf5a69bb100`, the Knowledge template asks how to check a method's
result. The writing instruction checks passages, conditions and limits. The usage instruction separates
observation, prediction and project authority. The distribution test verifies wording and a correction
of version-specific units. None asks for the alternative relevant to a recommendation. See the source
locations in historical Git `6609e864187a15dd97fc262f7c15927455416863:docs/work/proposals/PROP-knowledge-evidence-applicability/envelopes/scout-01.yaml`.

I tried recurring labels for comparison, outcome, limits and fit alongside prose asking what was
actually compared, what changed and which change matters here. The following are hypothetical cases
from `SPEC-knowledge-evidence-applicability`. No reader trial or experiment was run.

| Input | Named prompts | Worked prose |
| --- | --- | --- |
| Clause and defect claim | Comparison absent. Outcome unknown. A shared limit could cast doubt on the clause itself. | The clause requires the check. Its text gives no defect counts with and without the check. |
| Precision and recall | Same labeled set. Precision up 10 percentage points. Recall down 25 points. Review time unknown. | Precision rose from 80% to 90% while recall fell from 95% to 70%. More relevant cases were missed. Nobody timed the review. |
| Contrary precision trial | Separate comparison per trial. Reversal unresolved. | A second trial showed lower precision. Give each trial its conditions and evidence. Hold a conflicting edit for resolution. |
| Parallel benchmark | Multiple agents versus one. Faster completion. Fit unknown. | Speed on independent tasks leaves decision loss and duplicated context on a long assignment unknown. Comparing fewer large assignments with more small ones keeps delegation fixed. |

Labels make an omitted comparison easy to spot but do not ensure the correct baseline. The same
questions in prose let a clause stand alone. Keep one short cue and a worked example, explicitly
asking which alternatives are available. Keep shared evidence only where each limit still applies.
The reuse-only alternative is assessed in `20261230-knowledge-evidence-applicability-moonshot.md`.

## Scope checked

The documents area and both workflow modes point to `global/intent/docs-knowledge` Priority.
`global/intent/documents-in-development` leaves wording open and favors one maintained source.
`ADR-knowledge-evidence-scope` §4 covers both origins. Search wording and the choice to run a trial
are outside these prompts. `CAP-HARN-agent-guidance#curation-trigger` and
`CAP-DIST-essential-bundle#knowledge-entry` keep their existing triggers.
The location of the prediction in a task response lets readers apply a finding to different objectives
without changing the entry.
