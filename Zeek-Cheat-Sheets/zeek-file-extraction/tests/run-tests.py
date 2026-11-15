#!/usr/bin/env python3
"""Offline extraction checks; uses an already downloaded official Zeek image.
Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from fixtures import Capture, DEMO_BODY, http_capture

PIN = 'a8f214c9f4aad1282e9f525daf4cdcf2b8864a16'
GUIDE = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(path):
    if not path.exists():
        return []
    fields, result = [], []
    for line in path.read_text().splitlines():
        if line.startswith('#fields\t'):
            fields = line.split('\t')[1:]
        elif line and not line.startswith('#'):
            result.append(dict(zip(fields, line.split('\t'), strict=True)))
    return result


class ExtractionTests(unittest.TestCase):
    root: Path
    package: Path | None
    image: str

    def run_capture(self, policy='builtin', body=DEMO_BODY, gap=0, extra=None,
                    empty=False, expect_failure=False):
        work = self.root / self.id().split('.')[-1]
        work.mkdir()
        capture = Capture() if empty else http_capture(body, gap)
        capture.save(work/'input.pcap')
        before = sha((work/'input.pcap').read_bytes())
        # This folder exists only to demonstrate the two-prefix concatenation.
        (work/'extracted_files/nested').mkdir(parents=True)
        args = ['docker','run','--rm','--pull','never','--network','none',
                '--cap-drop','ALL','--security-opt','no-new-privileges',
                '--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=64m',
                '--memory','512m','--pids-limit','64',
                '--user', f'{os.getuid()}:{os.getgid()}',
                '-v',f'{GUIDE}:/guide:ro','-v',f'{work}:/work','-w','/work']
        if self.package and policy in ['package', 'default']:
            args += ['-v',f'{self.package}/scripts:/usr/local/zeek/share/zeek/site/file-extraction:ro']
        args += [self.image,'zeek','-r','input.pcap']
        if policy in ['package','builtin']:
            args += [f'/guide/policies/{policy}-all.zeek']
        elif policy == 'default':
            args += ['file-extraction']
        elif policy == 'invalid':
            args += ['/guide/policies/missing.zeek']
        args += extra or []
        result = subprocess.run(args,capture_output=True,text=True,timeout=90)
        (work/'stdout.txt').write_text(result.stdout)
        (work/'stderr.txt').write_text(result.stderr)
        (work/'invocation.json').write_text(json.dumps({'command':args,'exit_code':result.returncode},indent=2)+'\n')
        self.assertEqual(sha((work/'input.pcap').read_bytes()),before)
        if expect_failure:
            self.assertNotEqual(result.returncode,0)
        else:
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stderr,'')
        return work

    def verify_recovery(self, work, body=DEMO_BODY):
        files = [p for p in (work/'extracted_files').rglob('*') if p.is_file()]
        self.assertEqual(len(files),1)
        recovered = files[0].read_bytes()
        self.assertEqual(sha(recovered),sha(body))
        record = rows(work/'files.log')[0]
        self.assertEqual(record['extracted_cutoff'],'F')
        self.assertEqual(record['missing_bytes'],'0')
        # The tested framework populates extracted_size on cutoff, not every
        # successful extraction. Measure the filesystem object independently.
        self.assertEqual(record['extracted_size'],'-')
        self.assertTrue(record['fuid'])
        # Check the schema and the available connection-correlation field.
        self.assertTrue(record.get('uid'))
        self.assertIn(record['uid'],{r['uid'] for r in rows(work/'conn.log')})
        (work/'verified.json').write_text(json.dumps({'bytes':len(recovered),'sha256':sha(recovered),'relative_path':str(files[0].relative_to(work)),'file_record':record},indent=2)+'\n')
        return record

    def test_builtin_known_hash(self):
        self.verify_recovery(self.run_capture())

    def test_builtin_repeat_known_hash(self):
        self.verify_recovery(self.run_capture())

    def test_package_known_hash(self):
        if not self.package:
            self.skipTest('Supply --package-dir for the package route')
        record = self.verify_recovery(self.run_capture('package'))
        self.assertEqual(record['mime_type'],'text/plain')

    def test_package_default_does_not_select_plain_text(self):
        if not self.package:
            self.skipTest('Supply --package-dir for the package route')
        work = self.run_capture('default')
        self.assertTrue(rows(work/'files.log'))
        self.assertFalse(list((work/'extracted_files').rglob('HTTP-*')))
        self.assertFalse(list((work/'extract_files').glob('*')))

    def test_no_extraction_policy(self):
        work = self.run_capture('none')
        self.assertTrue(rows(work/'files.log'))
        self.assertFalse([p for p in (work/'extracted_files').rglob('*') if p.is_file()])

    def check_cap(self, route):
        body = b'CyberForge benign cap test.\n' * 400000
        self.assertGreater(len(body),10485760)
        work = self.run_capture(route,body=body)
        files = [p for p in (work/'extracted_files').rglob('*') if p.is_file()]
        self.assertEqual(len(files),1)
        self.assertEqual(files[0].stat().st_size,10485760)
        self.assertEqual(files[0].read_bytes(),body[:10485760])
        record = rows(work/'files.log')[0]
        self.assertEqual(record['extracted_cutoff'],'T')
        self.assertEqual(record['extracted_size'],'10485760')

    def test_builtin_ten_mib_cap(self):
        self.check_cap('builtin')

    def test_package_ten_mib_cap(self):
        if not self.package:
            self.skipTest('Supply --package-dir for the package route')
        self.check_cap('package')

    def test_package_two_prefixes(self):
        if not self.package:
            self.skipTest('Supply --package-dir for the package route')
        work = self.run_capture('package',extra=['FileExtraction::path=nested/'])
        record = self.verify_recovery(work)
        self.assertTrue(record['extracted'].startswith('nested/'))
        self.assertFalse(record['extracted'].startswith('./extracted_files/'))
        self.assertTrue(list((work/'extracted_files/nested').glob('HTTP-*')))

    def test_json_fields(self):
        work = self.run_capture(extra=['LogAscii::use_json=T'])
        record = json.loads((work/'files.log').read_text().splitlines()[0])
        self.assertNotIn('extracted_size',record)
        self.assertIs(record['extracted_cutoff'],False)
        self.assertIsInstance(record['uid'],str)

    def test_reported_gap_not_full_recovery(self):
        body = b'CyberForge gap test benign data.\n' * 200
        work = self.run_capture(body=body,gap=11)
        record = rows(work/'files.log')[0]
        self.assertGreaterEqual(int(record['missing_bytes']),11)
        recovered = next(p for p in (work/'extracted_files').rglob('*') if p.is_file()).read_bytes()
        self.assertNotEqual(sha(recovered),sha(body))

    def test_missing_policy_fails(self):
        self.run_capture('invalid',expect_failure=True)

    def test_empty_capture_has_no_file_records(self):
        work = self.run_capture(empty=True)
        self.assertEqual(rows(work/'files.log'),[])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image',default='zeek/zeek:9.0.1')
    parser.add_argument('--package-dir',type=Path,help='Unmodified local upstream Git checkout at the documented commit')
    parser.add_argument('--keep-results',type=Path,help='New directory for retaining synthetic evidence')
    args = parser.parse_args()
    subprocess.run(['docker','image','inspect',args.image],check=True,capture_output=True)
    if args.package_dir:
        args.package_dir=args.package_dir.resolve()
        commit=subprocess.run(['git','rev-parse','HEAD'],cwd=args.package_dir,text=True,capture_output=True,check=True).stdout.strip()
        dirty=subprocess.run(['git','status','--porcelain','--untracked-files=all'],cwd=args.package_dir,text=True,capture_output=True,check=True).stdout
        if commit != PIN or dirty:
            parser.error('Package checkout must be unmodified at '+PIN)
    temporary=None
    if args.keep_results:
        root=args.keep_results.resolve()
        root.mkdir(parents=True,exist_ok=False)
    else:
        temporary=tempfile.TemporaryDirectory(prefix='cf file extraction ')
        root=Path(temporary.name)
    try:
        ExtractionTests.root,ExtractionTests.package,ExtractionTests.image=root,args.package_dir,args.image
        result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExtractionTests))
        summary={'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),'passed':result.wasSuccessful(),'package_commit':PIN if args.package_dir else None,'image':args.image}
        (root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
        print(json.dumps(summary,indent=2))
        raise SystemExit(0 if result.wasSuccessful() else 1)
    finally:
        if temporary:
            temporary.cleanup()
