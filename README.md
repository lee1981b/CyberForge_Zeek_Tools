<div align="center">
  <img src="assets/cyberforge-zeek-banner.png" width="1200" alt="The CyberForge — Zeek Tools and Cheat-Sheets; blue and purple circuit artwork with a forge emblem">
  <p><strong>Practical tools. Repeatable investigations. Evidence you can check.</strong></p>
  <p><a href="#package-index">Package index</a> &middot; <a href="#quick-start">Quick start</a> &middot; <a href="Zeek-Tools/README.md">Tools</a> &middot; <a href="Zeek-Cheat-Sheets/README.md">Cheat-sheets</a> &middot; <a href="Zeek-Scripts/README.md">Scripts</a> &middot; <a href="docs/VERSIONS.md">Versions</a></p>
</div>

# The CyberForge | Zeek Tools and Cheat-Sheets

A growing collection built around practical Zeek and DFIR investigations:
small utilities, focused analysis tools, and guides that show what was run,
what the output means, and where the evidence ends.

Start with a timestamp, inspect a Telnet conversation, or work through a
known-file extraction. Each package has its own purpose, version,
dependencies, usage instructions, and validation record. Choose the package
that answers your investigation question and load it deliberately.

This is an independent community project by **The CyberForge / lee1981b**.
It is not an official Zeek Project distribution. Nothing in the collection
is automatically installed or loaded into Zeek.

## Explore the collection

| Area | What belongs here | Open |
| :--- | :--- | :--- |
| **Zeek-Tools** | Packaged utilities and investigation tools, including `epochutc` and both Telnet tools | [Tools index](Zeek-Tools/README.md) |
| **Zeek-Cheat-Sheets** | Focused walkthroughs, loadable example profiles, and reproducible demonstrations | [Cheat-sheet index](Zeek-Cheat-Sheets/README.md) |
| **Zeek-Scripts** | A reserved home for future reviewed standalone policies; currently documentation only | [Script index](Zeek-Scripts/README.md) |

## Package index

| Package | Version | Purpose | Runtime / recorded validation |
| :--- | :--- | :--- | :--- |
| [epochutc](Zeek-Tools/epochutc/README.md) | `1.0.0` | Convert Unix epoch seconds, including fractions, to UTC | Bash + GNU date; 93 regression checks |
| [Telnet Investigator](Zeek-Tools/telnet-investigator/README.md) | `0.2.0` | Inspect both directions, derived input lines, and session context | Zeek 9.0.1; 29 synthetic tests |
| [Telnet Stream Inspector](Zeek-Tools/telnet-stream/README.md) | `0.3.0` | Read originator payload in an escaped text report | Zeek 9.0.1; 17 synthetic tests |
| [Zeek File Extraction](Zeek-Cheat-Sheets/zeek-file-extraction/README.md) | `0.2.0` | Compare package and built-in extraction, then verify recovered bytes | Zeek 9.0.1; 12 synthetic tests |

Versions belong to individual packages. The [version index](docs/VERSIONS.md)
explains the policy; [catalog.json](catalog.json) is the machine-readable
inventory. A version shown here is not a claim that a matching GitHub release
or signed tag has been published. See [testing and scope](docs/TESTING.md).

## Quick start

From a checkout of this repository:

```bash
# Try epochutc without installing it. Requires Bash and GNU date.
bash Zeek-Tools/epochutc/epochutc.sh 1762865412.453821
```

```text
2025-11-11 12:50:12.453821 UTC
```

For per-user installation and timestamp streams, follow the
[installation](Zeek-Tools/epochutc/INSTALL.md) and
[usage](Zeek-Tools/epochutc/USAGE.md) guides. Zeek is not required for `epochutc`.

For capture analysis, start with the package that fits the task:

- **Read client-side Telnet bytes:** [Stream Inspector example](Zeek-Tools/telnet-stream/README.md#try-the-synthetic-example).
- **Review both directions and input lines:** [Investigator example](Zeek-Tools/telnet-investigator/README.md#try-the-synthetic-example).
- **Recover and verify a harmless known file:** [File-extraction Docker demonstration](Zeek-Cheat-Sheets/zeek-file-extraction/DOCKER_DEMO.md).

The synthetic examples generate their own demonstration traffic in a file;
they do not transmit packets or execute the represented input. The Telnet
tools select TCP destination port 23, which is a selection rule rather than
protocol confirmation. Capture-derived output can contain plaintext credentials.

## What the results establish

The guides separate observed output, source-led explanations, and untested
operating contexts. A successful synthetic test supports that sample and
configuration. It does not establish complete capture visibility, safe
recovered content, command execution, or deployment on another environment.

Keep original evidence separate from derived output, use fresh run directories,
and review gap, cutoff, and limit indicators. [Security and evidence handling](SECURITY.md)
covers the shared boundaries; each package documents its specific behaviour.

## Repository layout

```text
CyberForge_Zeek_Tools/
|-- README.md / CHANGELOG.md / CONTRIBUTING.md / SECURITY.md / LICENSE
|-- catalog.json
|-- Zeek-Tools/
|   |-- README.md
|   |-- epochutc/
|   |-- telnet-investigator/
|   `-- telnet-stream/
|-- Zeek-Cheat-Sheets/
|   |-- README.md
|   `-- zeek-file-extraction/
|-- Zeek-Scripts/
|   |-- README.md
|   `-- future-reviewed-scripts/README.md
|-- assets/                    # Local blue/purple banner and design notes
|-- docs/                      # Maintenance, versions, testing, and references
|-- tests/                     # Repository checks and suite entry points
`-- .github/workflows/tests.yml
```

## Contribute and maintain

```bash
# Offline repository checks and epochutc regression suite.
bash tests/run-tests.sh
```

The [testing guide](docs/TESTING.md) covers the full offline Zeek comparison
suite and its explicitly prepared dependencies. Read
[Contributing](CONTRIBUTING.md) and [Adding content](docs/ADDING_TOOLS.md)
before extending the collection. Use the [maintainer workflow](docs/PUBLISHING.md)
for reviewed, signed Git updates.

Code, documentation, and project artwork use the [MIT licence](LICENSE)
unless a file states otherwise. Upstream code retains its own licence and
attribution; no upstream extraction package is bundled here.

---

<div align="center"><strong>The CyberForge</strong><br>Built from investigation needs. Shared with commands, context, and verifiable results.</div>
