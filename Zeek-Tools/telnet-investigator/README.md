# The CyberForge | Telnet Investigator

**Follow the conversation, inspect the input, and keep the session context.**

| Package | Runtime | Selection | Network requests |
| :--- | :--- | :--- | :--- |
| `0.2.0` · MIT | Zeek · tested on `9.0.1` | Both directions of TCP/23 | None made by this script |

The Telnet Investigator processes an offline capture and produces three Zeek
log streams: delivered payload chunks, derived originator input lines, and
per-session summaries. A shared connection UID ties the views together and
allows correlation with `conn.log` from the same invocation.

The raw stream view retains Telnet control bytes. The input-line view removes
option negotiation and subnegotiation, handles basic backspace/delete editing,
and marks selected text using a configurable keyword pattern. Byte limits,
line truncation, and reported capture gaps remain visible in the output.

![Synthetic investigator input-line output](assets/screenshots/demo-input-lines.png)

*Snapshot rendered from an actual Zeek 9.0.1 run. The fixture contains only
invented identities and demonstration payload. `interesting` is a keyword
hint; `complete` records an observed line delimiter.*

## Start here

- [Installation and explicit loading](INSTALL.md)
- [Usage, review commands, JSON, and limits](USAGE.md)
- [Full log and field reference](docs/OUTPUT.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Validation and repeatable tests](docs/VALIDATION.md)
- [Sources and provenance](docs/SOURCES.md)
- [Changes](CHANGELOG.md) and [MIT licence](LICENSE)

## Try the synthetic example

Start in **this tool's directory**, with Zeek on your path. Python 3 is needed
for this example's fixture generator and the tests, rather than for the tool
at runtime.

```bash
tool_dir="$(pwd -P)"
run_dir="$(mktemp -d "${TMPDIR:-/tmp}/cf-telnet-investigator.XXXXXXXX")"
python3 tests/fixtures.py "$run_dir/demo.pcap"
(
    umask 077
    cd "$run_dir" || exit 1
    zeek -r demo.pcap "$tool_dir/cyberforge-telnet-investigator.zeek"
)
cat "$run_dir/cf_telnet_commands.log"
cat "$run_dir/cf_telnet_sessions.log"
```

The fixture sends no traffic and executes no represented input. The real
output contains six derived input lines: `lab-user`, `DEMO_ONLY`, `id`, `pwd`,
`curl https://example.invalid/demo`, and an unfinished `whoami`. It records
**76 retained client bytes** and **50 retained server bytes** for one session.
The [example transcript](examples/demo-output.txt) includes the observed results.

For Docker use, follow the complete [container example](INSTALL.md#docker).

## The three output views

| Default file | What it provides |
| :--- | :--- |
| `cf_telnet_stream.log` | Raw delivered chunks, direction, sequence position, and kept-byte count |
| `cf_telnet_commands.log` | Derived originator input lines, keyword hint, delimiter/truncation/gap indicators, and flush reason |
| `cf_telnet_sessions.log` | Retained byte totals, byte-cap indicators, gap-byte totals, and state-finalisation reason |

The historic filename `commands` is retained, but a row means **observed input**.
It can be a username, password, shell text, or other data. It does not prove
successful authentication, command execution, or malicious activity.

Logs are created lazily when their first record is written. An empty or
nonmatching capture may produce none of these files; a server-only session
can produce stream and session logs without an input-line log. Zeek may also
write its normal logs. Use a new output directory for every invocation.

## Defaults

| Setting | Default | Meaning |
| :--- | ---: | :--- |
| `CyberForgeTelnet::max_bytes_per_direction` | `131072` | Retained raw payload bytes per direction, per admitted session |
| `CyberForgeTelnet::max_line_length` | `4096` | Retained ASCII bytes in one derived input line |
| `CyberForgeTelnet::max_sessions` | `1000` | Maximum admitted sessions over the whole run |

`CyberForgeTelnet::interesting_input` is a redefinable pattern. Its default
matches selected administration and transfer-tool substrings after lowercasing
the derived input. It intentionally makes no verdict about that input.

## Interpretation and boundaries

- Selection is by TCP destination port 23, without protocol confirmation.
  Direction follows Zeek's originator/responder model; partial captures can
  complicate the client/server interpretation.
- The line normaliser handles a small ASCII-oriented subset of Telnet and
  editing behaviour. It does not emulate a terminal, shell, ANSI control
  sequences, cursor movement, negotiated encodings, or binary mode.
- A detected client gap flushes the current fragment and marks the next one
  until a delimiter arrives. Missing traffic that Zeek cannot detect remains
  outside those flags. Zero reported gaps does not establish completeness.
- `complete=T` means a CR or LF delimiter was observed. Always read it together
  with `truncated` and `gap_affected`.
- Byte and session limits deliberately omit data. A warning or limit flag
  requires interpretation, even when Zeek exits successfully.
- Raw and derived logs may expose plaintext credentials. Preserve the capture
  as source evidence and keep private output out of the public tool package.

## Package contents

```text
telnet-investigator/
|-- cyberforge-telnet-investigator.zeek
|-- README.md / INSTALL.md / USAGE.md / CHANGELOG.md / LICENSE
|-- .gitignore / PACKAGE.sha256
|-- docs/
|   |-- OUTPUT.md / TROUBLESHOOTING.md / VALIDATION.md / SOURCES.md
|   `-- validation-summary.json
|-- examples/
|   |-- limits.zeek
|   `-- demo-output.txt
|-- assets/screenshots/
|   `-- README.md / provenance.json / demo-input-lines.png / demo-session-summary.png
`-- tests/
    `-- run-tests.py / fixtures.py / support.py
```

## Development

```bash
python3 tests/run-tests.py
# Or, after deliberately downloading the image:
python3 tests/run-tests.py --docker zeek/zeek:9.0.1
```

The tests generate synthetic captures, process them offline, inspect the
outputs, and clean their temporary directories. This package passed **29 tests**
on Zeek 9.0.1; see [validation](docs/VALIDATION.md). This package is part of CyberForge Zeek Tools and Cheat-Sheets. Package
versions are independent; see the [version index](../../docs/VERSIONS.md).

[Tools index](../README.md) · [Repository home](../../README.md)
