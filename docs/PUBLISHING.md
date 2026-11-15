# Maintainer workflow | Review, sign, and publish

[Repository home](../README.md) · [Testing](TESTING.md) · [Versions](VERSIONS.md)

The repository already has an established Git history and remote. Use normal
reviewed updates. The obsolete first-publication helper was retired during
the three-area makeover; it is not a Zeek policy or a general sync command.

## Review the current checkout

```bash
pwd
git status --short --branch
git remote -v
git diff --stat
git diff
```

Confirm the intended branch and remote. The project remote is
`git@github.com:lee1981b/CyberForge_Zeek_Tools.git`. Review untracked files too;
plain `git diff` does not show their contents.

## Complete the appropriate checks

```bash
bash tests/run-tests.sh
```

Run the [full Zeek comparison suite](TESTING.md#full-zeek-comparison) when its
packages, paths, fixtures, or shared runtime integration are affected. Inspect
README rendering, links, catalogue consistency, and package hashes. Keep
private captures, generated case output, and credentials out of staged files.

## Stage only the reviewed changes

Use explicit paths appropriate to the actual change. For the collection-wide
layout migration, these are the relevant areas, including removals of old
tracked locations:

```bash
git add -A -- README.md CHANGELOG.md CONTRIBUTING.md SECURITY.md catalog.json \
    .editorconfig .gitattributes .gitignore .github assets docs tests \
    Zeek-Tools Zeek-Cheat-Sheets Zeek-Scripts
# Include the old paths' tracked deletions when they still exist in the index:
git ls-files --deleted
```

Stage any listed old-path deletions deliberately, using their exact paths.
Review the resulting index before committing:

```bash
git diff --cached --name-status
git diff --cached --stat
git diff --cached
```

## Sign and push deliberately

Maintainer signing stays enabled. Complete the normal YubiKey PIN/touch prompt
on the local computer; do not export private keys or disable signing to make a
command succeed.

```bash
git commit -S -m 'docs: organise CyberForge Zeek tools and cheat-sheets'
git verify-commit HEAD
# After the signed change and target branch have been reviewed:
git push -u origin HEAD
```

These are manual maintainer instructions, not actions triggered by this guide.
Do not reinitialise Git, recreate the repository, or force-push over unrelated
history to publish a layout change. A failed authentication or signing step
should be resolved through the normal local setup.

GitHub Actions results, GitHub's signature badge, published tags, and releases
must be checked on the actual remote after publication. Local test results
do not establish that remote CI has run. Create a package-specific signed tag
only when intentionally releasing that package version.
