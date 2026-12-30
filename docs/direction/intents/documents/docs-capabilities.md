---
title: "Make feature guarantees predictable"
summary: "Read when a consumer depends on a feature or a maintainer changes it. Make feature guarantees predictable."
---

# Make feature guarantees predictable

Subject: docs-capabilities
Owning area: documents
Scope: all
Choice: #situation
Choice: #priority
Choice: #left-open
Choice: #ask-first
Basis: The project owner approved the role of Capabilities under Behavior with the goal to make feature guarantees predictable.

## Purpose

Advances: global/intent/docs-behavior

## Situation

A consumer depends on a feature or a maintainer changes it.

## Priority

Make the feature's scope and observable guarantees clear so callers and maintainers can predict the outcome.
No cost bound was stated.

## Left open

None stated.

## Ask first

Ask the project owner before a change that reverses this priority, exceeds the accepted cost or removes a choice left open.

## Examples

- Explain the difference between a successful empty selection and an invalid query.
- Leave internal helper order to Design unless the order changes a visible outcome.
