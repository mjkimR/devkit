---
title: "Keep devkit-dist usable on its own"
summary: "Read when deciding whether distributing agent assets should require another devkit application or a development workflow."
---

# Keep devkit-dist usable on its own

Subject: standalone-distribution
Owning area: distribution
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner chose standalone operation as a goal for `devkit-dist`. `ADR-package-ownership-and-release-version` §4 defines the distribution and harness boundary.

## Situation

A project wants to distribute agent assets. A proposed dependency or command
would make the project install more of devkit to keep doing that.

## Priority

Keep distribution usable without the harness, document system or development
methods. No further reason or cost bound stated.

## Left open

No additional freedoms stated. The current installation uses foundation
libraries and supports optional extensions (`ARCH-05-1-containers` §1).

## Ask first

Ask the project owner before a change that reverses the priority, passes the accepted cost or removes a choice left
open. Requiring a workflow engine for ordinary bundle synchronization would cross this line.

## Examples

- A project installs `devkit-dist` and uses `devkit sync` and `devkit get-context`
  without adopting a development method (`CAP-DIST-content-packages` §4).
- A bundle ships a rule. Distribution can deploy it. Running it requires the
  rule engine, and a standalone installation reports its absence
  (`CAP-DIST-content-packages` §4.1, `ARCH-05-3-command-plugins` §2).
