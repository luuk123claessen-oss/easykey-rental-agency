#!/usr/bin/env python3
"""Runs in the deploy workflow: cuts the homepage film from free drone footage and our own sharp stock photos.
Rule from the owner: nobody in the picture. Sources and licences are listed in assets/media/CREDITS.md."""
import os, sys, subprocess, urllib.parse, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')); sys.dont_write_bytecode = True
from photos import PHOTOS, FILM
OUT, TMP, FPS = 'film', '/tmp/film', 30
UA = 'propertydirect.nl site build (https://propertydirect.nl)'
SIZES = {'wide': (1600, 900, 27), 'tall': (720, 1120, 28)}
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
if all(os.path.exists(f'{OUT}/{n}.mp4') for n in SIZES): print('film already there'); sys.exit(0)
if not shutil.which('ffmpeg'): subprocess.run('sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg >/dev/null', shell=True)
def run(a, t=240): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], capture_output=True, text=True, timeout=t)
def src(s):
    if s['kind'] == 'commons': return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(s['file'])
    if s['kind'] == 'url': return s['file']
    i = PHOTOS[s['photo']][0]
    return f'https://images.pexels.com/photos/{i}/pexels-photo-{i}.jpeg?auto=compress&cs=tinysrgb&w=2600'
for name, (W, H, crf) in SIZES.items():
    parts = []
    for k, s in enumerate(FILM):
        o = f'{TMP}/{name}{k}.mp4'; n = round(s['sec'] * FPS); url = os.environ.get('FILM_TEST') or src(s)
        cover = f'scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2}:(iw-ow)*{s.get("fx", .5)}:(ih-oh)*{s.get("fy", .5)}'
        # every shot lands with a quick zoom and then keeps drifting
        if s['kind'] == 'photo':
            z = '1.02+0.17*exp(-on/4)+0.0014*on'
            vf = f"{cover},zoompan=z='{z}':x='(iw-iw/zoom)/2+{s.get('pan', 0)}*on':y='(ih-ih/zoom)/2':d={n}:s={W}x{H}:fps={FPS}"
            a = ['-user_agent', UA] if url.startswith('http') else []
            r = run([*a, '-i', url, '-vf', vf + ',setsar=1,format=yuv420p', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', o])
        else:
            z = '1+0.12*exp(-on/4)'; c = s.get('crop', '')
            vf = f"{c + ',' if c else ''}setpts=(PTS-STARTPTS)/{s['speed']},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{s.get('fx', .5)}:(ih-oh)/2,zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS}"
            a = ['-user_agent', UA] if url.startswith('http') else []
            r = run([*a, '-ss', str(s['at']), '-t', str(s['sec'] * s['speed'] + .4), '-i', url, '-an', '-vf', vf + ',eq=contrast=1.05:saturation=1.08,setsar=1,format=yuv420p', '-frames:v', str(n), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', o])
        ok = r.returncode == 0 and os.path.exists(o) and os.path.getsize(o) > 5000
        print(name, k, s.get('photo') or s['file'], 'ok' if ok else 'SKIPPED ' + r.stderr[-300:])
        if ok: parts.append(o)
    if len(parts) < 6: print('too few shots, homepage keeps its photo'); continue
    open(f'{TMP}/{name}.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    r = run(['-f', 'concat', '-safe', '0', '-i', f'{TMP}/{name}.txt', '-an', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{OUT}/{name}.mp4'], 600)
    print(name, r.stderr[-300:], round(os.path.getsize(f'{OUT}/{name}.mp4') / 1e6, 2), 'MB')
