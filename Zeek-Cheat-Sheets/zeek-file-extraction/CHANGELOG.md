---
title: "Zeek File Extraction - Changelog"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Documentation changelog

[Guide home](README.md)

## 0.2.0 — 15 November 2026

- Replaced draft-only status with a documented, locally tested offline scope.
- Added two original loadable case profiles and a complete Docker demonstration.
- Pinned the package commit and Zeek runtime; recorded 12 passing extraction cases.
- Verified known-file hashes, real 10 MiB cutoffs, prefix composition, schema,
  default selection, negative cases, and a deliberately incomplete capture.
- Corrected correlation guidance for the observed `uid` field and explained
  unset `extracted_size` on successful small-file recovery.
- Removed default `-C` usage from new recipes while preserving the historical command.
- Added synthetic result images, transcripts, licence, provenance, and hashes.
- Folded duplicate QA material into the validation record, replaced the empty
  screenshot plan with real assets, and removed the unrelated HASSH example.
- Preserved the earlier edition outside the public guide; retained useful
  historical lab observations without treating them as fresh NAS tests.

## 0.1.0-draft — 13 November 2026

Initial source-led Markdown guide covering discovery, loading, output paths,
case recipes, troubleshooting, evidence handling, and planned validation.
The original draft is retained in the local packaging-review backup.

These documentation versions are separate from the Telnet tools, `epochutc`,
and upstream package versions. No GitHub release or deployment is implied.
