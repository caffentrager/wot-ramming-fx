# -*- coding: utf-8 -*-
# Copyright (c) 2026 cowboy0416 - MIT License (see LICENSE)
# Build <id>_<version>.wotmod for one mod folder under mods/. MUST run under Python 2.7
# (the WoT client loads only Python 2.7 bytecode):
#   .\tools\py27-nuget\x\tools\python.exe build.py <mod_folder|all> [version]
# Example: build.py ramming_fx_all 1.1.0
from __future__ import print_function
import os
import re
import py_compile
import shutil
import sys
import zipfile

if sys.version_info[:2] != (2, 7):
    sys.exit('build.py must run under Python 2.7, got %s' % sys.version.split()[0])

ROOT = os.path.dirname(os.path.abspath(__file__))
MODS = os.path.join(ROOT, 'mods')
BUILD = os.path.join(ROOT, 'build')
DIST = os.path.join(ROOT, 'dist')


def build(modName, version):
    src = os.path.join(MODS, modName)
    with open(os.path.join(src, 'meta.xml'), 'rb') as f:
        metaTemplate = f.read()
    modId = re.search(b'<id>([^<]+)</id>', metaTemplate).group(1).decode('ascii')

    work = os.path.join(BUILD, modName)
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work)
    if not os.path.isdir(DIST):
        os.makedirs(DIST)

    entries = []  # (path on disk, path inside zip)
    for base, _, files in os.walk(os.path.join(src, 'res')):
        for name in files:
            full = os.path.join(base, name)
            rel = os.path.relpath(full, src).replace('\\', '/')
            if name.endswith('.py'):
                out = os.path.join(work, rel + 'c')
                if not os.path.isdir(os.path.dirname(out)):
                    os.makedirs(os.path.dirname(out))
                py_compile.compile(full, cfile=out, doraise=True)
                entries.append((out, rel + 'c'))
            else:
                entries.append((full, rel))

    metaOut = os.path.join(work, 'meta.xml')
    with open(metaOut, 'wb') as f:
        f.write(metaTemplate.replace(b'{{VERSION}}', version.encode('ascii')))
    entries.append((metaOut, 'meta.xml'))

    target = os.path.join(DIST, '%s_%s.wotmod' % (modId, version))
    # .wotmod must be an uncompressed (STORED) zip.
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_STORED) as z:
        for disk, arc in entries:
            z.write(disk, arc)
    print('built', target)
    for _, arc in entries:
        print('  ', arc)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    version = sys.argv[2] if len(sys.argv) > 2 else '1.0.0'
    names = sorted(os.listdir(MODS)) if which == 'all' else [which]
    for n in names:
        build(n, version)
