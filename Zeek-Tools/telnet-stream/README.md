# The CyberForge | Telnet Stream Inspector

**A readable first look at the client side of a Telnet capture.**

| Package | Runtime | Selection | Network requests |
| :--- | :--- | :--- | :--- |
| `0.3.0` · MIT | Zeek · tested on `9.0.1` | Originator payload to TCP/23 | None made by this script |

The Telnet Stream Inspector collects the originator-side bytes Zeek delivers
for TCP connections to port 23 and writes an escaped text report. Each session
has a UID, endpoint information, kept-byte count, limit indicator, and the
number of missing bytes reported by Zeek after the session was admitted.

It is a useful starting point when you want to inspect typed input without
opening every packet. Telnet negotiation bytes and editing keystrokes remain
visible in the report. For responder output and derived input-line logs, use
the separate CyberForge Telnet Investigator package.

![Synthetic stream-inspector output](assets/screenshots/demo-stream.png)

*Snapshot rendered from an actual Zeek 9.0.1 run using the included synthetic
fixture. All identities and payload strings are demonstration data.*

## Start here

- [Installation and explicit loading](INSTALL.md)
- [Usage, real captures, and configurable limits](USAGE.md)
- [Report reference and interpretation](docs/OUTPUT.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Validation and repeatable tests](docs/VALIDATION.md)
- [Sources and provenance](docs/SOURCES.md)
- [Changes](CHANGELOG.md) and [MIT licence](LICENSE)

## Try the synthetic example

Start in **this tool's directory** with Zeek on your path. Python 3 is needed
only for generating this example and running the tests.

```bash
tool_dir="$(pwd -P)"
run_dir="$(mktemp -d "${TMPDIR:-/tmp}/cf-telnet-stream.XXXXXXXX")"
python3 tests/fixtures.py "$run_dir/demo.pcap"
(
    umask 077
    cd "$run_dir" || exit 1
    zeek -r demo.pcap "$tool_dir/cyberforge-telnet-stream.zeek"
)
cat "$run_dir/cf_telnet_stream.txt"
```

The fixture generator writes packets to a file. It sends no traffic and
executes none of the text represented in those packets. The example includes
the fake input `DEMO_ONLY`, basic editing bytes, and a trailing `whoami` without
a newline. The resulting report keeps **76 client bytes** for one session.
The [text transcript](examples/demo-output.txt) is included beside the generator.

For Docker use, follow the complete [container example](INSTALL.md#docker).

## What the tool writes

`cf_telnet_stream.txt` appears in the current working directory by default.
It contains one section for each admitted session, followed by run totals.
The report is opened for writing at startup, so an existing report at the same
path is overwritten. Use a fresh output directory for every run.

Zeek may also write its usual logs. The script does not install packages or
alter persistent Zeek configuration. It runs only when explicitly loaded.

## Defaults

| Setting | Default | Meaning |
| :--- | ---: | :--- |
| `CyberForgeTelnetStream::max_bytes_per_session` | `65536` | Maximum raw client bytes retained for each admitted session |
| `CyberForgeTelnetStream::max_sessions` | `1000` | Maximum sessions admitted across the whole run |
| `CyberForgeTelnetStream::output_path` | `cf_telnet_stream.txt` | Report path, relative to the run directory unless absolute |

The byte cap is exact even if a delivered chunk crosses it. Completed session
state is released. Reaching the session cap emits a warning; later sessions
are omitted and skipped payload chunks are counted. These are deliberate
coverage limits; increase them explicitly when your investigation requires it.

## Reading the result responsibly

- Originator/responder direction follows Zeek's connection model. Partial or
  unusual captures can complicate the assumption that the originator is the client.
- Any TCP/23 content can be selected; this script does not verify the protocol.
- The report concatenates the observed client bytes. Check gap and limit
  indicators before treating adjacent displayed bytes as continuous input.
- Zero reported gaps or an unset limit indicator does not establish that a
  capture is complete. Missing beginnings, endings, or unseen traffic remain possible.
- This is an escaped payload view, not a command parser or terminal emulator.
  It cannot prove that an input line was executed, identify the operator, or
  decrypt encrypted traffic.
- Reports can contain plaintext credentials. Preserve the original capture
  and keep case output separate from the public tool package.

## Package contents

```text
telnet-stream/
|-- cyberforge-telnet-stream.zeek
|-- README.md / INSTALL.md / USAGE.md / CHANGELOG.md / LICENSE
|-- .gitignore / PACKAGE.sha256
|-- docs/
|   |-- OUTPUT.md / TROUBLESHOOTING.md / VALIDATION.md / SOURCES.md
|   `-- validation-summary.json
|-- examples/
|   |-- limits.zeek
|   `-- demo-output.txt
|-- assets/screenshots/
|   `-- README.md / provenance.json / demo-stream.png
`-- tests/
    `-- run-tests.py / fixtures.py / support.py
```

## Development

```bash
python3 tests/run-tests.py
# Or, after deliberately downloading the image:
python3 tests/run-tests.py --docker zeek/zeek:9.0.1
```

The tests generate synthetic captures, process them offline, check the
resulting report, and clean their temporary output. This package passed **17
tests** on Zeek 9.0.1; see [validation](docs/VALIDATION.md). This package is part of CyberForge Zeek Tools and Cheat-Sheets. Package
versions are independent; see the [version index](../../docs/VERSIONS.md).

[Tools index](../README.md) · [Repository home](../../README.md)
