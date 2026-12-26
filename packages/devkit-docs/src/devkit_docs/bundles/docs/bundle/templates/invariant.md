---
id: INV-<slug>  # The first word of the slug must contain a letter.
title: <Subject>
summary: "<One or two English sentences: which state or result these rules decide and where they end>"   # required, English (RULE-document-summary); quote it, it may contain ": "
area: <area>              # Must match parent directory docs/direction/invariants/<area>/
status: planned  # planned | active | retired
---

# [INV-<slug>] <Subject>

## 1. Subject
<!-- Keep the heading word "Subject": devkit reads this section. Say which shared state or result the rules decide. If a domain document defines the states, cite it and delete the table; delete it too for a subject without states. -->
<What the rules decide and who depends on it.>

| State | Meaning |
| --- | --- |
| `<State>` | <What holds in this state.> |

Other documents own these neighbours:

- <Neighbouring question>: <full ID of its owner>

## 2. Rules
<!-- One EARS sentence per rule with an RFC 2119 keyword and a short bold name; names, IDs and markers as in a capability (capability-writing). State which states, results or changes are allowed; presentation and syntax stay in the capability. Group many rules under H3 headings. -->
1. **[Rule Name]**: <!-- <system> MUST <response> -->

## 3. Model
<!-- Only for a subject with states (invariant-writing); otherwise delete this section. The model lives in INV-<slug>/model/ beside this file. -->
<What the model covers, its bounds and what it leaves out.>
