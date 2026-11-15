# Testing the collection

[Repository home](../README.md) · [Versions](VERSIONS.md)

## Repository checks and epochutc

From the repository root, with Bash, GNU coreutils, Git, and Python 3.10+:

```bash
bash tests/run-tests.sh
```

This runs the offline repository checker, three intentional-failure checks of
that checker, and the **93-check epochutc regression suite**. Tests use
private temporary output and do not install into a real user's command path.
`epochutc` itself still requires only Bash and GNU date; Python is a test
requirement, not a converter runtime dependency.

The repository checker uses Python's standard library. It checks local
Markdown links/anchors and images, Bash files and fenced shell syntax, Python
source syntax, JSON, the catalogue/source/index version agreement, package
file manifests, and stale migrated paths. It does not request external URLs.
The guard tests confirm that a broken navigation link, catalogue version drift,
and a changed package file are rejected in disposable copies.

The epochutc suite covers timestamp validation, fractional UTC output, stdin,
exit statuses, GNU `gdate` fallback, and installer behaviour in temporary
prefixes. The layout migration changes its source paths, not converter or
installer behaviour.

## Full Zeek comparison

Prepare Docker and the identified dependencies explicitly. The extraction
[demonstration](../Zeek-Cheat-Sheets/zeek-file-extraction/DOCKER_DEMO.md) explains
how to obtain and inspect the pinned package. For a disposable checkout:

```bash
docker pull zeek/zeek:9.0.1
dependency_root="$(mktemp -d "${TMPDIR:-/tmp}/cf-zeek-dependency.XXXXXXXX")"
git clone https://github.com/hosom/file-extraction.git "$dependency_root/file-extraction"
git -C "$dependency_root/file-extraction" checkout --detach a8f214c9f4aad1282e9f525daf4cdcf2b8864a16
bash tests/run-zeek-tests.sh --package-dir "$dependency_root/file-extraction"
```

This runs **17 Stream Inspector tests**, **29 Investigator tests**, and
**12 file-extraction cases**. The extraction runner requires a clean checkout
at the stated commit. The shared runner requires the dependency path rather
than silently treating skipped package cases as a complete comparison.

The preparation commands use the network. Test containers have networking
disabled, read package sources through read-only mounts, and write only their
own temporary outputs. The runner does not pull images, clone code, or install
packages automatically. The local Docker image and prepared dependency checkout
remain after the suite; its per-test generated evidence is removed by default.

For the exact image identity used in CI, pass:

```bash
bash tests/run-zeek-tests.sh \
    --image zeek/zeek@sha256:524cb0ce29f26a6a954fb9c357a8f92b95812476d8240f0ece26617ace249dd0 \
    --package-dir "$dependency_root/file-extraction"
```

The digest must already be downloaded. The extraction cases include actual
10 MiB cutoff runs, not just parsing. Package tests expose their own
`--keep-results` options for a new external result directory when retention
is needed; use their READMEs and validation records for the detailed scope.

## GitHub Actions

The workflow first runs repository/epochutc checks, then prepares the pinned
Zeek image and extraction source and runs the full offline comparison. It
uses read-only repository permissions and a pinned checkout action with
credential persistence disabled. The dependency-preparation steps require
network access; analysis containers do not.

Local passes establish the local result. GitHub-hosted CI, signature badges,
tags, and releases are known only after the corresponding remote operations
have actually run. No success badge is inferred from the workflow file alone.

## Interpretation and recorded environments

Package records describe the actual tested versions: the original epochutc
validation used Bash 5.2.37 / GNU coreutils 9.7 on Linux; the synthetic Zeek
packages record official Zeek 9.0.1 Linux/amd64. The integrated suites are rerun
locally after the makeover. See each package's validation record for source
hashes, fixtures, and limitations.

Syntax, link/hash checks, and synthetic results do not establish live exposure,
complete capture visibility, safe recovered content, NAS deployment, native
macOS/BSD support, every Zeek release, or production throughput. Preserve the
scope of historical records when documenting later changes.
