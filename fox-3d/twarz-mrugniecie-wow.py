#!/usr/bin/env python3
"""Łączy 20 wcześniej wygenerowanych ilustracji w niemy podgląd animacji."""
from pathlib import Path
import subprocess
from PIL import Image
import imageio_ffmpeg

root = Path(__file__).resolve().parent.parent
out = root / 'docs/lisek-twarz-mrugniecie-wow.mp4'
fps = 24
blink = [Image.open(root / f'docs/lisek-oczy/{i:02d}.jpg').convert('RGB') for i in range(1, 11)]
wow = [Image.open(root / f'docs/lisek-wow/{i:02d}.jpg').convert('RGB') for i in range(1, 11)]
# Czas klatek kluczowych; łagodne przenikanie zmniejsza skok między ilustracjami.
keys = [(0, blink[0]), (0.8, blink[0])]
keys += [(0.8 + (i+1)*0.12, img) for i, img in enumerate(blink[1:])]
keys += [(2.1, blink[-1]), (2.45, wow[0])]
keys += [(2.45 + (i+1)*0.22, img) for i, img in enumerate(wow[1:])]
keys += [(5.5, wow[-1])]
p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '720x1280', '-r', str(fps), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
for n in range(int(5.5*fps)):
 t=n/fps
 for (a, ia), (b, ib) in zip(keys, keys[1:]):
  if a <= t < b:
   u=(t-a)/(b-a); u=u*u*(3-2*u)
   p.stdin.write(Image.blend(ia, ib, u).tobytes()); break
p.stdin.close()
if p.wait(): raise RuntimeError('FFmpeg failed')
print(out)
