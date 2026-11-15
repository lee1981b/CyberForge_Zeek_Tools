---
title: "Zeek File Extraction - Direct Policy Example"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Example 01 | Load the broad package policy directly

[Examples](README.md) · [Source history](../SOURCES.md#s0)

The earlier lab notes reported successful CSV recovery with this exact command:

```bash
zeek -C -r ../../sample_pcaps/web-server.pcap \
    /usr/local/zeek/share/zeek/site/packages/file-extraction/plugins/extract-all-files.zeek
```

This is historical evidence, not a portable path or a command rerun on the
NAS during this refresh. The later screenshot used a different relative
`.pcapng` path; do not silently combine the two records.

For a reviewed installed package, the same policy selection has this shape:

```bash
zeek -r /absolute/path/to/capture.pcap \
    /actual/installed/file-extraction/plugins/extract-all-files.zeek
```

Run from a fresh output directory. The pinned broad policy loads its parent
entry point and configuration, including other enabled policies. It requires
MIME metadata before the package attaches extraction. An explicit policy load
does not suppress dependencies.

The local tests verify that broad package selection recovers the benign
plain-text file; this does not reproduce the private CSV investigation.
For explicit output paths and limits, use the [case profile](02_CASE_SPECIFIC.md).
