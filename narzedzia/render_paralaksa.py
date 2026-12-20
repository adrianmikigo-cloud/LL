#!/usr/bin/env python3
"""Render animatiku z archiwum 24 warstw: Python 3 + pillow, numpy, imageio-ffmpeg."""
from pathlib import Path
from zipfile import ZipFile
import subprocess, tempfile
import numpy as np
from PIL import Image
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'nowa-wersja-paralaksy'
OUT.mkdir(exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
DURATIONS = [5, 5, 5, 4, 6, 5, 4, 4]
FPS = 30

def run(cmd):
    subprocess.run(cmd, check=True)

def key(src, dst, symbol=False):
    rgb = np.array(Image.open(src).convert('RGB'), dtype=np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    green = g - np.maximum(r, b)
    # Zielona dominanta usuwa tło; miękki zakres zachowuje półprzezroczyste krawędzie.
    alpha = np.clip((88-green)/58, 0, 1)
    if symbol:
        # Złota poświata przy symbolu miesza się z zielenią, więc ma osobny klucz.
        alpha = np.minimum(alpha, np.clip((r-g+1)/14, 0, 1))
    # Usuwanie zielonej poświaty (despill), tylko w półprzezroczystych pikselach.
    rgb[:, :, 1] = np.where((alpha < .99) & (g > np.maximum(r,b)),
                            np.minimum(g, np.maximum(r,b)*1.06+4), g)
    rgba = np.dstack((rgb, alpha*255)).clip(0,255).astype('uint8')
    Image.fromarray(rgba, 'RGBA').save(dst)

with tempfile.TemporaryDirectory(prefix='echo-paralaksa-') as td:
    tmp = Path(td)
    with ZipFile(ROOT / 'echo-otchlani-warstwy-01-08.zip') as archive:
        archive.extractall(tmp)
    layers = tmp / 'warstwy-ujec'
    for i, dur in enumerate(DURATIONS, 1):
        mid, fg = tmp / f'{i}-mid.png', tmp / f'{i}-fg.png'
        key(layers / f'{i:02}-srodek-green.png', mid, i==8)
        key(layers / f'{i:02}-przod-green.png', fg)
        # Cosinusowe ease-in/out; pierwszy plan przesuwa się nieco szybciej niż tło.
        e = f'(0.5-0.5*cos(PI*t/{dur}))'
        sign = 1 if i % 2 == 0 else -1
        bgx = f'50+({sign})*12*{e}'
        fgx = f'50+({sign})*32*{e}'
        midx = f'40+({sign})*14*{e}'
        midwidth = 1200
        midy = 'H-h-15'
        if i == 1:
            # Podstawa latarni schowana za rafą, zamiast wisieć w powietrzu.
            midwidth, midx, midy = 1000, f'140+({sign})*14*{e}', '265'
        if i == 8:
            midy = '(H-h)/2'
        vf = (f"[0:v]scale=1400:800:force_original_aspect_ratio=increase,"
              f"crop=1280:720:x='{bgx}':y=36,setsar=1[bg];"
              f"[1:v]scale={midwidth}:-1,format=rgba[mid];"
              f"[2:v]scale=1400:800:force_original_aspect_ratio=increase,"
              f"crop=1280:720:x='{fgx}':y=36,format=rgba[fg];"
              f"[bg][mid]overlay=x='{midx}':y='{midy}':shortest=1[scene];"
              f"[scene][fg]overlay=0:0:shortest=1,format=yuv420p[out]")
        output = OUT / f'ujecie-{i:02}.mp4'
        cmd=[FF,'-y','-filter_complex_threads','1']
        for p in [layers/f'{i:02}-tlo.png', mid, fg]:
            cmd += ['-loop','1','-framerate',str(FPS),'-i',str(p)]
        cmd += ['-filter_complex',vf,'-map','[out]','-t',str(dur),'-r',str(FPS),
                '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',
                '-movflags','+faststart','-loglevel','error',str(output)]
        run(cmd)
        print(f'Ujęcie {i}/8 gotowe', flush=True)

# Przenikanie krótsze przy ujęciach akcji, dłuższe przy otwarciu i zakończeniu.
transitions=[.5,.35,.25,.2,.35,.4,.5]
cmd=[FF,'-y','-filter_complex_threads','1']
for i in range(1,9): cmd += ['-i',str(OUT/f'ujecie-{i:02}.mp4')]
filters=[f'[{i}:v]settb=AVTB,setpts=PTS-STARTPTS[v{i}]' for i in range(8)]
prev='v0'; elapsed=float(DURATIONS[0])
for i, tr in enumerate(transitions,1):
    elapsed -= tr
    filters.append(f'[{prev}][v{i}]xfade=transition=fade:duration={tr}:offset={elapsed:.3f}[x{i}]')
    prev=f'x{i}'; elapsed += DURATIONS[i]
filters.append(f'[{prev}]fade=t=in:st=0:d=0.5,fade=t=out:st={elapsed-.6:.3f}:d=0.6,format=yuv420p[out]')
cmd += ['-filter_complex',';'.join(filters),'-map','[out]','-r',str(FPS),'-c:v','libx264',
        '-preset','medium','-crf','18','-movflags','+faststart','-loglevel','error',
        str(OUT/'echo-otchlani-paralaksa-v2.mp4')]
run(cmd)
print('Montaż gotowy.', flush=True)
