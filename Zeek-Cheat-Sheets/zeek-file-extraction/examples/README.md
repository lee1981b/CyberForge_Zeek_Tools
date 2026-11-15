---
title: "Zeek File Extraction - Examples"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Example catalogue

[Guide home](../README.md) · [Reproducible demo](../DOCKER_DEMO.md)

| Recipe | Evidence status |
| :--- | :--- |
| [01 — Direct package policy](01_DIRECT_POLICY.md) | Historically lab-reported; broad-policy recovery also tested locally on synthetic HTTP |
| [02 — Case-specific profile](02_CASE_SPECIFIC.md) | Supplied loadable profiles tested on Zeek 9.0.1 |
| [04 — Persistent loading](04_PERSISTENT_LOADING.md) | Optional source-led deployment note; no live/site change performed |
| [05 — Built-in alternative](05_BUILT_IN_ALTERNATIVE.md) | Tested locally on the same synthetic content |

Numbering is retained for continuity. The former combined HASSH example was
removed from the public guide because that unrelated dependency was outside
the demonstrated extraction workflow. The earlier edition is preserved in
the project area's separate packaging-review backup.
