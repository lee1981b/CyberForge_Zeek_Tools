#!/usr/bin/env python3
"""Offline integrity checks. Python 3.10+, standard library only.
Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
"""
from pathlib import Path
import ast
import hashlib
from html import unescape
from html.parser import HTMLParser
import json
import os
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]
errors=[]
counts={'packages':0,'markdown_files':0,'local_links':0,'shell_files':0,
        'shell_examples':0,'python_sources':0,'manifest_files':0}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def prose(text):
    text=re.sub(r'^---\n.*?\n---\n','',text,count=1,flags=re.S)
    return re.sub(r'^```[^\n]*\n.*?^```\s*$','',text,flags=re.M|re.S)

class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links,self.ids=[],set()
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.add(attrs['id'])
        if tag in ['a','img']:
            value=attrs.get('href' if tag=='a' else 'src')
            if value:self.links.append(value)

def anchors(text):
    body=prose(text)
    parser=References()
    parser.feed(body)
    result,used=set(parser.ids),{}
    for heading in re.findall(r'^#{1,6}\s+(.+?)\s*#*$',body,flags=re.M):
        heading=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',heading)
        heading=re.sub(r'<[^>]+>','',heading)
        slug=re.sub(r'[^\w\- ]','',unescape(heading).lower()).replace(' ','-')
        number=used.get(slug,0)
        used[slug]=number+1
        result.add(slug if number==0 else f'{slug}-{number}')
    return result

def check_link(source,value):
    url=urlsplit(unescape(value))
    if url.scheme or url.netloc:return
    counts['local_links']+=1
    target=(source.parent/unquote(url.path)).resolve() if url.path else source
    label=str(source.relative_to(ROOT))+' -> '+value
    if not target.is_relative_to(ROOT):errors.append('Link leaves repository: '+label)
    elif not target.exists():errors.append('Broken link: '+label)
    elif url.fragment and target.suffix=='.md' and unquote(url.fragment) not in anchors(target.read_text()):
        errors.append('Broken anchor: '+label)

for path in sorted(ROOT.rglob('*.md')):
    if '.git' in path.relative_to(ROOT).parts:continue
    counts['markdown_files']+=1
    text=path.read_text()
    if not text.endswith('\n'):errors.append('Missing final newline: '+str(path.relative_to(ROOT)))
    if sum(line.startswith('```') for line in text.splitlines())%2:
        errors.append('Unbalanced fenced code: '+str(path.relative_to(ROOT)))
    body=prose(text)
    parser=References()
    parser.feed(body)
    for link in parser.links+re.findall(r'!?\[[^]\n]+\]\(([^)\s]+)\)',body):
        check_link(path,link.strip('<>'))
    for block in re.findall(r'^```(?:bash|sh)\n(.*?)^```',text,flags=re.M|re.S):
        counts['shell_examples']+=1
        result=subprocess.run(['bash','-n'],input=block,text=True,capture_output=True)
        if result.returncode:errors.append(f'Shell example syntax: {path.relative_to(ROOT)}: {result.stderr.strip()}')

for extension in ['*.sh','*.py']:
    for path in ROOT.rglob(extension):
        if '.git' in path.relative_to(ROOT).parts:continue
        if extension=='*.sh':
            counts['shell_files']+=1
            result=subprocess.run(['bash','-n',str(path)],capture_output=True,text=True)
            if result.returncode:errors.append(f'Shell syntax: {path.relative_to(ROOT)}: {result.stderr.strip()}')
        else:
            counts['python_sources']+=1
            try:ast.parse(path.read_text(),filename=str(path))
            except SyntaxError as error:errors.append(f'Python syntax: {path.relative_to(ROOT)}: {error}')

catalog=json.loads((ROOT/'catalog.json').read_text())
if catalog.get('schema_version')!=1:errors.append('Unsupported catalogue schema')
ids=set()
for package in catalog['packages']:
    counts['packages']+=1
    identity,version=package['id'],package['version']
    if identity in ids:errors.append('Duplicate package ID: '+identity)
    ids.add(identity)
    base=ROOT/package['path']
    if not base.is_dir() or not (base/'README.md').is_file():
        errors.append('Missing package: '+identity)
        continue
    readme=(base/'README.md').read_text()
    if package['kind']=='tool':
        implementation=(base/package['entrypoint']).read_text()
        match=re.search(r"(?:^VERSION\s*=|const version\s*=)\s*['\"]([^'\"]+)",implementation,re.M)
    else:match=re.search(r'^version:\s*"([^"]+)"',readme,re.M)
    if not match or match.group(1)!=version:errors.append('Catalogue/source version mismatch: '+identity)
    if version not in readme:errors.append('Missing package README version: '+identity)
    for index in [ROOT/'README.md',base.parent/'README.md',ROOT/'docs/VERSIONS.md']:
        marker='('+os.path.relpath(base/'README.md',index.parent)+')'
        rows=[line for line in index.read_text().splitlines() if line.startswith('|') and marker in line]
        if len(rows)!=1 or f'`{version}`' not in rows[0]:
            errors.append(f'Index version mismatch: {identity} in {index.relative_to(ROOT)}')
    manifest=base/'PACKAGE.sha256'
    if not manifest.exists():
        errors.append('Missing manifest: '+identity)
        continue
    listed=set()
    for line in manifest.read_text().splitlines():
        digest,separator,name=line.partition('  ')
        file=base/name
        if not separator or not re.fullmatch('[0-9a-f]{64}',digest) or name in listed:
            errors.append(f'Invalid manifest entry: {identity}: {line}')
            continue
        listed.add(name)
        counts['manifest_files']+=1
        if not file.resolve().is_relative_to(base) or not file.is_file() or sha(file)!=digest:
            errors.append(f'Manifest mismatch: {identity}/{name}')
    distributed={str(path.relative_to(base)) for path in base.rglob('*') if path.is_file()
                 and path.name!='PACKAGE.sha256' and '__pycache__' not in path.parts and path.suffix!='.pyc'}
    if listed!=distributed:errors.append(f'Manifest inventory mismatch: {identity}: {sorted(listed^distributed)}')

for path in ROOT.rglob('*'):
    relative=path.relative_to(ROOT)
    if not path.is_file() or '.git' in relative.parts:continue
    if path.suffix in ['.pcap','.pcapng','.log','.key','.pem']:
        errors.append('Case/private output in repository: '+str(relative))
    if path.suffix in ['.md','.sh','.yml','.yaml'] and re.search(
            r'(?<![\w/-])tools/epochutc|scripts/publish-github\.sh|avatars\.githubusercontent\.com',path.read_text()):
        errors.append('Obsolete repository path/avatar: '+str(relative))
    if path.suffix=='.json':json.loads(path.read_text())

print(json.dumps({'checks':counts,'errors':errors,'passed':not errors},indent=2))
sys.exit(1 if errors else 0)
