---
title: "Choose between essential and catalog"
summary: "Read when deciding whether an asset belongs in the shared or frequently used set or should stay optional in the catalog."
---

# Choose between essential and catalog

Subject: bundle-placement
Owning area: distribution
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose `devkit-essential` for shared assets and personal staples, and `devkit-catalog` for assets whose place in that set is uncertain.

## Situation

A maintainer decides where to ship a reusable agent asset for this personal project.

## Priority

Use `devkit-essential` for assets shared across workflows or used often enough
that the owner wants them routinely installed. When that need is unclear,
favor `devkit-catalog`. No cost bound stated.

## Left open

No frequency threshold was set. Package placement leaves preset selection and
activation subject to the existing bundle contracts.

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring every essential asset to serve several workflows would exclude
tools the owner wants for frequent personal use.

## Examples

- Shared subagents support several skills from `devkit-essential`
  (`CAP-DIST-essential-bundle#subagents-preset`, `CAP-DIST-content-packages` §5).
- An occasionally useful skill can stay in the catalog while its role is unclear.
  Even a skill shipped in `devkit-essential` can require explicit selection,
  as `essential:skills` does (`CAP-DIST-essential-bundle#skills-preset`).
