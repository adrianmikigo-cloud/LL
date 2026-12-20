#!/usr/bin/env python3
"""Proba 2.5D ujecia 07: Python 3, pillow, numpy, imageio-ffmpeg.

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
OUT = ROOT / 'proba-25d-ujecie-07'
OUT.mkdir(exist_ok=True)
W, H, FPS, SECONDS = 1280, 720, 30, 8

with ZipFile(ROOT/'echo-otchlani-warstwy-01-08.zip') as z:
    def load(name):
        return Image.open(io.BytesIO(z.read('warstwy-ujec/'+name))).convert('RGB')
    back = load('07-tlo.png')
    mid = Image.open(ROOT/'proba-25d-ujecie-07/bohaterowie-zwyciestwo-green.png').convert('RGB')
    front = load('07-przod-green.png')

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

# Ten sam balans barw i ekspozycji we wszystkich planach.
def warm_balance(img):
    a=np.asarray(img.convert('RGBA')).astype(np.float32).copy()
    a[:,:,0]=a[:,:,0]*1.02+2
    a[:,:,1]=a[:,:,1]*1.00+1
    a[:,:,2]=a[:,:,2]*.94+1
    return Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')

background=warm_balance(cover(back)).filter(ImageFilter.GaussianBlur(.25))
bridge=warm_balance(cover(front)).filter(ImageFilter.GaussianBlur(.3))
mid=warm_balance(mid)
heroes=Image.new('RGBA',(W,H),(0,0,0,0))
size=(1100,round(mid.height*1100/mid.width))
heroes.alpha_composite(mid.resize(size,Image.Resampling.LANCZOS),(80,190))
# Jedna mapa swiatla lampy, nalozona po zlozeniu na wszystkie plany.
yy,xx=np.mgrid[0:H,0:W]
falloff=np.exp(-(((xx-640)/520)**2+((yy-210)/430)**2)*1.4)
light_rgba=np.zeros((H,W,4),dtype=np.uint8)
light_rgba[:,:,0]=255; light_rgba[:,:,1]=211; light_rgba[:,:,2]=139
light_rgba[:,:,3]=np.clip(4+36*falloff,0,255).astype(np.uint8)
lightmap=Image.fromarray(light_rgba,'RGBA')
# Cienki dodatkowy poblask oka Oto porusza sie razem z warstwa bohaterow.
eye=Image.new('RGBA',(W,H),(0,0,0,0))
ed=ImageDraw.Draw(eye)
ed.ellipse((825,381,851,407),fill=(60,228,244,120))
eye=eye.filter(ImageFilter.GaussianBlur(10))
ed=ImageDraw.Draw(eye)
ed.ellipse((835,391,841,397),fill=(155,248,255,155))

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




# Jeden ciagly lagodny luk, naturalne swiatlo na wszystkich warstwach.
FPS=30; DURATION=24

def easing(v):
    v=max(0.,min(1.,v))
    return v*v*v*(v*(v*6-15)+10)

def render_frame(t):
    p=easing(t/DURATION)
    theta=math.pi*p/2
    z=.85*math.sin(theta)
    camx=-.08*math.sin(theta)
    camy=-.38*(1-math.cos(theta))
    frame=project(background,12,camx,z,1.10,camy)
    frame.alpha_composite(draw_particles(t,0))
    frame.alpha_composite(project(heroes,5.2,camx,z,1.0,camy))
    led=project(eye,5.2,camx,z,1.0,camy)
    pulse=.45+.55*(.5+.5*math.sin(2*math.pi*t/3.6))
    led.putalpha(led.getchannel('A').point(lambda a: round(a*pulse)))
    frame.alpha_composite(led)
    frame.alpha_composite(project(bridge,3.4,camx,z,1.08,camy))
    frame.alpha_composite(draw_particles(t,1))
    # Wspolna mapa po kompozycji obejmuje tlo, postacie i pierwszy plan.
    light=project(lightmap,12,camx,z,1.10,camy)
    frame.alpha_composite(light)
    return frame.convert('RGB')

import sys
if '--preview' in sys.argv:
    for t in [0,8,16,24]: render_frame(t).save(f'/tmp/scena07-{t:02}.jpg',quality=90)
    sys.exit(0)
ff=imageio_ffmpeg.get_ffmpeg_exe()
out=OUT/'ujecie-07-zwyciestwo-24s.mp4'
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
