# The CyberForge | Zeek Cheat-Sheets

**Focused walkthroughs with commands, recorded results, and visible limits.**

[Repository home](../README.md) · [Tools](../Zeek-Tools/README.md) · [Versions](../docs/VERSIONS.md)

## Guide index

| Guide | Version | Covers | Recorded validation |
| :--- | :--- | :--- | :--- |
| [Zeek File Extraction](zeek-file-extraction/README.md) | `0.2.0` | Package and built-in policies, loading, output paths, bounded recovery, and verification | 12 synthetic cases on Zeek 9.0.1 |

Start with the [Docker demonstration](zeek-file-extraction/DOCKER_DEMO.md),
[quick reference](zeek-file-extraction/QUICK_REFERENCE.md), or
[investigation runbook](zeek-file-extraction/RUNBOOK.md).

The extraction guide includes two original loadable case profiles, a benign
capture generator, tests, source references, result images, and provenance.
The third-party extraction package is a separately prepared dependency;
its source is not bundled in this repository.

## How to read a guide

Each guide distinguishes historical lab observations, fresh local execution,
and source-checked operations that have not been deployed in the target
environment. A synthetic pass supports the recorded sample and settings;
it does not establish deployment, full capture visibility, or safe recovered
content. Open the guide's validation record for exact scope.

```text
Zeek-Cheat-Sheets/
|-- README.md
`-- zeek-file-extraction/
```

Guide versions are independent of tool versions. The
[package catalogue](../catalog.json) and [version index](../docs/VERSIONS.md)
keep the collection discoverable. Use [Adding content](../docs/ADDING_TOOLS.md)
when introducing another guide, and keep private case evidence outside the
public tree.
