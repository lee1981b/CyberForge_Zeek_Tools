# Contributing

[Repository home](README.md) · [Adding content](docs/ADDING_TOOLS.md) · [Testing](docs/TESTING.md)

Start with the investigation problem, expected behaviour, and a minimal
synthetic example. Keep real credentials, private captures, internal details,
and sensitive logs out of issues, screenshots, and commits.

Choose the area that fits the work:

- `Zeek-Tools`: maintained utilities and packaged investigation tools.
- `Zeek-Cheat-Sheets`: focused guides with examples and validation records.
- `Zeek-Scripts`: reviewed standalone policies with explicit loading instructions.

Keep implementations readable and document interfaces, dependencies,
filesystem effects, network behaviour, limits, and compatible environments.
Preserve third-party authorship and licence terms. This repository's MIT
licence does not relicense someone else's code.

For behaviour changes, add a regression covering the problem and run the
relevant suite. For documentation and layout changes, run repository checks,
verify links and commands, and inspect rendered images/pages. Update the
catalogue, area/home indexes, changelog, and hashes as appropriate.

```bash
bash tests/run-tests.sh
```

Follow [Testing](docs/TESTING.md) for the full Zeek suite. A syntax check or
synthetic pass is scoped evidence; do not present it as universal compatibility,
complete capture integrity, or a successful live deployment.

Maintainer commits and release tags should remain signed. Hardware-backed
signing uses the maintainer's normal local YubiKey authentication. Never share
private keys or disable signing to bypass a failed prompt. Be constructive,
respectful, and precise when reviewing work.
