#!/usr/bin/env python3
"""Fetch the large source media for a sample. The skills run without it; you only need it to rebuild our films.

python3 get_media.py history-story | fruit-drama | 3d-story
"""
import io, os, sys, urllib.request, zipfile

BASE = 'https://github.com/flowith-ai/viral-shorts-kit/releases/latest/download/'
INTO = {
    'history-story': ('history-story-media.zip', 'skills/history-story/example'),
    'fruit-drama': ('fruit-drama-media.zip', 'skills/fruit-drama/example/return-my-dad'),
    '3d-story': ('3d-story-media.zip', 'skills/3d-story/assets'),
}

def main():
    if len(sys.argv) != 2 or sys.argv[1] not in INTO:
        sys.exit(__doc__)
    name, folder = INTO[sys.argv[1]]
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), folder)
    print('downloading', BASE + name)
    with urllib.request.urlopen(BASE + name, timeout=600) as r:
        data = io.BytesIO(r.read())
    with zipfile.ZipFile(data) as z:
        for m in z.namelist():
            dest = os.path.realpath(os.path.join(root, m))
            if not dest.startswith(os.path.realpath(root) + os.sep):
                sys.exit('unexpected path in archive: ' + m)
        z.extractall(root)
    print('ready in', folder)

if __name__ == '__main__':
    main()
