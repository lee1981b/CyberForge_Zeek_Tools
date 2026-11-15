# Validation record

[Overview](../README.md) · [Sources](SOURCES.md)

**Validation date:** 15 November 2026.<br>
**Package:** Telnet Investigator `0.2.0`.<br>
**Result:** **29 of 29 regression tests passed** on Zeek `9.0.1`.

The [machine-readable summary](validation-summary.json) records the result
and runtime identity. These tests exercised the packaged script locally;
they do not relabel earlier NAS screenshots as tests of this new version.

## Environment and method

- Official image: `zeek/zeek:9.0.1`, Linux/amd64.
- Repository digest: `zeek/zeek@sha256:524cb0ce29f26a6a954fb9c357a8f92b95812476d8240f0ece26617ace249dd0`.
- Runtime identification: `zeek version 9.0.1`.
- Synthetic Ethernet/IPv4 and Ethernet/IPv6 captures created with Python
  3.14.8 and its standard library. No fixture-generation dependency needed.
- Valid checksums; captures processed without `-C`.
- Containers had networking disabled, a read-only package mount, the invoking
  user's ID, and a separate writable output directory.
- No live capture, private PCAP, real credentials, external service, or NAS
  connection was used.

The capture generator writes packet data. The login and command-like strings
do not come from a running shell or an authenticated Telnet service.

## What the regression suite checks

| Area | Observed result |
| :--- | :--- |
| Synthetic demo | All three views; six expected input records; UID correlation and byte sums agree |
| Direction and selection | Both directions retained; other port ignored; server-only session has no commands |
| Empty capture | No custom records |
| Chunk boundaries | Split input and split IAC option negotiation reconstructed consistently |
| Telnet subnegotiation | Split subnegotiation and doubled IAC do not leak hidden negotiation text into derived input |
| Delimiters | CR, LF, CRLF, CR-NUL, and blank input handled as documented |
| Editing | Backspace, DEL, IAC EC, and IAC EL; retained prefix remains correct after overflow/backspace |
| Filtering | Non-ASCII/control bytes excluded from derived ASCII input but retained in the stream view |
| TSV tabs | Input tab escaped without breaking row structure |
| Unfinished input | Trailing fragment and one session record preserved at EOF |
| Line cap | Truncated prefix flagged; next line starts fresh |
| Directional byte caps | Exact kept counts, crossing-chunk cuts, partial-line flags, and later omission |
| Exact cap without excess | No cap-excess indicator without observed excess |
| Multiple sessions and total admission cap | Isolation retained; cap remains in effect after connection cleanup |
| Capture gaps | Client line split and affected fragments marked; server gap counted separately |
| Interest pattern | Case-insensitive substring hints, including the harmless `echo curl` example |
| IPv6 | Synthetic IPv6 session context logged |
| JSON mode | Parsed input-line fields and JSON booleans checked |
| Invalid configuration/input | Zero byte/line/session limits and a missing capture rejected |

## Repeat the checks

From this tool's directory:

```bash
python3 tests/run-tests.py
```

Or, with the image deliberately downloaded first:

```bash
docker pull zeek/zeek:9.0.1
python3 tests/run-tests.py --docker zeek/zeek:9.0.1
```

The test runner never pulls an image automatically. Its generated evidence
normally lives in temporary directories that are removed after completion.
For retention, name a **new** output directory:

```bash
python3 tests/run-tests.py --docker zeek/zeek:9.0.1 \
    --keep-results /absolute/path/to/new-investigator-test-results
```

Each retained case includes its capture, actual invocation, stdout/stderr,
and output logs. A summary records the test count and result. Existing result
directories are refused.

## Scope of the result

The evidence supports the listed behaviours on this tested source/runtime.
Other Zeek releases, native operating systems, NAS deployment, live or
clustered operation, large-capture performance, every encapsulation, and
every capture format were not validated. The fixture suite generates classic
`.pcap`, rather than `.pcapng`.

JSON tests establish the checked input-line fields, not fully reversible
binary payload encoding under every Zeek JSON string-escape policy. The line
normaliser is deliberately limited, as documented in the [log reference](OUTPUT.md).
No exhaustive Telnet implementation or full terminal reconstruction is claimed.

Snapshots and the transcript were made from a separate successful synthetic
demo run. Documentation checks, example configuration loading, and preserved
original-file hashes are kept in the separate packaging review. No public
repository change or release was made.
