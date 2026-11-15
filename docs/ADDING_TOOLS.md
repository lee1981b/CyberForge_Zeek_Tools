# Adding a tool, guide, or standalone script

[Repository home](../README.md) · [Contributing](../CONTRIBUTING.md)

## Choose the owning area

| Area | Content | Expected entry point |
| :--- | :--- | :--- |
| `Zeek-Tools/tool-name/` | A maintained utility or investigation tool | README, actual implementation, usage/loading guide |
| `Zeek-Cheat-Sheets/guide-name/` | A focused walkthrough and its supporting examples | README, runbook/demo, sources and validation |
| `Zeek-Scripts/script-name/` | A reviewed standalone policy | README, policy, explicit load instructions and evidence |

Keep each package understandable on its own. Explain the purpose, inputs,
outputs, errors, dependencies, tested runtime, configuration, side effects,
and limits. Include an installer only when one is useful. Supply `zkg`
metadata only when that distribution route has actually been prepared.
Nothing should load the entire repository automatically.

## Establish provenance before inclusion

A collected third-party script is not automatically ours to redistribute.
Identify its source/revision and licence, retain required notices, and check
that the intended redistribution is permitted. Do not apply the root MIT
licence to external code without a basis.

Review external requests, command execution, file writes, embedded secrets,
credential/body capture, excessive logging, and resource use. Validate with
authorised synthetic data in a suitable environment. Keep unreviewed scripts
and private research outside the public source tree.

## Make the package discoverable

Add the maintained package to `catalog.json`, the homepage package table,
its area index, and `docs/VERSIONS.md`. Record the change in the root changelog
and the package changelog when appropriate. The version must match the
implementation or guide metadata. A documentation-only placeholder needs no
invented release number.

Use local relative links for repository content. Add repository/area navigation
to package READMEs without moving the original implementation away from its
own documentation. Place package images beside their package, and give result
images a clear source/provenance record.

## Validation and hashes

Add meaningful tests for behaviour and side effects. Use temporary output
locations and synthetic captures; never test by overwriting a real system
installation or private case evidence. Record compatibility and limits rather
than inferring universal support from syntax alone.

Create or refresh `PACKAGE.sha256` after reviewing package changes. It lists
all distributed files except itself. Run repository checks and the relevant
package suites; [Testing](TESTING.md) explains the current entry points.
New root/area navigation or documentation should also be inspected visually.

Use independent package versions and package-specific signed release tags.
A layout migration can keep existing runtime versions when behaviour is
unchanged; document the migration and refresh content hashes.
