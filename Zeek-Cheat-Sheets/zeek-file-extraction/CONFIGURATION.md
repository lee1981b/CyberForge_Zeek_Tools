---
title: "Zeek File Extraction - Loading and Configuration"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Loading and configuration

[Guide home](README.md) · [Case profile](examples/02_CASE_SPECIFIC.md)

## Selection is part of the dependency chain

The pinned package entry point loads its implementation and configuration.
The broad `plugins/extract-all-files` policy loads that parent entry point.
The inspected upstream configuration also enables common-exploit-type
policies. A directly selected policy therefore still has dependencies; it
is not isolated from package defaults. [Pinned source](SOURCES.md#s2)

The historical configuration excerpt showed an empty package path and a
commented optional policy. That does not establish universal package defaults.
The directory named `plugins/` contains policy scripts, rather than proving
that each file is a compiled native plugin.

| Route | Decision point | Consequence |
| :--- | :--- | :--- |
| Pinned package default | MIME selection via its configured policy hooks | Our benign `text/plain` sample was observed but not extracted |
| Pinned package broad policy | MIME metadata plus the package's extraction hook | Our benign sample was extracted with a MIME-derived extension |
| Zeek 9.0.1 built-in broad policy | Attaches extraction on `file_new` | Our benign sample was extracted with a different generated filename |

These results concern the tested sample, not every file type. The package's
broad policy still depends on MIME metadata; "all files" does not mean all
capture bytes. The built-in policy is a separate implementation.

## Two path settings compose

| Setting | Role |
| :--- | :--- |
| `FileExtraction::path` | Package prefix inside the generated analyser filename |
| `FileExtract::prefix` | Framework output-directory prefix applied to that filename |

The supplied [package profile](policies/package-all.zeek) keeps the package
prefix empty and sets the framework directory explicitly:

```zeek
@load base/files/extract
@load file-extraction/plugins/extract-all-files

redef FileExtraction::path = "";
redef FileExtract::prefix = "./extracted_files/";
redef FileExtract::default_limit = 10485760;
redef FileExtract::default_limit_includes_missing = T;
```

The prefix is relative to Zeek's **working directory**, not the policy file.
In the normal synthetic package run, `files.log` recorded a generated basename
and the actual file lived under `./extracted_files/`. With package path
`nested/`, the logged filename began with `nested/` and the actual file lived
under `./extracted_files/nested/`. The test created the nested directory first;
this result does not promise creation of arbitrary missing parent directories.

The original screenshot's `extract_files` spelling is the framework default,
while this guide deliberately uses **`extracted_files`**. They are different
paths, not interchangeable names.

## Per-file limits and gaps

Both original CyberForge profiles choose **10,485,760 bytes (10 MiB)** per
extracted file. Tests with a larger benign object kept exactly that prefix
and set `extracted_cutoff=T`. This is not a limit on total disk, file count,
CPU, elapsed time, or Zeek's other output.

`default_limit_includes_missing=T` keeps reported missing bytes within the
configured size allowance. Source-documented changes to this setting can alter
sparse-file apparent sizes; this edition does not test every override or hole
pattern. Other deliberately loaded code can change analyser limits.

Zero means unlimited in the framework, not disabled. This guide keeps a
positive cap. A policy that attaches an analyser with its own arguments can
have different behaviour. [Framework reference](SOURCES.md#s6)

## Read the observed schema

The tested Zeek 9.0.1 log contains `fuid`, `uid`, endpoint fields,
`missing_bytes`, `extracted`, `extracted_cutoff`, and `extracted_size`.
The last field is **unset on our complete small recoveries**, but populated
on cutoff. Measure filesystem size and hash independently. Other runtimes may
expose `conn_uids` instead of `uid`; use the schema actually present.

## Persistent choices are separate

Use [the optional persistent-loading note](examples/04_PERSISTENT_LOADING.md)
only when that broader scope is intended. Do not replace package entry points
or edit generated `packages.zeek` to simulate a case profile. A standalone
invocation must actually load `local` for a local policy to take effect.
ZeekControl adds deployment-specific settings; this guide does not change or
validate a running deployment.
