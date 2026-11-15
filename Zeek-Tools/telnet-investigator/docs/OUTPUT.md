# Investigator log reference

[Overview](../README.md) · [Usage](../USAGE.md)

All three streams use Zeek's logging framework. Default output is TSV with
header rows; optional JSON is described in [Usage](../USAGE.md#json-output).
A file is created when its first record is logged. Filenames can be affected
by other logging policies loaded into the same invocation.

## Common fields

| Field | Type | Meaning |
| :--- | :--- | :--- |
| `ts` | `time` | Capture-time event at chunk delivery, line flush, or session finalisation |
| `uid` | `string` | Connection UID for joining logs from this invocation |
| `id.orig_h`, `id.orig_p` | `addr`, `port` | Originator endpoint |
| `id.resp_h`, `id.resp_p` | `addr`, `port` | Responder endpoint; selected destination port is TCP/23 |

The originator is conventionally described as the client in this package.
Partial captures and Zeek's connection-role interpretation can complicate
that assumption. A UID correlates records; it does not identify a human.

## `cf_telnet_stream.log`

One row contains one kept portion of a delivered, reconstructed TCP chunk.
This is a chunk log, not a packet log. Retransmissions, capture holes, and
reassembly affect what the scripting layer sees.

| Additional field | Type | Meaning |
| :--- | :--- | :--- |
| `direction` | `string` | `client_to_server` or `server_to_client` |
| `seq` | `count` | Sequence position supplied by Zeek for the first byte of this chunk |
| `payload_bytes` | `count` | Number of raw bytes kept in this row, before log escaping |
| `payload` | `string` | Kept payload, including negotiation and control bytes |

The last retained chunk can be shorter than the delivered chunk because of
the per-direction byte cap. Chunks after exhaustion are omitted. Compare
the session's byte-limit and gap indicators before assuming continuity.

## `cf_telnet_commands.log`

The historic name is retained for compatibility with the experimental
script. A row is a **derived originator input line or fragment**, which may
contain a username or password. It is not evidence of shell execution.

| Additional field | Type | Meaning |
| :--- | :--- | :--- |
| `input` | `string` | Retained ASCII text and tabs after limited Telnet/editing normalisation |
| `interesting` | `bool` | Lowercased retained input matched the configured substring pattern |
| `complete` | `bool` | A CR or LF delimiter was observed for this fragment |
| `truncated` | `bool` | The line exceeded the retained-line cap, or an unfinished retained line was cut by the byte cap |
| `gap_affected` | `bool` | A detected client gap interrupted this fragment or preceded its start without an intervening delimiter |
| `reason` | `string` | Why the retained fragment was written, as below |

| `reason` | Meaning |
| :--- | :--- |
| `delimiter` | CR or LF observed; `complete=T` |
| `capture_gap` | Current fragment flushed at a reported client gap; `complete=F` |
| `byte_limit` | Partial line flushed when observed excess crossed the byte cap; `complete=F` |
| `connection_state_remove` | Remaining fragment flushed when Zeek removed connection state; `complete=F` |
| `shutdown` | Remaining fragment flushed by the tool's shutdown fallback; `complete=F` |

Blank input is normally omitted. A truncated line whose retained text was
subsequently erased can still produce a flagged record. `complete=T` can
coexist with `truncated=T` or `gap_affected=T`; the flags answer different
questions. A keyword absent from a truncated portion cannot be matched.

### Normalisation performed

- Removes IAC option commands and subnegotiation from the derived input view,
  preserving decoder state across delivered chunks.
- Treats CR or LF as a delimiter. CRLF does not produce an extra blank record;
  a NUL following CR is filtered as a nonprintable byte.
- Applies backspace, DEL, Telnet IAC EC, and IAC EL to the retained line.
  Omitted overflow bytes are counted so backspace cannot erase the wrong
  character from the retained prefix. A prior truncation remains flagged.
- Retains printable ASCII and tabs; other bytes are excluded from this view.
  The raw stream log retains their kept bytes.
- Flushes rather than joining fragments over a detected client gap, resets
  negotiation state, and marks the next fragment until a delimiter is seen.

This is not full Telnet negotiation, binary-mode decoding, terminal
emulation, UTF-8 reconstruction, cursor tracking, or shell parsing. An ANSI
escape can be filtered while its printable suffix remains visible. Compare
the raw stream and capture whenever that distinction matters.

## `cf_telnet_sessions.log`

One row describes each admitted session when the script finalises its state.
It covers only the payload delivered to and retained by this tool.

| Additional field | Type | Meaning |
| :--- | :--- | :--- |
| `client_bytes`, `server_bytes` | `count` | Retained raw bytes per direction, including Telnet controls |
| `client_limited`, `server_limited` | `bool` | Observed delivered bytes were omitted by that direction's byte cap |
| `client_gap_bytes`, `server_gap_bytes` | `count` | Missing bytes reported by Zeek while admitted state existed |
| `end_reason` | `string` | `connection_state_remove` or `shutdown`; not proof of a normal TCP close |

Within one run, the retained payload-byte sum for each UID and direction
matches the corresponding session byte total. These are not total on-wire
bytes, packet counts, complete capture sizes, or unique human keystrokes.
An exact cap-sized payload without observed excess leaves its limit flag `F`.

Zero reported gaps does not establish completeness. Gaps before admission,
missing capture beginnings/endings, and traffic outside the sensor's view can
be absent from these counters.

## Synthetic example

The included [transcript](../examples/demo-output.txt) contains six input rows
and a single session summary. The unfinished final input has `complete=F`.
The byte totals are **76 client** and **50 server**; neither cap was reached.

![Synthetic session summary](../assets/screenshots/demo-session-summary.png)

The snapshot is a selected-field rendering of actual output, rather than a
reproduction of the maintainer's original NAS screenshots. The fixture is
generated locally and the output UIDs may change on rerun.
