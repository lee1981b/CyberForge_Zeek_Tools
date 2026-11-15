# Security and evidence boundaries

[Repository home](README.md)

The collection processes timestamps and offline traffic evidence. Review code
before loading it, use captures you are authorised to inspect, and run with
the permissions needed to read input and write a dedicated output directory.
Do not pipe unreviewed downloaded scripts into a shell.

## Understand each package

- `epochutc` formats timestamps. It does not verify capture clocks, evidence
  integrity, or compromise.
- The Telnet tools can record plaintext credentials and other sensitive input.
  A derived line or keyword hint does not establish command execution or intent.
- File extraction can recover untrusted content. It does not decrypt encrypted
  application bodies or make recovered objects safe to open or execute.

Preserve original captures/logs separately from derived output. Use fresh run
directories, inspect stderr and limit/gap/cutoff indicators, and compare known
hashes when available. A zero exit status, unset cutoff flag, or clean syntax
check cannot establish full visibility or complete integrity.

Per-file, per-session, and byte limits have defined scope; they are not
necessarily aggregate disk, CPU, or memory limits. Read each package's
configuration and validation record before changing them.

## Keep private evidence private

Private captures, credentials, extracted samples, and unsanitised case output
belong outside the repository. Review screenshots and staged files too.
Ignore rules are a convenience and do not remove already tracked content.
External lookups or uploads are separate decisions; no automatic scanning
service upload is part of the documented workflow.

## Report an issue

If GitHub private vulnerability reporting is enabled for the repository, use
that route. Otherwise, open a minimal issue requesting a private contact
method without attaching credentials, private logs, or exploit-sensitive
material. This file does not establish that private reporting is enabled.

Fixes are recorded in the changelog. This independent community collection
has no guaranteed response time or long-term-support commitment.
