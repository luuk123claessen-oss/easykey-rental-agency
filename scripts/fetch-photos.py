#!/usr/bin/env python3
"""Runs in the deploy workflow: stores every photo size the pages use in img/, so they are served as static files.
Free Pexels photos (see scripts/site/photos.py). If one fails, worker.js still serves it on request."""
import re, glob, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
want = sorted({m for f in glob.glob('**/*.html', recursive=True) for m in re.findall(r'/img/(\d+-\d+x\d+\.webp)', open(f, encoding='utf-8').read())})
os.makedirs('img', exist_ok=True)
for f in os.listdir('img'):
    if f not in want: os.remove('img/' + f)
def get(n):
    p = 'img/' + n
    if os.path.exists(p): return True
    i, w, h = re.match(r'(\d+)-(\d+)x(\d+)', n).groups()
    u = f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&fit=crop&w={w}&h={h}&fm=webp'
    for k in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'propertydirect.nl build'}), timeout=30).read()
            if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
                open(p, 'wb').write(b); return True
        except Exception as e: last = e
        time.sleep(1 + k)
    print('missing', n); return False
with ThreadPoolExecutor(8) as ex: ok = sum(ex.map(get, want))
print(f'{ok} of {len(want)} photos ready, {sum(os.path.getsize("img/" + f) for f in os.listdir("img")) / 1e6:.0f} MB')
