---
title: "Zeek File Extraction - Case Profile Example"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Example 02 | Use an explicit case profile

[Examples](README.md) · [Configuration](../CONFIGURATION.md)

The original CyberForge profiles are supplied as actual loadable files:

- [Package route](../policies/package-all.zeek): requires the reviewed upstream package.
- [Built-in route](../policies/builtin-all.zeek): requires only Zeek's bundled policy.

Both set `FileExtract::prefix` to `./extracted_files/`, choose a 10 MiB
per-file limit, and include reported missing bytes within that allowance.
The package profile keeps `FileExtraction::path` empty.

From a fresh run directory, select one reviewed profile:

```bash
zeek -r /absolute/path/to/capture.pcap \
    /absolute/path/to/zeek-file-extraction/policies/package-all.zeek
```

Use the [runbook](../RUNBOOK.md) to record the invocation and result. The prefix
is relative to the process working directory, not the profile's directory.

Both profiles recovered a known 68-byte original and enforced the actual
10 MiB cutoff in local tests. A cap can deliberately yield partial output.
The profiles have not been deployed to the NAS or a persistent site loader.
