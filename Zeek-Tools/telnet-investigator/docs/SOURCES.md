# Sources and provenance

[Overview](../README.md) · [Validation](VALIDATION.md)

**Reviewed:** 15 November 2026. Upstream reference edition: Zeek **9.0.1**.
The reviewed script and fresh local tests establish this package's behaviour;
the references below explain the underlying runtime and protocol interfaces.

## Maintainer input

The starting file was the maintainer-supplied CyberForge script
`cyberforge-telnet-investigator.zeek`, labelled V0.1 EXPERIMENTAL. Its original
SHA-256 is:

```text
52353ea5b3b91c9040505eb49d7c956d7bfb336d23da1e7bd05f02cf8bd455e8
```

That file is preserved in the preparation area's original `Zeek-Scripts`
directory. The reviewed `0.2.0` derivative and schema additions are described
in [CHANGELOG.md](../CHANGELOG.md). The included MIT licence follows the
existing CyberForge Zeek Tools repository. No collected third-party script
was imported into this package.

The four supplied Telnet screenshots show an earlier lab session. They were
inspected for context but are not included here, and their results are not
claimed as tests of this packaged version. The bundled snapshots are instead
made from actual output of the synthetic fixture included in `tests/fixtures.py`.

## Primary references

| Source | Used for |
| :--- | :--- |
| [Zeek 9.0.1 TCP events](https://docs.zeek.org/en/v9.0.1/scripts/base/bif/plugins/Zeek_TCP.events.bif.zeek.html#id-tcp_contents) | Reconstructed payload delivery and chunk sequence context |
| [Zeek 9.0.1 initialisation settings](https://docs.zeek.org/en/v9.0.1/scripts/base/init-bare.zeek.html#id-tcp_content_delivery_ports_orig) | Directional content-delivery tables |
| [Zeek 9.0.1 core events](https://docs.zeek.org/en/v9.0.1/scripts/base/bif/event.bif.zeek.html#id-content_gap) | Gap notifications, connection-state removal, and termination |
| [Zeek 9.0.1 logging framework](https://docs.zeek.org/en/v9.0.1/frameworks/logging.html) | Typed streams, file writers, and configurable output |
| [Zeek 9.0.1 script types](https://docs.zeek.org/en/v9.0.1/reference/zeekscript/types.html) | Byte-string slicing and shared aggregate state |
| [Zeek 9.0.1 installation](https://docs.zeek.org/en/v9.0.1/install.html#docker-images) | Official container distribution |
| [Zeek 9.0.1 quick start](https://docs.zeek.org/en/v9.0.1/quickstart.html) | Offline processing and within-run UID correlation |
| [RFC 854: Telnet Protocol Specification](https://www.rfc-editor.org/rfc/rfc854.html) | IAC, options, subnegotiation, erase controls, and NVT delimiters |

The implemented normaliser intentionally covers only the subset documented
in [OUTPUT.md](OUTPUT.md). Referencing RFC 854 does not claim complete Telnet
or terminal-emulation conformance. Runtime references do not establish capture
completeness or the meaning of an operator's input.
