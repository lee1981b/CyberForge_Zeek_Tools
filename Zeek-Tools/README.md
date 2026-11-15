# The CyberForge | Zeek Tools

**Small utilities and focused investigation tools, each with a clear job.**

[Repository home](../README.md) · [Cheat-sheets](../Zeek-Cheat-Sheets/README.md) · [Versions](../docs/VERSIONS.md)

## Tool index

| Tool | Version | Choose it when | Output / requirements |
| :--- | :--- | :--- | :--- |
| [epochutc](epochutc/README.md) | `1.0.0` | You need readable UTC from copied epoch timestamps or a timestamp stream | Text to stdout; Bash + GNU date |
| [Telnet Investigator](telnet-investigator/README.md) | `0.2.0` | You need both directions, derived input lines, and session context | Three Zeek log streams; tested on Zeek 9.0.1 |
| [Telnet Stream Inspector](telnet-stream/README.md) | `0.3.0` | You want a readable originator-payload view with minimal output | One escaped text report; tested on Zeek 9.0.1 |

## Start with one tool

From the repository root, `epochutc` can be used without installation:

```bash
bash Zeek-Tools/epochutc/epochutc.sh 1762865412.453821
```

For the Telnet tools, open the selected tool's README and use its synthetic
example or loading guide. They process offline captures when explicitly
selected. Both use TCP destination port 23; the investigator adds a structured
view of both directions, while the stream inspector retains raw client-side
editing and negotiation bytes in its escaped report.

Observed input can include usernames and passwords. Derived input lines and
keyword flags do not prove shell execution or malicious activity. See each
tool's output reference before interpreting the records.

## What each package includes

Each directory contains the actual implementation, README, installation or
loading instructions, usage guidance, and licence. The Telnet tools also
include output references, synthetic fixtures, regression tests, result
snapshots, and validation summaries. `epochutc`'s 93-check regression suite
lives in the repository's root `tests` directory.

Package hashes are recorded in each tool's `PACKAGE.sha256`. The shared
[repository checks](../docs/TESTING.md) verify those manifests, documentation
links, and the version inventory. Runtime source versions are unchanged by
the repository layout migration.

```text
Zeek-Tools/
|-- README.md
|-- epochutc/
|-- telnet-investigator/
`-- telnet-stream/
```

Only deliberately reviewed packages belong here. A collected script does not
become a supported tool by being copied into the public tree. Follow
[Adding content](../docs/ADDING_TOOLS.md) for sources, licences, documentation,
and tests. Standalone policies have a separate [script area](../Zeek-Scripts/README.md).
