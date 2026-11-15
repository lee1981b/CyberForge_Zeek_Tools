---
title: "Zeek File Extraction - Installation and Discovery"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Installation and discovery

[Guide home](README.md) · [Docker demonstration](DOCKER_DEMO.md)

## Inspect an existing installation

Use the environment that will process the capture. An executable on your
host does not establish its presence inside a container.

```bash
command -v zeek
command -v zkg
zeek --version
zkg --version
zkg list
zkg info file-extraction
zkg config script_dir
zkg env
```

`zkg info` can access package sources depending on local state. `zkg env`
prints environment commands; it does not apply them. Review its output
before using it. Record the package-manager user and configuration, installed
source/revision, and any local changes. Do not reinstall a working package
simply to follow this guide. [Package-manager reference](SOURCES.md#s5)

The historical NAS installation used this container-side path. Replace it
with the location actually discovered in your environment:

```bash
package_dir=/usr/local/zeek/share/zeek/site/packages/file-extraction
ls -la "$package_dir" "$package_dir/plugins"
cat "$package_dir/__load__.zeek"
cat "$package_dir/config.zeek"
cat "$package_dir/plugins/extract-all-files.zeek"
sha256sum "$package_dir/__load__.zeek" "$package_dir/config.zeek" \
    "$package_dir/main.zeek" "$package_dir/plugins/extract-all-files.zeek"
```

Hashes identify measured files; they do not authenticate origin. A locally
customised configuration may differ from upstream without being unexpected.

## Fresh third-party installation

For an environment that actually needs the package, the documented source is
`zeek/hosom/file-extraction`. The revision exercised in this guide is:

```text
a8f214c9f4aad1282e9f525daf4cdcf2b8864a16
```

The package's metadata reports `1.0.0`. The commit is the precise identity
used in our tests; that metadata value alone does not identify an installed
checkout. For a deliberate fresh installation:

```bash
zkg install --version a8f214c9f4aad1282e9f525daf4cdcf2b8864a16 \
    zeek/hosom/file-extraction
zkg info file-extraction
zkg list
```

Installation changes manager state and can require dependency/build actions.
Review its prompts and tests. This guide's container tests mounted the pinned
upstream scripts read-only rather than running `zkg install`; manager-based
installation is source-documented, not claimed as a tested NAS operation.

The current manager reference says installation marks a package loaded.
`zkg load file-extraction` explicitly registers an installed package if needed.
Registration still does not mean every later Zeek invocation loads it.
Passing `packages` loads the whole managed collection; explicitly selecting a
policy selects that policy and its dependencies.

## Loading the case profiles

The [runbook](RUNBOOK.md) uses these files:

- `policies/package-all.zeek`: requires the reviewed package to resolve as
  `file-extraction` in Zeek's script path.
- `policies/builtin-all.zeek`: requires only the policy shipped with Zeek.

Check parsing in the intended runtime:

```bash
zeek -a ./policies/builtin-all.zeek
# Only when the third-party package is installed and resolvable:
zeek -a ./policies/package-all.zeek
```

`-a` checks parsing without capture analysis. Do not replace `ZEEKPATH` with
only the package directory: doing so can hide standard scripts. Use the
manager's reviewed environment configuration or an explicit, understood mount.

## NAS and storage

Record which host directory is mounted at the container's input/output paths,
its permissions, and whether output persists after the container exits.
`/analysis` is a path name, not proof of a persistent mount. Diagnose specific
ownership or mount-mode problems rather than making directories world-writable.
No package install, service restart, persistent load, or NAS change is performed
by opening this documentation.
