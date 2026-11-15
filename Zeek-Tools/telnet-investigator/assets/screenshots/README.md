# Investigator snapshots

[Tool overview](../../README.md) · [Text transcript](../../examples/demo-output.txt)

These images were rendered locally on 15 November 2026 from actual Zeek
**9.0.1** output using the packaged `0.2.0` script and included synthetic
fixture. They present selected fields from the recorded run, rather than
reproducing the maintainer's earlier NAS terminal screenshots.

| Image | Shows |
| :--- | :--- |
| `demo-input-lines.png` | Six observed input lines with interest, delimiter, truncation, and gap indicators |
| `demo-session-summary.png` | One session, both directional byte totals, gap and limit indicators, and the shared UID |

The bundled transcript contains the complete source logs used for these
views, including the raw stream log. The input-line image uses the actual
input and flags, with log field `complete` labelled **Delimiter seen** to
make its meaning clear. The session image takes its values directly from
the same run's session record.

All identities and payload strings are invented demonstration data. No
private case output, original lab screenshot, or external artwork is
included. These images are covered by the package's MIT licence.

The [snapshot provenance record](provenance.json) records SHA-256 values for
the images and original log files used to render them.

Rerun the synthetic example to reproduce the underlying behaviour. UIDs
can change between invocations, so keep related views from the same run.
