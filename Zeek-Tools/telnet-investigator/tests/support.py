"""Shared local test support, copied into each independently usable tool.

Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from fixtures import Capture


def rows(path: Path) -> list[dict[str, str]]:
    """Read default Zeek TSV logs. Preserve Zeek's escaped string values."""
    if not path.exists():
        return []
    fields: list[str] = []
    records = []
    for line in path.read_text().splitlines():
        if line.startswith("#fields\t"):
            fields = line.split("\t")[1:]
        elif line and not line.startswith("#"):
            values = line.split("\t")
            if len(values) != len(fields):
                raise AssertionError(f"Malformed TSV row in {path.name}")
            records.append(dict(zip(fields, values, strict=True)))
    return records


class Runtime:
    def __init__(self, package: Path, zeek: str, image: str | None, root: Path):
        self.package, self.zeek, self.image, self.root = package, zeek, image, root

    def command(self, work: Path, arguments: list[str]) -> list[str]:
        if self.image:
            return ["docker", "run", "--rm", "--pull", "never", "--network", "none",
                    "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                    "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
                    "--memory", "512m", "--cpus", "2", "--pids-limit", "64",
                    "--user", f"{os.getuid()}:{os.getgid()}",
                    "-v", f"{self.package}:/tool:ro", "-v", f"{work}:/work",
                    "-w", "/work", self.image, "zeek", *arguments]
        return [self.zeek, *arguments]

    def run(self, work: Path, arguments: list[str]) -> subprocess.CompletedProcess:
        result = subprocess.run(self.command(work, arguments), cwd=work,
                                capture_output=True, text=True, timeout=60)
        (work / "stdout.txt").write_text(result.stdout)
        (work / "stderr.txt").write_text(result.stderr)
        (work / "invocation.json").write_text(json.dumps(
            {"command": self.command(work, arguments), "exit_code": result.returncode},
            indent=2) + "\n")
        return result


class ToolTests(unittest.TestCase):
    runtime: Runtime
    script: str
    module: str

    def execute(self, capture: Capture, settings: dict | None = None,
                expected: int = 0, extra: list[str] | None = None,
                warning: str | None = None) -> Path:
        work = self.runtime.root / self.id().split(".")[-1]
        work.mkdir()
        capture.save(work / "fixture.pcap")
        script = f"/tool/{self.script}" if self.runtime.image else str(self.runtime.package / self.script)
        args = ["-r", "fixture.pcap", script]
        args += [f"{self.module}::{key}={value}" for key, value in (settings or {}).items()]
        args += extra or []
        result = self.runtime.run(work, args)
        if expected == 0:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            if warning:
                self.assertTrue(result.stderr.strip(), "Expected a visible warning")
                self.assertTrue(all(warning in line for line in result.stderr.splitlines()), result.stderr)
            else:
                self.assertFalse(result.stderr.strip(), result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, "Expected Zeek to reject this invocation")
        return work


def main(test_type: type[ToolTests]) -> None:
    parser = argparse.ArgumentParser(description="Synthetic offline Zeek regression tests")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--zeek", default="zeek", help="Local Zeek executable (default: zeek)")
    mode.add_argument("--docker", metavar="IMAGE", help="Already downloaded official Zeek image")
    parser.add_argument("--keep-results", type=Path,
                        help="Retain PCAPs/logs in a new directory; refuses replacement")
    args = parser.parse_args()
    package = Path(__file__).resolve().parents[1]
    if args.keep_results:
        root = args.keep_results.resolve()
        root.mkdir(parents=True, exist_ok=False)
        temporary = None
    else:
        temporary = tempfile.TemporaryDirectory(prefix="cyberforge telnet tests ")
        root = Path(temporary.name)
    try:
        if args.docker:
            subprocess.run(["docker", "image", "inspect", args.docker], check=True,
                           capture_output=True, timeout=30)
        elif not shutil.which(args.zeek):
            raise RuntimeError("Zeek is unavailable. Use --zeek PATH or --docker IMAGE.")
        runtime = Runtime(package, args.zeek, args.docker, root)
        version = runtime.run(root, ["--version"])
        if version.returncode:
            raise RuntimeError(version.stderr)
        print(version.stdout.strip(), flush=True)
        test_type.runtime = runtime
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(test_type)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        summary = {"tool": package.name, "zeek": version.stdout.strip(),
                   "tests": result.testsRun, "failures": len(result.failures),
                   "errors": len(result.errors), "passed": result.wasSuccessful()}
        (root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        if args.keep_results:
            print(f"Retained synthetic evidence: {root}", flush=True)
        raise SystemExit(0 if result.wasSuccessful() else 1)
    finally:
        if temporary:
            temporary.cleanup()
