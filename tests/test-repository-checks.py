#!/usr/bin/env python3
"""Intentional failures verify the repository's navigation/version/hash gates.
Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
"""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

class RepositoryGuards(unittest.TestCase):
    def setUp(self):
        self.scratch=tempfile.TemporaryDirectory(prefix='cf repository guard ')
        self.addCleanup(self.scratch.cleanup)
        self.copy=Path(self.scratch.name)/'repository'
        shutil.copytree(ROOT,self.copy,ignore=shutil.ignore_patterns('.git','__pycache__','*.pyc'))

    def rejected(self,expected):
        result=subprocess.run([sys.executable,str(self.copy/'tests/check-repository.py')],
                              capture_output=True,text=True,timeout=30)
        self.assertNotEqual(result.returncode,0,result.stdout+result.stderr)
        report=json.loads(result.stdout)
        self.assertTrue(any(expected in error for error in report['errors']),report)

    def test_broken_navigation_is_rejected(self):
        readme=self.copy/'README.md'
        readme.write_text(readme.read_text()+'\n[Missing page](missing-page.md)\n')
        self.rejected('Broken link:')

    def test_catalogue_version_drift_is_rejected(self):
        path=self.copy/'catalog.json'
        catalog=json.loads(path.read_text())
        catalog['packages'][0]['version']='999.0.0'
        path.write_text(json.dumps(catalog,indent=2)+'\n')
        self.rejected('Catalogue/source version mismatch:')

    def test_package_file_drift_is_rejected(self):
        path=self.copy/'Zeek-Tools/telnet-stream/cyberforge-telnet-stream.zeek'
        path.write_text(path.read_text()+'\n# Simulated unrecorded package modification.\n')
        self.rejected('Manifest mismatch:')

if __name__=='__main__':
    unittest.main(verbosity=2)
