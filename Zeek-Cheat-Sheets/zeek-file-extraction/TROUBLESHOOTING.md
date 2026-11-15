---
title: "Zeek File Extraction - Troubleshooting"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Troubleshooting | Follow the observed result

[Guide home](README.md) · [Configuration](CONFIGURATION.md) · [Runbook](RUNBOOK.md)

Establish successful startup, file observation, policy selection, actual output
location, and byte verification in that order. Change one setting at a time
and use a fresh run directory.

| Symptom | Check and next action |
| :--- | :--- |
| `zeek` or package not found | Check executable/script paths inside the intended runtime. Host paths are not automatically visible inside a container. |
| `unknown identifier` | Confirm dependency loads before the `redef` and the namespace spelling. Package and framework settings are distinct. |
| Default package misses plain text | Inspect active MIME policies. Our test sample was excluded by the pinned default and recovered by its broad policy. |
| No `files.log` | Read stderr/exit status and check capture visibility, protocol, checksum handling, and whether file objects were observed. Absence does not prove no transfer. |
| Log entry but no recovered file | Check the extraction selection, effective prefixes, actual working directory, errors, and output permissions. |
| `extracted` is only a basename | Resolve it using `FileExtract::prefix` and the recorded run directory. The logged name need not be the full path. |
| Unexpected nested location | Both `FileExtraction::path` and `FileExtract::prefix` may be populated. Review their composition; create deliberate parent directories. |
| `extracted_size` is `-` or absent | This occurred on successful small recoveries in Zeek 9.0.1. Measure the filesystem object and hash it rather than inferring failure. |
| `conn_uids` selection fails | Inspect the header. The tested Zeek 9.0.1 schema uses `uid`, which correlates with `conn.log`. |
| Smaller file or a mismatched hash | Examine cutoff, reported gaps, partial visibility, transformation, and known-original assumptions. Do not call it complete. |
| HTTPS has no readable body | Extraction does not decrypt TLS application content. Certificate objects and TLS metadata do not establish inner application visibility. |
| `zeek-cut` fails | Confirm TSV versus JSON and actual fields. Use JSON parsing for JSON rows. |
| Writes fail | Check specific parent-directory permissions and mount modes. Avoid recursive world-write permission changes. |
| Logs or files seem stale | Use a new run directory. An earlier recovered object can otherwise be mistaken for new success. |
| Files disappear with a container | Distinguish container-layer output from host bind mounts or volumes. Record the actual mapping. |

The supplied lab screenshots show the framework-default spelling
`extract_files`. This guide's case policies use `extracted_files`. Check the
effective setting before searching either path.

## About `-C`

The historical lab command used it. For known checksum-offload artefacts,
record why skipping checksum verification is appropriate. It does not repair
the capture or fix every negative result. The new synthetic tests use valid
checksums and do not use `-C`.

## A useful problem report

Include runtime/package identities, policy, working directory, capture/script
hashes, exact command, exit status, stderr, effective settings, relevant schema,
and a sanitised example of the discrepancy. Explain the expected result and
its basis. Keep private captures and recovered content out of the public report.
