---
title: "Zeek File Extraction - Evidence Handling"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Evidence and recovered-object handling

[Guide home](README.md) · [Runbook](RUNBOOK.md)

Use captures you are authorised to analyse. Keep the original outside the
output directory and record its hash. Prefer a read-only source mount and a
fresh, private output directory; the demonstrated container writes results
into a dedicated host directory.

## Preserve what makes a result assessable

Record the exact command, working directory, runtime/image, package commit,
policy/configuration hashes, checksum handling, stderr, exit status, file UID,
connection correlation, actual recovered path, measured size, and hash.
A policy hash alone does not identify all its dependencies. Generated names
and extensions need not match the original application's filename.

A known-original hash match establishes equality of the measured bytes for
that comparison. A hash of an unknown recovered file does not establish its
completeness, provenance, or benignness. A file-log row, zero exit status, or
unset cutoff flag cannot establish capture completeness on its own.

## Handle recovered content as data

Extraction does not make content safe. Avoid executing recovered scripts,
opening unknown HTML in a normal browser, enabling document macros, or
triggering automatic previews. Use the investigation tooling appropriate to
the content and your case-handling process. This guide's public demo uses
invented plain text; it is not a malware-analysis environment.

Do not automatically upload recovered files or hashes to a scanning service.
External lookups can disclose case information and require their own decision.

## Understand resource coverage

The case profiles cap each extracted file at 10 MiB. They do not limit the
number of files, total disk consumption, process time, or Zeek's logs and
reassembly memory. Check available capacity before a real run and apply the
storage/process controls appropriate to the environment.

```bash
df -h .
du -sh .
```

These commands observe capacity; they do not impose quotas. The defaults keep
reported missing bytes within the per-file allowance. Different analyser
arguments or later policy overrides need separate review.

## Keep public examples separate

The package ships original source examples, synthetic-result text, and
reviewed result images. It ships no PCAP, extracted sample, or upstream source
bundle. The generator creates benign sample bytes locally.

Keep private captures, credentials, host identities, recovered documents,
training answers, and raw case screenshots outside the repository. An ignore
rule is a convenience and does not remove already tracked evidence. Preserve
unmodified private records and create separate publication material.

Retain case evidence according to your retention needs. Reusing a run directory
can overwrite logs or mix files from separate runs. A persistent mount retains
files beyond a container lifecycle but is not itself a backup.
