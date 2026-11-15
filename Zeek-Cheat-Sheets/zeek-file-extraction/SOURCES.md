---
title: "Zeek File Extraction - Sources and Provenance"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Sources and provenance

[Guide home](README.md) · [Validation](LAB_VALIDATION.md)

**Review cutoff: 15 November 2026.** Mechanism descriptions use pinned source
and Zeek 9.0.1 references. The local synthetic results establish this guide's
demonstrated behaviour; source reading alone is not an execution test.

## Evidence labels

- **HISTORICAL / LAB-REPORTED:** earlier notes or supplied screenshots, kept
  separate from independently observed runs of this edition.
- **LOCALLY TESTED:** actual synthetic execution in the recorded environment.
- **SOURCE-CHECKED / NOT RUN:** upstream mechanism or optional operating pattern
  whose target deployment has not been exercised here.

<a id="s0"></a>
## S0 — Historical CyberForge material

The earlier guide cites *20.1 — Zeek Package Loading, Configuration & Custom
Investigation Scripts*, supplied as `notes.md`, with recorded SHA-256:

```text
967201171466302353e97dae453e28fcc8fd122ccb48b3e35e4a4093f716d8f0
```

The original uploaded note is not available in this directory. This inherited
identifier has not been reauthenticated against the note during this refresh.
Its reported CSV-recovery result remains historical context.

Three supplied `file-extract_01.png` through `file-extract_03.png` images were
inspected directly. They show installed policy names, a broad-policy command
using `.pcapng`, and recovered-object listings under `extract_files`. They do
not establish exact versions, complete content, or a known-original hash.
They remain unchanged outside the public package.

<a id="s1"></a>
## S1 — Identified upstream package

[hosom/file-extraction](https://github.com/hosom/file-extraction), tested at
commit **`a8f214c9f4aad1282e9f525daf4cdcf2b8864a16`**. Metadata reports `1.0.0`.
The full commit, rather than that metadata string alone, identifies our tests.
Upstream uses BSD-3-Clause. No upstream source is vendored in this guide.

<a id="s2"></a>
## S2–S4 — Pinned implementation and policies

- [Entry point](https://github.com/hosom/file-extraction/blob/a8f214c9f4aad1282e9f525daf4cdcf2b8864a16/scripts/__load__.zeek)
- [Configuration](https://github.com/hosom/file-extraction/blob/a8f214c9f4aad1282e9f525daf4cdcf2b8864a16/scripts/config.zeek)
- [Implementation](https://github.com/hosom/file-extraction/blob/a8f214c9f4aad1282e9f525daf4cdcf2b8864a16/scripts/main.zeek)
- [Broad policy](https://github.com/hosom/file-extraction/blob/a8f214c9f4aad1282e9f525daf4cdcf2b8864a16/scripts/plugins/extract-all-files.zeek)
- [Default policy collection](https://github.com/hosom/file-extraction/blob/a8f214c9f4aad1282e9f525daf4cdcf2b8864a16/scripts/plugins/extract-common-exploit-types.zeek)
- [Package metadata](https://github.com/hosom/file-extraction/blob/a8f214c9f4aad1282e9f525daf4cdcf2b8864a16/zkg.meta)
- [Upstream licence](https://github.com/hosom/file-extraction/blob/a8f214c9f4aad1282e9f525daf4cdcf2b8864a16/LICENSE)

The entry point/configuration explains dependency loads and the default
selection. The implementation establishes the MIME gate and generated naming.
Local tests separately establish the observed plain-text selection and paths.

<a id="s3"></a>
## S3 — MIME selection and naming

The pinned implementation above defines the MIME-gated selection and generated
filename. The synthetic comparison records its observed result separately.

<a id="s4"></a>
## S4 — Broad-policy dependencies

The broad-policy source above loads its parent entry point and configuration.
Explicit selection does not suppress other configured policies.

<a id="s5"></a>
## S5 — Package manager

[Official command reference](https://docs.zeek.org/projects/package-manager/en/stable/zkg.html)
for installation/version selection, loaded registration, discovery, script
paths, and printed environment commands. This is a moving documentation
edition, checked on the review date. `zkg install` was not exercised here.

<a id="s6"></a>
## S6 — Extraction framework, Zeek 9.0.1

[API reference](https://docs.zeek.org/en/v9.0.1/scripts/base/files/extract/main.zeek.html)
and [pinned implementation](https://github.com/zeek/zeek/blob/v9.0.1/scripts/base/files/extract/main.zeek).
These establish the prefix callback, per-file limits, and optional logging
fields. The normal-recovery versus cutoff field distinction is also present
in our actual output; do not infer filesystem size from an unset field.

<a id="s7"></a>
## S7 — File analysis and correlation

[File-analysis framework](https://docs.zeek.org/en/v9.0.1/frameworks/file-analysis.html)
and [files.log guide](https://docs.zeek.org/en/v9.0.1/reference/logs/files.html).
Our runtime's concrete TSV/JSON schema and `uid` joins were checked directly.
Use actual output when schemas differ across editions.

<a id="s8"></a>
## S8 — Offline invocation and checksums

[Zeek 9.0.1 invocation reference](https://docs.zeek.org/en/v9.0.1/tutorial/invoking-zeek.html).
Used for offline input and `-C`. New tests retain checksum verification.

<a id="s9"></a>
## S9 — Log interpretation

[Zeek 9.0.1 logs tutorial](https://docs.zeek.org/en/v9.0.1/tutorial/logs.html).
TSV and JSON parsers must match the selected format; optional fields can be
unset/omitted. Actual outputs supplement this documentation.

<a id="s10"></a>
## S10 — TLS visibility

[Zeek 9.0.1 ssl.log reference](https://docs.zeek.org/en/v9.0.1/reference/logs/ssl.html).
TLS metadata and certificate extraction do not establish access to encrypted
application bodies. This guide provides no decryption procedure.

<a id="s11"></a>
## S11 — Script loading

[Zeek 9.0.1 directives](https://docs.zeek.org/en/v9.0.1/reference/zeekscript/directives.html).
Used for dependency loading, directory entry points, and script/native-plugin
terminology. The supplied original profiles were additionally parsed/executed.

<a id="s12"></a>
## S12 — Containers and storage

[Official Zeek image documentation](https://docs.zeek.org/en/v9.0.1/install.html#docker-images)
and [Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/).
The demonstration explicitly mounts host output and read-only inputs; it does
not establish the NAS's current storage mapping or retention behaviour.

<a id="s13"></a>
## S13 — Optional ZeekControl context

[ZeekControl documentation](https://github.com/zeek/zeekctl).
Deployment-generated settings are a separate operating context. No service
change, restart, or persistent-loader rollback was tested here.

<a id="s14"></a>
## S14 — Built-in policy

[Zeek v9.0.1 extract-all-files source](https://github.com/zeek/zeek/blob/v9.0.1/scripts/policy/frameworks/files/extract-all-files.zeek).
This is separate from the package policy. Both routes were exercised with the
same synthetic content and independent output directories.

## Reuse and preservation

CyberForge text, profiles, fixture generator, and rendered result images use
the included MIT licence. Upstream names and code remain attributable to
their owners. No claim of ownership or endorsement is made for the upstream
package. The package's source stays outside the public guide.

The earlier guide is backed up in the separate local packaging-review area.
Duplicate QA/planning pages and the unrelated HASSH example were removed
from this edition, with useful evidence retained in the validation record.
