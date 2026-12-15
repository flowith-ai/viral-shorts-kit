#!/usr/bin/env python3
"""Fetch the source takes of a sample. The skills run without them; you only need them to rebuild our films.

python3 get_media.py history-story | fruit-drama | 3d-story
"""
import hashlib, json, os, sys, urllib.request

BASE = 'https://github.com/flowith-ai/viral-shorts-kit/releases/download/media/'
ROOT = os.path.dirname(os.path.abspath(__file__))


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def main():
    with open(os.path.join(ROOT, 'media.json'), encoding='utf-8') as f:
        sets = json.load(f)
    if len(sys.argv) != 2 or sys.argv[1] not in sets:
        sys.exit(__doc__)
    for m in sets[sys.argv[1]]:
        dest = os.path.join(ROOT, *m['path'].split('/'))
        if os.path.exists(dest) and os.path.getsize(dest) == m['size']:
            continue
        print(f"{m['size'] / 1e6:6.1f} MB  {m['path']}")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        part = dest + '.part'
        with urllib.request.urlopen(BASE + m['asset'], timeout=600) as r, open(part, 'wb') as out:
            for block in iter(lambda: r.read(1 << 20), b''):
                out.write(block)
        if digest(part) != m['sha256']:
            os.remove(part)
            sys.exit('checksum mismatch: ' + m['asset'] + ' (run again)')
        os.replace(part, dest)
    print('ready')


if __name__ == '__main__':
    main()
