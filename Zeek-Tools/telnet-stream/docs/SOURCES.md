# Sources and provenance

[Overview](../README.md) · [Validation](VALIDATION.md)

**Reviewed:** 15 November 2026. The upstream reference edition used here is
Zeek **9.0.1**. The packaged script and fresh test results define its actual
behaviour; upstream documentation supplies the underlying API context.

## Maintainer input

The starting file was the maintainer-supplied CyberForge working script
`cyberforge-telnet-stream.zeek`, labelled V0.2. Its original SHA-256 is:

```text
1a3df6a973299ecd11a0171d760fd49ad407705d9efaecb71f77fcec1a3b9e7a
```

That file remains unchanged in the preparation area's original `Zeek-Scripts`
directory. This package contains the reviewed `0.3.0` derivative described
in [CHANGELOG.md](../CHANGELOG.md). The MIT licence matches the CyberForge
Zeek Tools repository's existing licence. No collected third-party script
was imported into this package.

The supplied Telnet lab screenshots were inspected as historical context.
They have not been copied into this package. Its bundled snapshot instead
uses the included synthetic fixture and actual packaged-tool output, so it
can be reproduced without the original investigation material.

## Primary references

| Source | Used for |
| :--- | :--- |
| [Zeek 9.0.1 TCP events](https://docs.zeek.org/en/v9.0.1/scripts/base/bif/plugins/Zeek_TCP.events.bif.zeek.html#id-tcp_contents) | Delivered reconstructed chunks and sequence-position context |
| [Zeek 9.0.1 initialisation settings](https://docs.zeek.org/en/v9.0.1/scripts/base/init-bare.zeek.html#id-tcp_content_delivery_ports_orig) | Port-specific originator content delivery |
| [Zeek 9.0.1 core events](https://docs.zeek.org/en/v9.0.1/scripts/base/bif/event.bif.zeek.html#id-content_gap) | Reported capture holes, connection removal, and shutdown lifecycle |
| [Zeek 9.0.1 string functions](https://docs.zeek.org/en/v9.0.1/scripts/base/bif/strings.bif.zeek.html#id-escape_string) | Printable escaping and backslash representation |
| [Zeek 9.0.1 file functions](https://docs.zeek.org/en/v9.0.1/scripts/base/bif/zeek.bif.zeek.html#id-open) | Output-file opening and replacement behaviour |
| [Zeek 9.0.1 installation](https://docs.zeek.org/en/v9.0.1/install.html#docker-images) | Official container distribution |
| [Zeek 9.0.1 quick start](https://docs.zeek.org/en/v9.0.1/quickstart.html) | Offline invocation and correlation context |

The API references do not establish complete capture visibility, target-lab
compatibility, or the correctness of derived investigative conclusions.
