#!/usr/bin/env python3
"""Proceduralne efekty do gotowego montazu. Python 3 + Pillow + imageio-ffmpeg.
Bez zmian w oryginalnych ujeciach; oryginalna narracja jest kopiowana bez rekompresji.
"""
from pathlib import Path
import math, random, subprocess, sys, tempfile
from PIL import Image
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'film-final/echoes-of-the-abyss-work-in-progress.mp4'
OUT=ROOT/'film-final/echoes-of-the-abyss-swietliki.mp4'
TEST='--test' in sys.argv
if TEST: OUT=Path('/tmp/efekty-test.mp4')
ff=imageio_ffmpeg.get_ffmpeg_exe()
random.seed(4582)

def sprite(path, rgb, size=64):
    im=Image.new('RGBA',(size,size)); px=im.load(); c=(size-1)/2
    for y in range(size):
        for x in range(size):
            r=math.hypot(x-c,y-c)
            a=120*math.exp(-(r/5.0)**2)+38*math.exp(-(r/14.0)**2)
            px[x,y]=(*rgb,min(190,round(a)))
    im.save(path)

def flare(path, size=512):
    im=Image.new('RGBA',(size,size)); px=im.load(); c=(size-1)/2
    for y in range(size):
        for x in range(size):
            dx=x-c;dy=y-c
            a=31*math.exp(-((dx/110)**2+(dy/110)**2))
            a+=19*math.exp(-((dx/230)**2+(dy/5)**2))
            a+=15*math.exp(-((dx/7)**2+(dy/185)**2))
            px[x,y]=(255,218,152,min(65,round(a)))
    im.save(path)

with tempfile.TemporaryDirectory(prefix='echo-fx-') as td:
    td=Path(td);cyan=td/'cyan.png';gold=td/'gold.png';burst=td/'flare.png'
    sprite(cyan,(120,236,245));sprite(gold,(255,213,137));flare(burst)
    cmd=[ff,'-y','-filter_complex_threads','1','-i',str(SOURCE)]
    for image in [cyan,gold,burst]:cmd+=['-loop','1','-framerate','30','-i',str(image)]
    f=['[0:v]format=yuv444p[base]']
    count=7
    for input_id,prefix in [(1,'c'),(2,'g')]:
        labels=''.join(f'[{prefix}{i}]' for i in range(count))
        f.append(f'[{input_id}:v]format=rgba,split={count}{labels}')
    previous='base'; n=0
    for prefix in ['c','g']:
        for i in range(count):
            base_x=random.randint(30,1220); base_y=random.randint(0,719)
            speed=random.uniform(2.0,6.0); sway=random.uniform(5,20)
            phase=random.uniform(0,6.28); period=random.uniform(3.5,6.5)
            rate=random.uniform(-.7,.7)
            # Mala czastka z gladka zmiana jasnosci; geq dziala tylko na 64x64.
            a=f'alpha(X,Y)*(0.30+0.48*(0.5+0.5*sin(2*PI*T/{period:.3f}+{phase:.3f})))'
            sprite_label=f's{n}'; out=f'p{n}'
            f.append(f"[{prefix}{i}]geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{a}',format=rgba[{sprite_label}]")
            x=f'mod({base_x}+{sway:.2f}*sin(t/7+{phase:.3f})+({rate:.3f})*t+1360,1360)-40'
            y=f'mod({base_y}+840-{speed:.2f}*t+840*10,840)-50'
            f.append(f"[{previous}][{sprite_label}]overlay=x='{x}':y='{y}':format=yuv444:shortest=1:enable='between(t,4,116)'[{out}]")
            previous=out;n+=1
    f.append('[3:v]format=rgba,split=2[f0][f1]')
    for i,(x,y,offset) in enumerate([(720,30,0.0),(60,50,1.9)]):
        # Pojedyncze, lagodne rozblyski co kilkanascie sekund.
        a=f'alpha(X,Y)*0.58*pow(max(0,sin(2*PI*T/21+{offset})),8)'
        label=f'fl{i}'; out=f'l{i}'
        f.append(f"[f{i}]geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{a}',format=rgba[{label}]")
        f.append(f"[{previous}][{label}]overlay=x='{x}+12*sin(t/13)':y='{y}':format=yuv444:shortest=1:enable='between(t,5,115)'[{out}]")
        previous=out
    f.append(f'[{previous}]format=yuv420p[vout]')
    cmd+=['-filter_complex',';'.join(f),'-map','[vout]','-map','0:a:0','-c:v','libx264','-preset','veryfast','-crf','19',
          '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart','-shortest']
    if TEST:cmd+=['-t','12']
    cmd+=['-loglevel','error',str(OUT)]
    subprocess.run(cmd,check=True)
    print('Gotowe:',OUT,flush=True)
