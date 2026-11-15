# Using the Telnet Stream Inspector

[Overview](README.md) · [Loading](INSTALL.md) · [Report reference](docs/OUTPUT.md)

## A real offline capture

Start in this tool's directory. Replace the capture path with a capture you
are authorised to inspect:

```bash
tool_dir="$(pwd -P)"
capture="/absolute/path/to/capture.pcap"
run_dir="$(mktemp -d "${TMPDIR:-/tmp}/cf-telnet-stream.XXXXXXXX")"
(
    umask 077
    cd "$run_dir" || exit 1
    zeek -r "$capture" "$tool_dir/cyberforge-telnet-stream.zeek"
)
cat "$run_dir/cf_telnet_stream.txt"
```

The script reads originator payload for TCP destination port 23. It does not
capture live traffic or edit the input file. Keep the report and Zeek logs as
derived analysis output; preserve and hash the source capture separately.

## Change the limits

All settings are namespaced. For a case needing up to 128 KiB of client data
for each of the first 100 admitted sessions:

```bash
zeek -r "$capture" "$tool_dir/cyberforge-telnet-stream.zeek" \
    CyberForgeTelnetStream::max_bytes_per_session=131072 \
    CyberForgeTelnetStream::max_sessions=100
```

Run this from a fresh output directory. The session limit counts admitted
connections for the **whole invocation**. Finishing a session does not free
an admission slot for a later connection. A connection is admitted only when
Zeek delivers selected originator payload, so a server-only session is absent.

Both numeric settings must be positive. A larger cap can increase memory use
and report size; Zeek itself has additional reassembly and analysis overhead.
The default maximum retained raw payload is approximately 62.5 MiB if all
1,000 admitted sessions simultaneously reach their individual cap. Escaping
can expand the report beyond the retained raw-byte volume.

A configuration-file alternative is included in [examples/limits.zeek](examples/limits.zeek):

```bash
zeek -r "$capture" "$tool_dir/cyberforge-telnet-stream.zeek" \
    "$tool_dir/examples/limits.zeek"
```

## Change the report name

```bash
zeek -r "$capture" "$tool_dir/cyberforge-telnet-stream.zeek" \
    CyberForgeTelnetStream::output_path=telnet-review.txt
```

For a name containing spaces, quote the whole shell argument:

```bash
zeek -r "$capture" "$tool_dir/cyberforge-telnet-stream.zeek" \
    'CyberForgeTelnetStream::output_path=telnet review.txt'
```

Do not include literal double quotes inside the value passed through Zeek's
command-line assignment. In a `.zeek` configuration file, normal string
literal syntax does use quotes, as shown in the supplied example. The parent
directory must already exist and be writable. An existing output path is
overwritten when the script opens it.

## Docker with a real capture

Set the same `tool_dir`, `capture`, and a new `run_dir` as above. This example
mounts the single source capture read-only:

```bash
docker run --rm --network none \
    --user "$(id -u):$(id -g)" \
    -v "$tool_dir:/tool:ro" \
    -v "$capture:/input/capture.pcap:ro" \
    -v "$run_dir:/work" -w /work \
    zeek/zeek:9.0.1 \
    zeek -r /input/capture.pcap /tool/cyberforge-telnet-stream.zeek
```

The source file must exist before starting the container. A `.pcapng` file
supported by the runtime can also be read; the synthetic regression suite
generates classic `.pcap` files only.

## Checksums

The examples retain Zeek's default checksum verification. If your capture
has known checksum-offload artefacts and that is why packets are rejected,
record the reason for using `-C`:

```bash
zeek -C -r "$capture" "$tool_dir/cyberforge-telnet-stream.zeek"
```

`-C` skips checksum verification. It does not repair packets or establish
capture integrity. The supplied regression captures have valid checksums and
were processed without this option.

## Review and correlate

Search the report for a session UID, then use that UID to correlate with
`conn.log` from the **same run**. UIDs may differ between separate invocations.
Sections follow session-finalisation order; do not treat their position as a
global chronological ordering.

`CLIENT_LIMITED: T` means additional delivered bytes were omitted. An exact
cap-sized payload without observed excess leaves that indicator `F`.
`CLIENT_GAP_BYTES` counts gaps reported after admission; it cannot describe
traffic that Zeek never observed. See the [report reference](docs/OUTPUT.md).

## Side effects and exit status

Zeek creates the configured report and its normal logs in the run directory.
The script enables originator TCP/23 content delivery for this invocation and
keeps bounded per-session payload state. It starts no external commands and
adds no external requests of its own. Other scripts deliberately loaded in
the same Zeek invocation can have their own behaviour.

Zeek supplies the process exit status. Invalid limits or input/output errors
can make the run fail. A session-limit warning does **not** make the process
exit unsuccessfully, so also inspect the warning and run totals. Keep stderr
and any `reporter.log` with your analysis record.
