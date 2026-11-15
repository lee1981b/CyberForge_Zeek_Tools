# Changelog

## 15 November 2026 — collection layout and homepage makeover

- Organised the collection into `Zeek-Tools`, `Zeek-Cheat-Sheets`, and `Zeek-Scripts`.
- Integrated epochutc 1.0.0, Telnet Investigator 0.2.0, Telnet Stream Inspector
  0.3.0, and the file-extraction guide 0.2.0 with independent version entries.
- Added area indexes, a machine-readable catalogue, version-consistency checks,
  local blue/purple CyberForge artwork, and updated package navigation.
- Migrated epochutc references and tests to the new directory; kept runtime
  implementations and package versions unchanged.
- Added repository-wide link/hash/syntax checks and a complete Zeek comparison
  runner; updated the GitHub Actions workflow for the integrated collection.
- Retired the obsolete first-publication helper and refreshed maintainer,
  contribution, security, and testing documentation for the current repository.

## epochutc 1.0.0 - initial package

- Packaged the original CyberForge epoch-to-UTC Bash helper as a standalone tool.
- Retained six-digit fractional UTC output by default.
- Added optional nanosecond display, multiple-value processing, and explicit stdin mode.
- Added input validation, help/version output, dependency checks, and meaningful exit codes.
- Added per-user, system-wide, and custom-prefix Linux installation.
- Added overwrite protection, backup-on-explicit-replacement, and symlink refusal.
- Added manual installation, usage, container, contribution, and maintainer guides.
- Added a temporary-directory regression suite and a GitHub Actions workflow.
- Established a per-tool repository layout for future CyberForge Zeek utilities.

A local package version is not itself a GitHub release; tags and release dates
are recorded when the maintainer actually publishes them.
