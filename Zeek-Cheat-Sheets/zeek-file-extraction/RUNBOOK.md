---
title: "Zeek File Extraction - Investigation Runbook"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Controlled investigation runbook

[Guide home](README.md) · [Configuration](CONFIGURATION.md) · [Evidence handling](SAFETY_AND_EVIDENCE.md)

Use an authorised capture and a reviewed policy. For the tested demonstration,
start with [DOCKER_DEMO.md](DOCKER_DEMO.md). For case work, retain the original
capture separately and mount it read-only where practical.

## Prepare and record a fresh run

Set the three paths before running. Choose the package profile only if its
upstream dependency is installed and resolves in this same environment.

```bash
(
    set -eu
    umask 077
    capture='/absolute/path/to/authorised-capture.pcap'
    policy='/absolute/path/to/zeek-file-extraction/policies/builtin-all.zeek'
    run_root='/absolute/path/to/analysis-runs'

    test -r "$capture"
    test -r "$policy"
    mkdir -p "$run_root"
    run_dir="$(mktemp -d "$run_root/file-extraction.XXXXXXXX")"
    cd "$run_dir"
    printf 'Run directory: %s\n' "$run_dir"
    sha256sum "$capture" > input-sha256.txt
    sha256sum "$policy" > policy-sha256.txt
    zeek --version > zeek-version.txt 2>&1
    printf 'zeek -r %q %q\n' "$capture" "$policy" > command.txt
    if zeek -r "$capture" "$policy" > zeek.stdout.txt 2> zeek.stderr.txt; then
        rc=0
    else
        rc=$?
    fi
    printf '%s\n' "$rc" > zeek.exit-code.txt
    printf 'Exit status: %s\nRun directory: %s\n' "$rc" "$run_dir"
    exit "$rc"
)
```

This Bash subshell keeps the parent directory and umask unchanged. It retains
Zeek's exit status rather than masking it with a successful display command.
Also record container/image identity, run user, package revision/configuration,
and effective extraction settings. One policy hash does not snapshot all
upstream dependencies. Use the dependency revision in the [source register](SOURCES.md).

The command retains checksum verification. The historical lab command used
`-C`; add it only when appropriate for known checksum-offload artefacts and
record that change. It skips verification rather than repairing packets.

## Review errors, schema, and recovery

Return to the printed run directory:

```bash
cat zeek.exit-code.txt
sed -n '1,160p' zeek.stderr.txt
sed -n '/^#fields/p' files.log
zeek-cut fuid uid mime_type extracted extracted_cutoff extracted_size missing_bytes < files.log
find ./extracted_files -type f -exec wc -c -- {} +
find ./extracted_files -type f -exec sha256sum -- {} +
```

The selected columns match our tested TSV schema. If a field differs, inspect
and adapt rather than treating a parser failure as no file activity. Logs are
created lazily; an empty/nonmatching capture may have no `files.log`.

Use `fuid` for the file object and `uid` to find its connection in `conn.log`
from the same run. Generated identifiers and filenames may change across runs.
`filename` and a generated extension do not establish an original filesystem name.

For line-delimited JSON, this optional standard-library parser shows the
correlation field available in either schema:

```bash
python3 - <<'JSON'
import json
with open('files.log') as source:
    for line in source:
        row = json.loads(line)
        print(row.get('fuid'), row.get('uid', row.get('conn_uids')),
              row.get('extracted'), row.get('extracted_cutoff'),
              row.get('extracted_size'), row.get('missing_bytes'))
JSON
```

Use JSON parsing only for JSON output, such as a separate run with
`LogAscii::use_json=T`. An omitted optional JSON property can correspond to
`-` in a TSV record. The actual small-file tests omit `extracted_size`.

## Compare with a known original

```bash
sha256sum /absolute/path/to/known-original /absolute/path/to/recovered-object
```

A matching known hash verifies the recovered bytes for that comparison.
Without a known original, record bytes recovered and the visibility limits.
Investigate cutoff, missing bytes, or mismatches before claiming completeness.
Do not open or execute the recovered object merely because extraction worked.

## Preserve the result

Retain the capture/script hashes, invocation, versions, dependency identity,
configuration, stderr, exit status, relevant logs, actual path, measured size,
and recovered hash. Record what was observed and what remains unknown.
Private case data belongs outside the public documentation package. Use a
fresh output directory for a rerun; do not overwrite the earlier evidence.
