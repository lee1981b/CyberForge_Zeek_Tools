---
title: "Zeek File Extraction - Validation Record"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Validation record | 15 November 2026

[Guide home](README.md) · [Repeat the demonstration](DOCKER_DEMO.md)

**Result: 12 of 12 cases passed; zero skips, failures, or errors.**
This is local synthetic offline evidence for guide edition `0.2.0`.
The [machine-readable summary](validation/summary.json) records identities,
results, and hashes of the tested policies and Python test sources.

## Tested environment

| Component | Recorded identity |
| :--- | :--- |
| Runtime | Official `zeek/zeek:9.0.1`, Linux/amd64; runtime reports `zeek version 9.0.1` |
| Image repository digest | `zeek/zeek@sha256:524cb0ce29f26a6a954fb9c357a8f92b95812476d8240f0ece26617ace249dd0` |
| Package | `https://github.com/hosom/file-extraction` |
| Exact package commit | `a8f214c9f4aad1282e9f525daf4cdcf2b8864a16` |
| Package metadata version | `1.0.0`; the commit identifies the tested code precisely |
| Dependency loading | Unmodified upstream `scripts` mounted read-only in the disposable image's site path |
| Fixture/test host | Python 3.14.8, standard library; no live packets sent |
| Capture | Synthetic Ethernet/IPv4 HTTP with valid checksums; no `-C` |
| Execution | Network disabled, unprivileged user, read-only policy/dependency mounts, separate output per case |

## Observed cases

| Test | Result |
| :--- | :--- |
| Built-in recovery | 68 recovered bytes; known-source SHA-256 matched |
| Built-in repeat run | Same recovered content hash in another fresh directory |
| Package broad policy | Same 68-byte original recovered; MIME `text/plain` |
| Package default policy | File observed; this plain-text sample not selected for extraction |
| No extraction policy | File metadata observed without extracted bytes |
| Built-in 10 MiB cap | Exactly 10,485,760 prefix bytes kept; `extracted_cutoff=T` |
| Package 10 MiB cap | Same cap enforced with the package profile |
| Two populated prefixes | Package `nested/` filename composed under framework `extracted_files/`; known hash still matched |
| JSON mode | Expected schema/boolean types; optional `extracted_size` absent on full recovery |
| Deliberate capture gap | Missing-byte indicator present; recovered hash differs from original |
| Invalid policy path | Nonzero exit; not treated as successful recovery |
| Empty capture | No file records or implied successful extraction |

Recovery cases also check input-capture hashes before and after processing,
cutoff/gap fields, the TSV schema, and `uid` correlation to `conn.log`.
The complete-small-file cases leave TSV `extracted_size` unset (`-`);
filesystem size/hash measurements establish the recovered result.

The [public demo transcript](validation/demo-result.txt) records selected
actual values. [Snapshots](screenshots/README.md) are rendered from those
recorded synthetic runs and are labelled accordingly.

## Reproduce

Follow [DOCKER_DEMO.md](DOCKER_DEMO.md), then run:

```bash
python3 tests/run-tests.py --package-dir "$demo_root/upstream"
```

To retain all synthetic evidence, add `--keep-results` with a new directory.
The runner refuses existing result directories, a dirty/wrong upstream
checkout, or an unavailable Docker image. It does not download dependencies.
Omitting `--package-dir` explicitly skips package cases; review the reported
skip count before claiming a complete pass.

## Historical evidence remains separate

Lee's supplied notes reported successful extraction in a Synology NAS / Zeek 9
container. Three supplied screenshots show the policy inventory, a broad-policy
invocation, and an `extract_files` listing. The screenshot command uses a
`.pcapng` input. These are useful historical observations, but do not establish
an exact package commit, patch version, known hash, or complete recovery.
The original notes are not available here to reauthenticate; their earlier
provenance record is retained in [Sources](SOURCES.md#s0).

## Limits of this edition

The new profiles have not been tested on the NAS, a live sensor, or ZeekControl.
Native-host installations, every Zeek release, `zkg install`, persistent-site
rollback, `.pcapng`, other encapsulations, encrypted body recovery, every MIME
type, and large-run capacity are not established by these synthetic checks.
The cap tests exceed the configured per-file size; they are not throughput
benchmarks or aggregate resource-limit tests.

Publication, repository integration, and deployment are separate actions.
This record establishes the tested workflow, not a general safety verdict
about captures or recovered objects.
