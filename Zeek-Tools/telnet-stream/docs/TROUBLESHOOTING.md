# Troubleshooting the stream inspector

[Overview](../README.md) · [Usage](../USAGE.md)

| Symptom | Check | Next action |
| :--- | :--- | :--- |
| `zeek` is unavailable | Run `zeek --version` in the intended host or container | Use a working Zeek installation or the documented Docker route |
| Script cannot be found | Check the full script path in the runtime's filesystem | Mount the package into the container and use its container path |
| Script parses but no output is created | Determine whether you used `-a` | Run with `-r` from a writable, fresh output directory |
| Report contains only header and totals | Inspect `conn.log`, selected port, direction, and packet checksums | Confirm there is visible originator payload to TCP/23 |
| Server response is missing | This tool collects originator bytes only | Use the separate investigator for both directions |
| Payload contains `\xff`, `\x08`, or `\x0d` | These are escaped observed bytes | Inspect them as data; the report is not terminal output |
| Report stops at exactly the byte cap | Check `CLIENT_LIMITED` | Deliberately increase the cap and use a new output directory if needed |
| Later sessions are absent | Check stderr, `reporter.log`, and the admission total | Increase `max_sessions` for a separate run if required |
| Input appears joined around missing data | Check `CLIENT_GAP_BYTES` | Return to the capture; the text view does not represent missing-byte positions |
| Cannot open report | Check output path, its parent directory, and permissions | Use a writable directory; the script does not create missing parent directories |
| A previous report changed | Check whether the same output path was reused | Give each analysis a separate directory |

Record the actual Zeek version, command, capture hash, script hash,
configuration, stderr, and resulting output before comparing two runs.
The [validation record](VALIDATION.md) states what was exercised locally.
