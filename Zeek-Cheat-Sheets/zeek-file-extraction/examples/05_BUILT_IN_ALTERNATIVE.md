---
title: "Zeek File Extraction - Built-in Alternative"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Example 05 | Zeek's built-in extraction route

[Examples](README.md) · [Docker demonstration](../DOCKER_DEMO.md)

The supplied [built-in case profile](../policies/builtin-all.zeek) loads
`policy/frameworks/files/extract-all-files`. It does not require
`hosom/file-extraction` or the `FileExtraction` namespace.

The tested Zeek 9.0.1 built-in policy attaches an extraction analyser on
`file_new`. The package's broad policy instead uses MIME metadata and hooks.
They are separate routes with different naming and selection behaviour.
Do not load both while trying to compare their independent results.

In the local demo, both routes recovered the same 68-byte known original;
generated filenames differed. Both supplied profiles also enforced the
10 MiB cap. Those observations do not establish equivalence across all file
types or every protocol.

The built-in route remains constrained by capture visibility, protocol
analysis, gaps, encryption, and configured limits. It does not decrypt TLS
application bodies or guarantee complete recovery. [Validation](../LAB_VALIDATION.md)
