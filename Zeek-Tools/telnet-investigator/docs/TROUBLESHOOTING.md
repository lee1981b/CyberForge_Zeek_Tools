# Troubleshooting the investigator

[Overview](../README.md) · [Usage](../USAGE.md) · [Log reference](OUTPUT.md)

| Symptom | Check | Next action |
| :--- | :--- | :--- |
| Zeek or the script is unavailable | Check runtime version and paths inside the intended host/container | Use the documented mount and explicit load path |
| No custom logs appear | Check whether the run used `-a`, had selected TCP/23 payload, or failed | Parse-only mode writes no records; inspect stderr and normal Zeek logs |
| Stream/session logs exist but commands log does not | Check whether any client input was delivered | Server-only payload or entirely filtered client controls can produce no derived input |
| Input includes usernames or passwords | Rows represent observed originator input | Handle the logs as sensitive derived case material |
| Some input is missing | Check byte/session caps, line truncation, gaps, direction, and port | Deliberately rerun with suitable limits and a fresh output directory |
| Line is marked `complete=T` but appears cut | Check `truncated` and `gap_affected` | A delimiter can be observed after part of a line was omitted |
| Input contains odd printable suffixes | Review the raw stream's controls and negotiated encoding | The normaliser does not emulate ANSI terminal behaviour |
| `interesting=T` looks harmless | Inspect the configured substring pattern | Treat it as a review hint and assess the complete evidence |
| A nonterminated line appears at EOF | Check `reason` and `complete` | The tool intentionally preserves unfinished input as a fragment |
| Gap totals are nonzero | Review `conn.log`, `weird.log`, raw chunks, and source capture | Treat affected reconstruction as partial; zero flags also do not prove completeness |
| `zeek-cut` cannot read the file | Check whether JSON output was selected | Use a JSON parser for JSON rows |
| Logs changed on a repeated run | Check whether the output directory was reused | Give every run its own directory and record configuration |
| Zeek exits successfully but later sessions are absent | Check stderr, `reporter.log`, admission count, and skipped chunks | Session-limit warnings can coexist with exit status zero |

Retain the exact invocation, Zeek version, script and capture hashes,
configuration, stderr, and outputs before comparing results. The packaged
version's [validation record](VALIDATION.md) is separate from historical NAS
screenshots and does not establish deployment on that environment.
