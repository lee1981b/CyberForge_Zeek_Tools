---
title: "Zeek File Extraction - CyberForge Guide"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# The CyberForge | Zeek File Extraction

**Load deliberately. Recover bytes. Verify the result.**

Guide **CF-ZEEK-CS-001 · 0.2.0 · 15 November 2026**<br>
Offline analysis, tested with **Zeek 9.0.1** and a pinned revision of
**hosom/file-extraction**. Independent CyberForge documentation and original
example policies; not an official Zeek package or a published release.

This guide takes an analyst from an available extraction policy to a recorded,
verifiable run. It explains the third-party package used in our earlier lab,
and provides a separate built-in Zeek route that needs no additional package.

![Verified synthetic file recovery](screenshots/verified-recovery.png)

*Rendered from actual synthetic test output. The original 68-byte file and
recovered bytes have matching SHA-256 values. No private case capture is used.*

## Choose your route

| Need | Start here |
| :--- | :--- |
| Try a complete demonstration without changing an existing Zeek installation | [Docker demonstration](DOCKER_DEMO.md) |
| Inspect or install the third-party package | [Installation and discovery](INSTALLATION.md) |
| Run Zeek on an authorised capture | [Investigation runbook](RUNBOOK.md) |
| Understand policy selection, paths, and limits | [Configuration](CONFIGURATION.md) |
| Look up the short commands | [Quick reference](QUICK_REFERENCE.md) |
| Diagnose missing or incomplete recovery | [Troubleshooting](TROUBLESHOOTING.md) |
| Review tested behaviour and compatibility | [Validation record](LAB_VALIDATION.md) |
| Check attribution and the factual basis | [Sources](SOURCES.md), [licence](LICENSE), and [changelog](CHANGELOG.md) |

## What changed from the draft

The original lab report established that explicitly selecting the broad
package policy recovered the CSV needed in that investigation. Supplied
screenshots subsequently showed the policy command, an `extract_files`
directory, and recovered-object filenames. They do not establish complete
recovery or a matching source hash. Those historical observations remain
separate from the fresh synthetic checks in this edition.

The new local suite exercises **12 cases**: both routes, known-content hash
recovery, default-policy selection, the actual 10 MiB cap, two-prefix behaviour,
TSV/JSON fields, repeatability, a capture gap, empty input, and an invalid
policy. See the [validation record](LAB_VALIDATION.md) for results and limits.

Two practical corrections matter when reviewing Zeek 9.0.1 output:

- The tested `files.log` uses **`uid`** to correlate with `conn.log`. Inspect
  your schema before using recipes written for a `conn_uids` field.
- **`extracted_size` can be unset after successful recovery.** Our cutoff
  tests populate it, while complete small-file tests leave it unset. Measure
  the actual recovered file and compare its hash with a known original.

## Short native example

From this guide's directory, with a working Zeek installation:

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

For the separately installed package route, select `policies/package-all.zeek`
in place of the built-in policy. Use **one** route per comparison run. Zeek
writes normal logs and recovered objects into the run directory. The default
case profiles use `./extracted_files/` and a **10 MiB per-file** cap.

The complete [runbook](RUNBOOK.md) records hashes, version, command, stderr,
and exit status. The [Docker demonstration](DOCKER_DEMO.md) supplies a benign
fixture and does not require an existing capture.

## Package contents

```text
zeek-file-extraction/
|-- README.md / QUICK_REFERENCE.md / INSTALLATION.md / CONFIGURATION.md
|-- RUNBOOK.md / DOCKER_DEMO.md / TROUBLESHOOTING.md / SAFETY_AND_EVIDENCE.md
|-- LAB_VALIDATION.md / SOURCES.md / CHANGELOG.md / LICENSE
|-- .gitignore / PACKAGE.sha256
|-- policies/                 # Two original, loadable CyberForge case profiles
|-- examples/                 # Direct, case-specific, persistent, and built-in recipes
|-- tests/                    # Offline fixture generator and regression suite
|-- screenshots/              # Actual synthetic result views and provenance
`-- validation/               # Public summary and demo transcript
```

The upstream package, generated PCAPs, and recovered samples are not bundled.
The fixture generator creates its harmless source content locally using only
Python's standard library. Full working evidence and the old draft are kept
outside this guide in the project area's packaging-review folder.

## Interpret the result within its limits

Available → loaded → selected → extracted → checked. Each step needs evidence.
A file-log row does not itself prove recovered bytes exist. A zero exit code,
no reported gaps, or an unset cutoff flag does not establish complete capture
visibility. Extraction does not decrypt TLS application bodies or prove that
recovered content is safe. [Evidence handling](SAFETY_AND_EVIDENCE.md)

Validation covers the recorded synthetic offline environment. The refreshed
profiles have not been deployed to the NAS or a live sensor. Other versions,
production storage persistence, and large-run capacity remain outside the
claims of this edition.

[Cheat-sheet index](../README.md) · [Repository home](../../README.md)
