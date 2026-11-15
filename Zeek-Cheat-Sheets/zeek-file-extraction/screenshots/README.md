---
title: "Zeek File Extraction - Result Images"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Result images and provenance

[Guide home](../README.md) · [Validation](../LAB_VALIDATION.md)

| Image | Actual source result |
| :--- | :--- |
| [Verified recovery](verified-recovery.png) | Known-original and recovered hashes, measured size, and tested identities |
| [Cutoff comparison](cutoff-comparison.png) | Both routes stop at 10,485,760 bytes with a cutoff flag |

These are rendered views of actual synthetic test records, dated 15 November
2026. They are not screenshots of the NAS session. The [provenance record](provenance.json)
links image/source hashes to the [public result transcript](../validation/demo-result.txt).
All fixture content is invented and generated locally.

The three supplied historical file-extraction screenshots remain unchanged
in the preparation area's original `ScreenShots` folder. They were inspected
for context and not copied into this public package.
