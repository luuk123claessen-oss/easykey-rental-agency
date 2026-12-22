#!/usr/bin/env python3
"""Runs in the deploy workflow: stores every photo size the pages use in img/, so they are served as static files.
Pexels resizes at the source; Wikimedia Commons originals are cropped here. If a Pexels photo fails, worker.js still serves it."""
import re, glob, io, os, sys, time, threading, subprocess, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site'))
from photos import PHOTOS
COMMONS = {v[0]: v[4] for v in PHOTOS.values() if len(v) > 4}
UA = {'User-Agent': 'propertydirect.nl site build (https://propertydirect.nl)'}
want = sorted({m for f in glob.glob('**/*.html', recursive=True) for m in re.findall(r'/img/(\d+-\d+x\d+\.webp)', open(f, encoding='utf-8').read())})
os.makedirs('img', exist_ok=True)
for f in os.listdir('img'):
    if f not in want: os.remove('img/' + f)
def grab(u):
    last = None
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: last = e; time.sleep(1 + 2 * k)
    print('failed', u, last)
orig, lock = {}, threading.Lock()
def commons(i, w, h):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; c = COMMONS[i]
    with lock:
        if i not in orig:
            b = grab('https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(c['file']))
            orig[i] = Image.open(io.BytesIO(b)).convert('RGB') if b else None
        im = orig[i]
        if im is None: return None
        r = w / h; W, H = im.size; cw, ch = (W, W / r) if W / H < r else (H * r, H)
        x = (W - cw) * c.get('fx', .5); y = (H - ch) * c.get('fy', .5)
        o = io.BytesIO(); im.resize((w, h), Image.LANCZOS, box=(x, y, x + cw, y + ch)).save(o, 'WEBP', quality=80, method=5); return o.getvalue()
def get(n):
    p = 'img/' + n
    if os.path.exists(p): return True
    i, w, h = map(int, re.match(r'(\d+)-(\d+)x(\d+)', n).groups())
    for k in range(3):
        b = commons(i, w, h) if i in COMMONS else grab(f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&fit=crop&w={w}&h={h}&fm=webp')
        if b and b[:4] == b'RIFF' and b[8:12] == b'WEBP': open(p, 'wb').write(b); return True
    print('missing', n); return False
if any(int(n.split('-')[0]) in COMMONS and not os.path.exists('img/' + n) for n in want):
    try: import PIL
    except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'pillow'], check=True); import site, importlib; site.addsitedir(site.getusersitepackages()); importlib.invalidate_caches()
with ThreadPoolExecutor(8) as ex: ok = sum(ex.map(get, want))
print(f'{ok} of {len(want)} photos ready, {sum(os.path.getsize("img/" + f) for f in os.listdir("img")) / 1e6:.0f} MB')
