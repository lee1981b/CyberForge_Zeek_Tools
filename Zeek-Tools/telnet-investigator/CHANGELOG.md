# Changelog

## 0.2.0 — 15 November 2026 — local packaged version

- Packaged the maintainer's V0.1 experimental investigator as a standalone tool.
- Retained its three default log filenames and existing field meanings,
  with documentation clarifying that derived input does not prove execution.
- Added `gap_affected` and `reason` input fields and gap-byte/end-reason
  session fields. Consumers should select fields by name.
- Preserved exact per-direction payload caps and configurable line limits.
- Added a total session-admission cap with a visible warning and skipped-chunk total.
- Corrected backspace handling after retained-line overflow.
- Added Telnet erase-character/erase-line handling and documented ASCII limits.
- Split input at detected client gaps instead of silently joining fragments.
- Marked partial input cut by the payload cap and retained a shutdown fallback.
- Made the interest pattern configurable while preserving its review-hint role.
- Added guides, log reference, provenance, synthetic examples, three-view
  review instructions, snapshots, and 29 passing Zeek 9.0.1 regression tests.

The original working script remains unchanged in the preparation area. This
local package version is not a published release or a NAS deployment record.
