# Collection checks

[Repository home](../README.md) · [Full testing guide](../docs/TESTING.md)

| Entry point | Runs |
| :--- | :--- |
| `bash tests/run-tests.sh` | Repository checks, three checker guards, and 93 epochutc checks |
| `python3 tests/check-repository.py` | Offline links, versions, syntax, JSON, and package manifests |
| `python3 tests/test-repository-checks.py` | Disposable negative cases for navigation, version, and file drift |
| `bash tests/run-zeek-tests.sh --package-dir PATH` | All 58 Zeek tool/extraction cases with prepared dependencies |

Run these from the repository root. Package-owned Python fixtures and suites
stay with their tools or guides; shared entry points collect them without
moving their implementation away from their documentation. Test output belongs
in temporary directories or a deliberately chosen path outside the source tree.
