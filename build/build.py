#!/usr/bin/env python3
"""Brings sw.js up to date: the list of files kept for offline use, and the version number.

    python3 build/build.py            after any change to the app
    python3 build/build.py --check    only says whether sw.js is up to date

The number goes up by one whenever any of the app's files has changed. Installed copies fetch the new version when it does.
"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = {'.html', '.js', '.png', '.webmanifest', '.woff2', '.jpg'}
SKIP = {'sw.js'}


def app_files():
    found = [*ROOT.glob('*'), *ROOT.glob('fonts/*'), *ROOT.glob('img/*')]
    return sorted(f for f in found if f.is_file() and f.suffix in KINDS and f.name not in SKIP)


def fingerprint(files):
    h = hashlib.sha256()
    for f in files:
        h.update(f.relative_to(ROOT).as_posix().encode() + b'\0' + f.read_bytes() + b'\0')
    return h.hexdigest()[:16]


def worker(number, mark, names):
    return f"""// Keeps the app on the device. Made by build/build.py: run it after changing any file.
// Files: {mark}
const V='unwork-dance-{number}';const FILES={json.dumps(names)};
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('unwork-dance-')&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;e.respondWith(caches.match(e.request.mode==='navigate'?'./':e.request,{{ignoreSearch:true}}).then(r=>r||fetch(e.request)))}});
"""


def main():
    sw = ROOT / 'sw.js'
    old = sw.read_text(encoding='utf-8') if sw.exists() else ''
    files = app_files()
    mark = fingerprint(files)
    names = ['./'] + [f.relative_to(ROOT).as_posix() for f in files if f.name != 'index.html']
    number = int((re.search(r"unwork-dance-(\d+)'", old) or [0, 0])[1])
    if f'// Files: {mark}\n' in old and old == worker(number, mark, names):
        print(f'sw.js is up to date (number {number}).')
        return 0
    if '--check' in sys.argv:
        print('sw.js is out of date. Run: python3 build/build.py')
        return 1
    sw.write_text(worker(number + 1, mark, names), encoding='utf-8')
    print(f'sw.js updated: number {number} to {number + 1}, {len(names)} files.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
