#!/usr/bin/env python3
"""Proba 2.5D ujecia 02: Python 3, pillow, numpy, imageio-ffmpeg.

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
OUT = ROOT / 'proba-25d-ujecie-02'
OUT.mkdir(exist_ok=True)
W, H, FPS, SECONDS = 1280, 720, 30, 8

with ZipFile(ROOT/'echo-otchlani-warstwy-01-08.zip') as z:
    def load(name):
        return Image.open(io.BytesIO(z.read('warstwy-ujec/'+name))).convert('RGB')
    back = load('02-tlo.png')
    mid = load('02-srodek-green.png')
    front = load('02-przod-green.png')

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
bridge=cover(front).filter(ImageFilter.GaussianBlur(.3))
# Oddzielona warstwa statycznych bohaterow; stopy ustawione na stopniach.
heroes=Image.new('RGBA',(W,H),(0,0,0,0))
shadow=Image.new('RGBA',(W,H),(0,0,0,0))
sd=ImageDraw.Draw(shadow)
sd.ellipse((465,557,568,588),fill=(1,12,18,100))
sd.ellipse((702,557,812,588),fill=(1,12,18,100))
heroes.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(11)))
m=np.asarray(mid).copy().astype(np.float32)
m[:,:,0]=m[:,:,0]*.90+2
m[:,:,1]=m[:,:,1]*.97+2
m[:,:,2]=m[:,:,2]*1.06+3
mid=Image.fromarray(m.clip(0,255).astype('uint8'),'RGBA')
scaled=mid.resize((1000,round(mid.height*1000/mid.width)),Image.Resampling.LANCZOS)
heroes.alpha_composite(scaled,(140,175))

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




# Ciagly luk kamery: najazd lagodnie przechodzi we wznoszenie.
FPS=30; DURATION=24

def easing(v):
    v=max(0.,min(1.,v))
    return v*v*v*(v*(v*6-15)+10)

def render_frame(t):
    # Wspolny kat parametryzuje jeden gladki luk w plaszczyznie glebia/wysokosc.
    # Jedno easing na calym ruchu zapewnia brak postoju miedzy fazami.
    p=easing(t/DURATION)
    theta=(math.pi/2)*p
    z=2.0*math.sin(theta)
    camy=-2.35*(1-math.cos(theta))
    # Dodatkowy niewielki zapas tla zapobiega odslonieciu pustych brzegow.
    bgscale=1.06+0.21*p
    frame=project(background,12,0,z,bgscale,camy)
    frame.alpha_composite(rays)
    frame.alpha_composite(draw_particles(t,0))
    # Most stanowi podloze, dlatego postacie rysujemy po nim.
    frame.alpha_composite(project(bridge,6,0,z,1.06,camy))
    frame.alpha_composite(project(heroes,4.8,0,z,1.0,camy))
    frame.alpha_composite(draw_particles(t,1))
    return frame.convert('RGB')

import sys
if '--preview' in sys.argv:
    for t in [0,4,8,12,16,20,24]: render_frame(t).save(f'/tmp/scena02-luk-{t:02}.jpg',quality=90)
    sys.exit(0)
ff=imageio_ffmpeg.get_ffmpeg_exe()
out=OUT/'ujecie-02-plynny-luk-wyzsze-wznoszenie-24s.mp4'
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
