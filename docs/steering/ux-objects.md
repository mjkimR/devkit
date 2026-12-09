---
title: UX object register
summary: "Read when reviewing the representations and calls to action of formal documents, supporting files, decisions, relations and area rollups in repository viewer screens."
---

# UX object register

| Object | Role | Representations | Calls to action |
| --- | --- | --- | --- |
| Decision (ADR) | Developer reading repository | Header, Markdown body, raw source | Open decision, view raw |
| Proposed decision (PADR) | Developer reading proposal | Header, Markdown body, raw source | Open proposal decision, view raw |
| Design / Domain / Operations | Developer reading repository | Files or bundle entry, canonical bundle ID/title/status, source/body, raw source, declared metadata | Open document, view raw, follow reference, Back |
| Reference | Developer reading repository | Incoming/outgoing direction, field, written ID, canonical ID/title/status, provenance label, unavailable/incomplete row | Follow target, reload references, Back |
| Supporting artifact | Developer reading repository | Parent identity, inventory path, format/source, preview/raw bytes, unavailable/unsupported explanation | Open file, view raw, download, retry, Back |
| Area rollup | Developer reading repository | Area list entry, summary counts, capability, document, decision and operations rows, notice line, unselected prompt, unknown, gone or unavailable explanation | Select area, open document (decision rows: open decision), refresh, Back to area |
