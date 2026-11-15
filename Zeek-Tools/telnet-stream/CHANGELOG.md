# Changelog

## 0.3.0 — 15 November 2026 — local packaged version

- Packaged the maintainer's V0.2 stream-inspection script as a standalone tool.
- Preserved the escaped originator-payload view and default report filename.
- Added a namespace, package version, endpoint context, and per-session counts.
- Replaced the approximate cap with an exact, configurable raw-byte cap.
- Added a total session-admission cap, visible warnings, and skipped-chunk totals.
- Added recorded gap-byte totals and documented their visibility limits.
- Released completed session state and retained a shutdown fallback.
- Removed the redundant startup block that iterated an initially empty table.
- Added loading and usage guides, output reference, provenance, synthetic
  examples, snapshots, and 17 passing Zeek 9.0.1 regression tests.

The original working file remains unchanged in the preparation area. This
local package version does not imply a tag, public release, or NAS deployment.
