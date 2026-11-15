# Stream report reference

[Overview](../README.md) · [Usage](../USAGE.md)

The default output is `cf_telnet_stream.txt`. It is a human-readable text
report, with one session section and an escaped payload line per admitted
connection. The script writes the section when Zeek removes connection state,
or uses its shutdown fallback for remaining state.

| Item | Interpretation |
| :--- | :--- |
| `TELNET UID` | Zeek connection UID for correlation within this invocation |
| `CONNECTION` | Originator address/port followed by responder address/port |
| `FIRST_OBSERVED_TS` | Capture-time timestamp of the first selected payload delivered to this script |
| `CLIENT_BYTES_KEPT` | Raw payload bytes retained, before printable escaping |
| `CLIENT_LIMITED` | `T` if delivered bytes were omitted by the byte cap; otherwise `F` |
| `CLIENT_GAP_BYTES` | Missing originator bytes reported through `content_gap` while this session state existed |
| `FINISH_REASON` | `connection_state_remove` or `shutdown`; a state-finalisation reason, not a claim that the network session ended normally |
| `PAYLOAD` | Observed originator bytes concatenated and escaped for display |
| `ADMITTED_SESSIONS` | Total connections admitted across this run |
| `SKIPPED_PAYLOAD_CHUNKS` | Delivered client chunks omitted because no admission slots remained; this is not a unique-session count |

## Example

The included synthetic run has one admitted session, **76** retained client
bytes, zero reported gaps, and no byte-limit truncation. The complete
[transcript](../examples/demo-output.txt) and [snapshot](../assets/screenshots/demo-stream.png)
come from actual output. Connection UIDs are runtime-generated and need not
match on a rerun.

In the payload, `pwX\x08d` represents the bytes that a simple terminal might
render as `pwd`. The inspector deliberately leaves those bytes visible.
`\xff` introduces Telnet negotiation bytes. Literal backslashes are escaped
by `escape_string`, which keeps them distinguishable from displayed byte
escape sequences.

## Gaps, timing, and completeness

The payload line does not insert a placeholder at each missing range. A
nonzero gap total therefore warns that adjacent displayed bytes may have
been separated by unseen bytes. Use the original capture and Zeek's stream
events for positional analysis; the separate investigator preserves chunk
sequence information in a structured log.

Gaps before admission, missing initial or final packets, and traffic outside
the capture's visibility may not appear in this counter. A `0` gap count and
`CLIENT_LIMITED: F` describe these recorded checks only.

`FIRST_OBSERVED_TS` is not the time a person pressed a key. It is based on
when Zeek delivered selected reconstructed payload in the capture timeline.
Reassembly and capture quality affect the result. Report sections are not
sorted by this timestamp.

## Empty and server-only captures

The report is still created with a header and run totals when no selected
client payload is delivered. A TCP handshake or server-only payload does
not create a session section. Check the capture, TCP port, checksum handling,
and normal Zeek logs before interpreting an empty report.
