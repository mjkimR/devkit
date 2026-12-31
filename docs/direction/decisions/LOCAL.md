# Maintaining the devkit decision ledger

Start with current contracts and relevant Intent. Under `ADR-intent-sources`, keep recurring human
trade-offs in Intent. Record lasting technical rationale missing elsewhere and changes to prior
decisions in the ledger. Proposal decisions under
`docs/work/proposals/PROP-<slug>/decisions/PADR-<slug>.md` enter the ledger at handoff.

Under `ADR-decision-ledger`, preserve the meaning of each accepted decision. To change, invalidate
or reverse one, write a new ADR naming the earlier ADR in `supersedes`.

- For a partial replacement, keep the earlier ADR `accepted` and add a “Superseded in part by” line.
- For a full replacement, mark it `superseded` and set `superseded_by`.

You can repair wording, formatting, stale names and references or metadata in place.
When consolidating related records, follow the `adr-consolidation` playbook and keep their IDs in
`aliases`.
