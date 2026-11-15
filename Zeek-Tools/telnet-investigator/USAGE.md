# Using the Telnet Investigator

[Overview](README.md) · [Loading](INSTALL.md) · [Log reference](docs/OUTPUT.md)

## A real offline capture

Start in this tool's directory and set a capture path you are authorised to
inspect:

```bash
tool_dir="$(pwd -P)"
capture="/absolute/path/to/capture.pcap"
run_dir="$(mktemp -d "${TMPDIR:-/tmp}/cf-telnet-investigator.XXXXXXXX")"
(
    umask 077
    cd "$run_dir" || exit 1
    zeek -r "$capture" "$tool_dir/cyberforge-telnet-investigator.zeek"
)
```

The script selects reconstructed payload for both directions of connections
to TCP destination port 23. It does not edit the capture. Preserve and hash
the input separately, and treat these logs as derived evidence.

## Review the three views

For the default TSV format, these optional `zeek-cut` commands select useful
fields by name:

```bash
zeek-cut uid input interesting complete truncated gap_affected reason \
    < "$run_dir/cf_telnet_commands.log"
zeek-cut uid direction seq payload_bytes payload \
    < "$run_dir/cf_telnet_stream.log"
zeek-cut uid client_bytes server_bytes client_limited server_limited \
    client_gap_bytes server_gap_bytes end_reason \
    < "$run_dir/cf_telnet_sessions.log"
```

Check whether a file exists first: Zeek creates each custom log only when its
first record is written. A server-only session has no derived client input.
An empty or nonmatching capture can have none of the custom logs.

`T` and `F` are booleans in TSV output. Strings use Zeek's byte escaping,
including tabs and control bytes. Read output as data. Do not execute text
extracted from these logs.

Use the UID to compare stream chunks, derived input, the session summary,
and `conn.log` from the **same invocation**. UIDs can differ across reruns.
`ts` records the capture-time delivery or flush event, rather than a verified
key-press or command-execution time. Sequence values describe stream position;
they are not wall-clock timestamps.

## Configure the limits

From a new run directory:

```bash
zeek -r "$capture" "$tool_dir/cyberforge-telnet-investigator.zeek" \
    CyberForgeTelnet::max_bytes_per_direction=262144 \
    CyberForgeTelnet::max_line_length=8192 \
    CyberForgeTelnet::max_sessions=100
```

All limits must be positive. The byte cap applies independently to originator
and responder bytes, including negotiation and controls. The line cap applies
to retained ASCII input after the limited normalisation. `max_sessions` is a
total admission count for the whole run; completed sessions do not free new
admission slots.

A session can be admitted from either direction's selected payload. When the
session cap is reached, Zeek warns once and the final stdout message reports
the number of later payload chunks skipped. This is not a count of unique
omitted sessions. A successful exit status can coexist with this warning.

The defaults can retain up to 250 MiB of raw payload across the whole run
before log-encoding overhead. Stream rows are written incrementally, rather
than retaining all payload in script memory. Active line buffers and Zeek's
own connection/reassembly state still consume memory. These are coverage
controls, not a benchmarked performance guarantee.

The supplied configuration example also changes the keyword pattern:

```bash
zeek -r "$capture" "$tool_dir/cyberforge-telnet-investigator.zeek" \
    "$tool_dir/examples/limits.zeek"
```

Review [examples/limits.zeek](examples/limits.zeek) before loading it. The
pattern is applied to lowercased derived input, so use lowercase literals in
your own pattern. It matches substrings; `echo curl` can be marked interesting.

## JSON output

```bash
zeek -r "$capture" "$tool_dir/cyberforge-telnet-investigator.zeek" \
    LogAscii::use_json=T
```

This enables Zeek's JSON writer mode for all ASCII-writer logs in the
invocation, including normal Zeek logs. Filenames still end in `.log` and
each row is a JSON object. Use a JSON parser rather than `zeek-cut` for this
mode. The regression suite checks JSON input-line fields; binary payload
round-tripping under every JSON escape policy has not been established.
Use the source capture for byte-authoritative work.

## Docker with a real capture

Set `tool_dir`, `capture`, and a fresh `run_dir` as above. The capture must
already exist:

```bash
docker run --rm --network none \
    --user "$(id -u):$(id -g)" \
    -v "$tool_dir:/tool:ro" \
    -v "$capture:/input/capture.pcap:ro" \
    -v "$run_dir:/work" -w /work \
    zeek/zeek:9.0.1 \
    zeek -r /input/capture.pcap /tool/cyberforge-telnet-investigator.zeek
```

A `.pcapng` capture supported by the runtime may also be read. The supplied
synthetic suite generates classic `.pcap` files, so it does not establish
compatibility with every capture format or encapsulation.

## Checksums

Keep checksum verification enabled by default. For known checksum-offload
artefacts, record why you need `-C` before using it:

```bash
zeek -C -r "$capture" "$tool_dir/cyberforge-telnet-investigator.zeek"
```

That option skips checksum verification. It does not repair a capture or
establish its integrity. Regression captures have valid checksums and were
processed without `-C`.

## Side effects and exit status

The script enables both TCP/23 content-delivery directions for this Zeek
invocation and creates three log streams. It writes derived logs through
Zeek's normal logging framework, which can be affected by other deliberately
loaded policies. The script starts no external commands or external requests
of its own and changes no persistent Zeek settings.

Zeek supplies the process exit status. Invalid limits and capture/logging
errors can make a run fail; data-limit warnings can coexist with a successful
exit. Use a new directory each time and retain stderr, any `reporter.log`,
the capture/script hashes, version, and configuration with the case record.
