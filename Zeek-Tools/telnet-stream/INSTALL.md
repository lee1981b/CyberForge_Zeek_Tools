# Loading the Telnet Stream Inspector

[Overview](README.md) · [Usage](USAGE.md)

## Requirements

Use a working Zeek installation. This package was parsed and exercised with
the official **Zeek 9.0.1 Linux/amd64 Docker image**. Other Zeek versions and
native operating systems have not been validated for this package.

No third-party Zeek package, API key, or Python module is needed to run the
script. Python **3.10 or newer** is used by the optional synthetic examples
and tests. `zeek-cut` is not needed for this tool's text report.

Choose an installation method from the [official Zeek installation guide](https://docs.zeek.org/en/v9.0.1/install.html).
Check the runtime you will actually use:

```bash
zeek --version
```

## Run without installing the script

Keep the package together in a location you control. There is no installer:
pass the `.zeek` file explicitly to Zeek for each offline run. The simplest
route is the synthetic example in the [README](README.md).

To check parsing without processing packets or opening the report:

```bash
zeek -a ./cyberforge-telnet-stream.zeek
```

`-a` is a parsing check. Successful parsing alone does not demonstrate traffic
coverage or successful report creation.

## Docker

The container sees only the paths deliberately mounted into it. Starting in
this tool's directory, the following creates a synthetic capture and processes
it in a fresh output directory:

```bash
docker pull zeek/zeek:9.0.1
tool_dir="$(pwd -P)"
run_dir="$(mktemp -d "${TMPDIR:-/tmp}/cf-telnet-stream.XXXXXXXX")"
python3 tests/fixtures.py "$run_dir/demo.pcap"
docker run --rm --network none \
    --user "$(id -u):$(id -g)" \
    -v "$tool_dir:/tool:ro" \
    -v "$run_dir:/work" -w /work \
    zeek/zeek:9.0.1 \
    zeek -r demo.pcap /tool/cyberforge-telnet-stream.zeek
cat "$run_dir/cf_telnet_stream.txt"
```

The image download requires a network connection; the shown analysis container
has networking disabled. The script mount is read-only and the run-directory
mount receives the report and normal Zeek logs. The image is left available
locally after the temporary container exits.

For a private capture, see the explicit read-only input mount in [Usage](USAGE.md#docker-with-a-real-capture).

## Existing NAS or container installation

Use the paths inside that environment, rather than assuming your host paths
are visible there. Copy the reviewed script into a mounted tool directory and
load its full container path from a fresh case-output directory. Record
`zeek --version` inside that same environment before comparing results.

This package does not change a NAS, running sensor, Docker Compose service,
`local.zeek`, or `zkg` configuration. No `zkg.meta` is supplied because the
tool is packaged for explicit offline loading rather than package-manager use.

## Updating and removal

Keep earlier versions separately if you need to reproduce an older analysis.
Updating the script changes only future runs in which that file is loaded.
Removing the package directory removes the tool; analysis output remains
where you chose to write it. Review case-output paths separately before removal.
