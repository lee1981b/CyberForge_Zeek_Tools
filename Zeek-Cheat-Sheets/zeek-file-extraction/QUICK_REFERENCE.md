---
title: "Zeek File Extraction - Quick Reference"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# File extraction | Quick reference

[Guide home](README.md) · [Full runbook](RUNBOOK.md) · [Docker demo](DOCKER_DEMO.md)

## Select one route

From the guide directory, define the real capture and a fresh output directory:

```bash
guide_dir="$(pwd -P)"
capture="/absolute/path/to/authorised-capture.pcap"
run_dir="$(mktemp -d "${TMPDIR:-/tmp}/cf-extraction.XXXXXXXX")"
(
    umask 077
    cd "$run_dir" || exit 1
    zeek -r "$capture" "$guide_dir/policies/builtin-all.zeek"
)
```

For the separately installed third-party package, use `policies/package-all.zeek`
in the same command shape. The profiles select `./extracted_files/` and a
10 MiB per-file cap. They do not cap aggregate run size.

## Inspect and verify

From that run directory, for the tested Zeek 9.0.1 TSV schema:

```bash
rg '^#fields' files.log
zeek-cut fuid uid mime_type extracted extracted_cutoff extracted_size missing_bytes < files.log
find ./extracted_files -type f -exec wc -c -- {} +
find ./extracted_files -type f -exec sha256sum -- {} +
```

`rg` is optional; `sed -n '/^#fields/p' files.log` also displays the header.
Check the schema before selecting fields. `uid` joins to `conn.log` in the
validated runtime. Some other versions use `conn_uids`. `extracted_size` can
be unset even after successful recovery; filesystem measurement matters.

For a known original, compare both hashes. `extracted` can be a basename,
so resolve it using the effective framework prefix and the run directory.

## Remember

- `zkg load` registers a package; it does not analyse a capture.
- An explicit package policy still loads dependencies and package config.
- `FileExtraction::path` and `FileExtract::prefix` compose; they are not aliases.
- Keep default checksum verification. Add `-C` only for a recorded reason.
- Read stderr and exit status before interpreting absent recovery.
- No extracted files, a zero gap count, or an unset cutoff flag does not prove
  complete visibility or absence of transfers.
