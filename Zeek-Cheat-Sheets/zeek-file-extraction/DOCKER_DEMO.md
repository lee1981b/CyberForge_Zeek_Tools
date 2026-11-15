---
title: "Zeek File Extraction - Reproducible Docker Demo"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Reproduce the benign extraction demonstration

[Guide home](README.md) · [Validation](LAB_VALIDATION.md)

Requirements: Docker access and Python **3.10 or newer** on the host. The
optional package comparison also uses Git. The fixture generator uses Python's
standard library, sends no traffic, starts no HTTP service, and executes no
payload text. The source addresses are reserved documentation addresses.

## Built-in route: no additional Zeek package

Start in this guide's directory:

```bash
docker pull zeek/zeek:9.0.1
guide_dir="$(pwd -P)"
demo_root="$(mktemp -d "${TMPDIR:-/tmp}/cf-extraction-demo.XXXXXXXX")"
python3 tests/fixtures.py "$demo_root/input"
mkdir "$demo_root/builtin"
(
    set -eu
    umask 077
    cd "$demo_root/builtin"
    docker run --rm --network none \
        --user "$(id -u):$(id -g)" \
        -v "$guide_dir:/guide:ro" \
        -v "$demo_root/input:/input:ro" \
        -v "$demo_root/builtin:/work" -w /work \
        zeek/zeek:9.0.1 \
        zeek -r /input/demo.pcap /guide/policies/builtin-all.zeek
)
find "$demo_root/builtin/extracted_files" -type f -exec sha256sum -- {} +
sha256sum "$demo_root/input/original.txt"
```

The two SHA-256 values should agree. This fixture's file is **68 bytes**.
Keep `fixture.json`, `files.log`, and the actual output for comparison. The
[validation transcript](validation/demo-result.txt) records the observed result.

The image download requires networking; the analysis container has networking
disabled. The guide and source-input mounts are read-only. Output lives in a
host directory that remains after the `--rm` container exits. The downloaded
image remains in Docker's local cache. Use paths without colon characters in
these bind-mount examples.

## Pinned package route

Use a separate upstream checkout and a separate output directory. This fetches
code into the demo workspace; it does not alter a NAS or an existing `zkg` setup.
Inspect the upstream source and BSD-3-Clause licence before loading it:

```bash
git clone https://github.com/hosom/file-extraction.git "$demo_root/upstream"
git -C "$demo_root/upstream" checkout --detach a8f214c9f4aad1282e9f525daf4cdcf2b8864a16
git -C "$demo_root/upstream" rev-parse HEAD
cat "$demo_root/upstream/LICENSE"
mkdir "$demo_root/package"
(
    set -eu
    umask 077
    cd "$demo_root/package"
    docker run --rm --network none \
        --user "$(id -u):$(id -g)" \
        -v "$guide_dir:/guide:ro" \
        -v "$demo_root/input:/input:ro" \
        -v "$demo_root/package:/work" -w /work \
        -v "$demo_root/upstream/scripts:/usr/local/zeek/share/zeek/site/file-extraction:ro" \
        zeek/zeek:9.0.1 \
        zeek -r /input/demo.pcap /guide/policies/package-all.zeek
)
find "$demo_root/package/extracted_files" -type f -exec sha256sum -- {} +
sha256sum "$demo_root/input/original.txt"
```

The site path in this mount is verified for the tested official image. It is
not a universal path for other images. Both routes recovered the same content
in the local tests, with different generated filenames. The package default
without the broad policy did not select this `text/plain` sample.

## Repeat the full suite

After the image is downloaded, from this guide's directory:

```bash
python3 tests/run-tests.py --package-dir "$demo_root/upstream"
```

This runs 12 cases in temporary output directories, including actual 10 MiB
cutoff tests. It refuses an upstream checkout that is dirty or has a different
commit. With no `--package-dir`, package-dependent cases are explicitly skipped;
that does not establish a full comparison pass. It never downloads an image
or dependency automatically. Use a new `--keep-results` directory if retaining
all generated test captures and logs is useful.

The two cap tests each generate and process a 11,200,000-byte benign body;
allow local disk and memory capacity for their temporary evidence. No private
capture, sample, or upstream package source is shipped in this guide.
