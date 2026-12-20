#!/usr/bin/env python3
"""Proba 2.5D ujecia 05: Python 3, pillow, numpy, imageio-ffmpeg.

Renderuje trzy istniejace plaszczyzny graficzne z modelem przesuwanej kamery
perspektywicznej oraz dwoma proceduralnymi planami czasteczek. Obliczenia
transformacji sa zmiennoprzecinkowe i probkowane subpikselowo.
"""
from pathlib import Path
from zipfile import ZipFile
import io, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'proba-25d-ujecie-05'
OUT.mkdir(exist_ok=True)
W, H, FPS, SECONDS = 1280, 720, 30, 8

with ZipFile(ROOT/'echo-otchlani-warstwy-01-08.zip') as z:
    def load(name):
        return Image.open(io.BytesIO(z.read('warstwy-ujec/'+name))).convert('RGB')
    back = load('05-tlo.png')
    mid = load('05-srodek-green.png')
    front = load('05-przod-green.png')

def key(img):
    rgb = np.asarray(img).astype(np.float32)
    r, g, b = [rgb[:,:,i] for i in range(3)]
    diff = g-np.maximum(r,b)
    # Miekka krawedz i redukcja zielonego odbicia.
    a = np.clip((85-diff)/60, 0, 1)
    rgb[:,:,1] = np.where((a < .995) & (g > np.maximum(r,b)),
                           np.minimum(g,np.maximum(r,b)*1.08+5),g)
    return Image.fromarray(np.dstack((rgb,a*255)).clip(0,255).astype(np.uint8),'RGBA')

mid, front = key(mid), key(front)

def cover(image):
    factor=max(W/image.width,H/image.height)
    wh=(round(image.width*factor),round(image.height*factor))
    im=image.resize(wh,Image.Resampling.LANCZOS)
    left=(wh[0]-W)//2; top=(wh[1]-H)//2
    return im.crop((left,top,left+W,top+H)).convert('RGBA')

background=cover(back).filter(ImageFilter.GaussianBlur(.25))
# Niewielkie narzedzia przy dolnej krawedzi zamiast dominujacej ramy.
bridge=Image.new('RGBA',(W,H),(0,0,0,0))
bridge.alpha_composite(cover(front).filter(ImageFilter.GaussianBlur(.3)),(0,180))
# Oryginalna ilustracja zawierala dwa roboty; maskujemy dolny duplikat.
a=np.array(mid)
a[365:, :290, 3]=0
crew=Image.fromarray(a,'RGBA')
heroes=Image.new('RGBA',(W,H),(0,0,0,0))
shade=Image.new('RGBA',(W,H),(0,0,0,0))
d=ImageDraw.Draw(shade)
d.ellipse((110,620,1170,716),fill=(1,12,18,70))
heroes.alpha_composite(shade.filter(ImageFilter.GaussianBlur(20)))
size=(1120,round(mid.height*1120/mid.width))
heroes.alpha_composite(crew.resize(size,Image.Resampling.LANCZOS),(80,90))
# Miekka zlota poswiata za rdzeniem jako niezalezny plan.
glow=Image.new('RGBA',(W,H),(0,0,0,0))
gd=ImageDraw.Draw(glow)
gd.ellipse((410,195,685,505),fill=(255,174,50,60))
glow=glow.filter(ImageFilter.GaussianBlur(65))

# Model punktowego aparatu; glebia plyt: wieksze Z oznacza dalszy plan.
# Niewielki najazd i ruch boczny maja to samo zrodlo we wspolnej kamerze.
def project(im, z, camera_x, camera_z, base_scale, camera_y=0):
    s=base_scale*z/(z-camera_z)
    dx=-(camera_x/(z-camera_z))*W
    dy=-(camera_y/(z-camera_z))*H
    cx,cy=W/2,H/2
    inv=(1/s,0,cx-(cx+dx)/s,0,1/s,cy-(cy+dy)/s)
    return im.transform((W,H),Image.Transform.AFFINE,inv,
                        resample=Image.Resampling.BICUBIC,fillcolor=(0,0,0,0))

# Rozproszone wiazki swiatla: osobna, subtelna warstwa atmosferyczna.
rays=Image.new('RGBA',(W,H),(0,0,0,0))
rd=ImageDraw.Draw(rays)
rd.polygon([(520,-40),(600,-40),(385,720),(265,720)],fill=(114,204,218,12))
rd.polygon([(680,-40),(735,-40),(705,720),(590,720)],fill=(137,221,226,10))
rays=rays.filter(ImageFilter.GaussianBlur(35))

random.seed(53421)
particles=[(random.uniform(-80,W+80),random.uniform(-100,H+100),
            random.uniform(.55,2.0),random.uniform(25,80),random.uniform(4,13),
            random.choice([0,0,0,1])) for _ in range(80)]

def draw_particles(t, category):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for x,y,r,opacity,speed,cat in particles:
        if cat!=category: continue
        yy=(y-speed*t)%(H+80)-40
        xx=x+math.sin(t*.5+y)*2.3
        a=int(opacity*(.82+.18*math.sin(t*.8+x)))
        d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(161,225,228,a))
    return im




# Ciagly, wolny najazd z lagodnym przesunieciem podczas naprawy.
FPS=30; DURATION=24

def easing(v):
    v=max(0.,min(1.,v))
    return v*v*v*(v*(v*6-15)+10)

def render_frame(t):
    p=easing(t/DURATION)
    z=1.05*p
    camx=.08*p
    camy=-.06*p
    frame=project(background,12,camx,z,1.08,camy)
    frame.alpha_composite(rays)
    frame.alpha_composite(draw_particles(t,0))
    light=project(glow,5.2,camx,z,1.0,camy)
    strength=.7+.3*math.sin(math.pi*t/DURATION)**2
    light.putalpha(light.getchannel('A').point(lambda a: round(a*strength)))
    frame.alpha_composite(light)
    frame.alpha_composite(project(heroes,5.2,camx,z,1.0,camy))
    frame.alpha_composite(project(bridge,3.2,camx,z,1.08,camy))
    frame.alpha_composite(draw_particles(t,1))
    return frame.convert('RGB')

import sys
if '--preview' in sys.argv:
    for t in [0,8,16,24]: render_frame(t).save(f'/tmp/scena05-{t:02}.jpg',quality=90)
    sys.exit(0)
ff=imageio_ffmpeg.get_ffmpeg_exe()
out=OUT/'ujecie-05-naprawa-rdzenia-24s.mp4'
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
     '-r',str(FPS),'-i','-','-an','-vf','fade=t=in:st=0:d=1.0,fade=t=out:st=23.0:d=1.0',
     '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
     '-movflags','+faststart',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for n in range(FPS*DURATION):
        p.stdin.write(render_frame(n/FPS).tobytes())
        if n%(FPS*6)==0: print(f'Render: {n//FPS}/{DURATION} s',flush=True)
    p.stdin.close()
    if p.wait()!=0: raise RuntimeError('Blad FFmpeg')
except BaseException:
    p.kill();p.wait();raise
print('Gotowe:',out)
