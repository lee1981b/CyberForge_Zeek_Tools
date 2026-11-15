# Loading the Telnet Investigator

[Overview](README.md) · [Usage](USAGE.md)

## Requirements

Use a working Zeek installation. The packaged script was parsed and exercised
with the official **Zeek 9.0.1 Linux/amd64 Docker image**. Other Zeek versions
and native operating systems have not been validated for this package.

The script uses Zeek's built-in logging framework. It needs no third-party
Zeek package, API key, or Python module at runtime. Python **3.10 or newer** is
needed only by the optional fixture generator and tests. `zeek-cut` is useful
for the optional TSV review commands in [Usage](USAGE.md).

Choose an installation route from the [official Zeek installation guide](https://docs.zeek.org/en/v9.0.1/install.html)
and check the runtime inside the environment you will actually use:

```bash
zeek --version
```

## Explicit offline loading

Keep the package together in a directory you control and pass the `.zeek`
script to Zeek. There is no installer or automatic persistent load. The
[README's synthetic run](README.md#try-the-synthetic-example) is a complete
first example.

For a parsing-only check:

```bash
zeek -a ./cyberforge-telnet-investigator.zeek
```

Successful parsing does not establish successful capture analysis or log
creation. The [regression suite](docs/VALIDATION.md) tests those behaviours.

## Docker

Start in this tool's directory:

```bash
docker pull zeek/zeek:9.0.1
tool_dir="$(pwd -P)"
run_dir="$(mktemp -d "${TMPDIR:-/tmp}/cf-telnet-investigator.XXXXXXXX")"
python3 tests/fixtures.py "$run_dir/demo.pcap"
docker run --rm --network none \
    --user "$(id -u):$(id -g)" \
    -v "$tool_dir:/tool:ro" \
    -v "$run_dir:/work" -w /work \
    zeek/zeek:9.0.1 \
    zeek -r demo.pcap /tool/cyberforge-telnet-investigator.zeek
cat "$run_dir/cf_telnet_commands.log"
cat "$run_dir/cf_telnet_sessions.log"
```

The image download uses the network. The analysis container shown here has
networking disabled, reads the package through a read-only mount, and writes
only to the run directory and its own container filesystem. The local image
remains available after the temporary container exits.

Mount private source captures read-only, as shown in [Usage](USAGE.md#docker-with-a-real-capture).
Container paths must refer to mounted files; the host's paths are not
automatically available inside a container.

## Existing NAS or Zeek service

Use a separate offline analysis invocation with explicit script loading.
Record the Zeek version inside the NAS/container before comparing it with
this package's test results. This work has not installed or tested the
packaged version on the NAS.

There is no `zkg.meta`, cluster policy, live-sensor deployment, or Compose
change in this package. No persistent `local.zeek` entry is needed for the
documented offline workflow.

## Updating and removal

Keep older versions separately when reproducing an earlier analysis matters.
Updating a script affects only future invocations that load that path. Remove
the package directory to remove the tool. Case logs remain in their selected
output directories and should be reviewed separately before removal.
