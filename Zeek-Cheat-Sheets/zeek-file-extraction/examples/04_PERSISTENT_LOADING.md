---
title: "Zeek File Extraction - Optional Persistent Loading"
project: "CyberForge Zeek Tools"
status: "reviewed-local"
version: "0.2.0"
updated: "2026-11-15"
tags: [cyberforge, zeek, file-extraction, dfir]
---

# Example 04 | Optional persistent loading

[Examples](README.md) · [Installation](../INSTALLATION.md)

The tested workflow uses explicit offline case profiles. Persistent loading
has a broader scope and is documented here as an optional configuration
pattern; it was not applied to the NAS or a live sensor.

Maintain an operator-owned policy outside the upstream package. An existing,
identified site `local.zeek` can load that policy with a relative directive:

```zeek
@load ./cyberforge-extraction
```

That directive assumes the reviewed `cyberforge-extraction.zeek` actually
exists alongside the loader. A standalone offline process would select the
site loader explicitly:

```bash
zeek -r /absolute/path/to/capture.pcap local
```

Inspect all other site loads before using this route. Registration with
`zkg load file-extraction` is a separate managed-collection decision; passing
`packages` can load other registered packages too.

Upstream identifies `config.zeek` as its intended package-customisation file.
Do not replace the package entry point, patch generated `packages.zeek`, or
assume every manual edit survives an upgrade. Site policies and case outputs
need an appropriate maintenance strategy.

For ZeekControl, separately review `FileExtractDir` and generated configuration;
they can influence the framework prefix. No deployment/restart commands are
part of this guide.

Before a persistent change, retain the affected configuration and its hash.
To roll back, restore that specific reviewed configuration or remove the
specific new load, then run a benign comparison in a fresh directory. A live
service's change/restart procedure belongs to its own operating workflow.
