# Package versions and repository changes

[Repository home](../README.md) · [Machine-readable catalogue](../catalog.json)

The repository is a collection. Each tool or guide has its own version;
a layout, navigation, or branding update does not by itself advance the
runtime version of every package.

## Current inventory

| Package | Kind | Version | Source of the version |
| :--- | :--- | :--- | :--- |
| [epochutc](../Zeek-Tools/epochutc/README.md) | Tool | `1.0.0` | Implementation `VERSION` and package README |
| [Telnet Investigator](../Zeek-Tools/telnet-investigator/README.md) | Tool | `0.2.0` | Implementation `version` constant and package README |
| [Telnet Stream Inspector](../Zeek-Tools/telnet-stream/README.md) | Tool | `0.3.0` | Implementation `version` constant and package README |
| [Zeek File Extraction](../Zeek-Cheat-Sheets/zeek-file-extraction/README.md) | Guide | `0.2.0` | Guide metadata and validation record |

`Zeek-Scripts/future-reviewed-scripts` is an empty documentation placeholder,
so it has no artificial package version.

## Keep versions consistent

`catalog.json` records the version and location of each maintained package.
The repository checker compares it with source/version metadata and the
homepage, area indexes, and this table. Changing a version requires updating
those entries together; a stale display fails the local check.

Record repository-wide changes in the root changelog and package changes in
the package's own changelog when present. Keep historical validation results
labelled with the version actually tested. When content changes, refresh its
`PACKAGE.sha256` after reviewing the change. A new checksum does not imply a
new runtime interface.

## Tags and releases

Use package-specific signed tags, such as `epochutc-v1.0.0` or
`telnet-investigator-v0.2.0`, when deliberately releasing that package.
A version in a README or catalogue is not evidence that a GitHub release or
tag exists. Release only after reviewing changes and the appropriate tests;
see the [maintainer workflow](PUBLISHING.md).

The 15 November 2026 makeover keeps all four existing package versions while
updating their locations, indexes, repository checks, and presentation.
