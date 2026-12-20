#!/usr/bin/env python3
"""Proba 2.5D ujecia 01: Python 3, pillow, numpy, imageio-ffmpeg.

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
OUT = ROOT / 'proba-25d-ujecie-01'
OUT.mkdir(exist_ok=True)
W, H, FPS, SECONDS = 1280, 720, 30, 8

with ZipFile(ROOT/'echo-otchlani-warstwy-01-08.zip') as z:
    def load(name):
        return Image.open(io.BytesIO(z.read('warstwy-ujec/'+name))).convert('RGB')
    back = load('01-tlo.png')
    mid = load('01-srodek-green.png')
    front = load('01-przod-green.png')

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
reef=cover(front).filter(ImageFilter.GaussianBlur(.45))
# Wieza i jej podstawa: dolny brzeg pod rafa, nie wisi w przestrzeni.
# Niebieskawy koloryt i lekka mgla glebi dopasowuja latarnie do otoczenia.
m = np.asarray(mid).copy().astype(np.float32)
m[:,:,0] = m[:,:,0]*.87+2
m[:,:,1] = m[:,:,1]*.96+3
m[:,:,2] = m[:,:,2]*1.07+5
mid = Image.fromarray(m.clip(0,255).astype('uint8'),'RGBA')
tower=Image.new('RGBA',(W,H),(0,0,0,0))
# Miekki cien kontaktowy w poblizu podstawy ukryty czesciowo za pierwszym planem.
shadow=Image.new('RGBA',(W,H),(0,0,0,0))
sd=ImageDraw.Draw(shadow)
sd.ellipse((425,574,835,640),fill=(0,13,18,125))
shadow=shadow.filter(ImageFilter.GaussianBlur(20))
tower.alpha_composite(shadow)
scaled=mid.resize((1000,round(mid.height*1000/mid.width)),Image.Resampling.LANCZOS)
tower.alpha_composite(scaled,(140,305))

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




# Najazd w glab, bez ruchu w pionie; bliski plan wychodzi poza kadr.
FPS=30; DURATION=45; NEAR_DEPTH=1.48; END_Z=1.33

def easing(v):
    v=max(0.,min(1.,v))
    return v*v*v*(v*(v*6-15)+10)

def render_frame(t, debug=False):
    u=easing(t/DURATION)
    z=END_Z*u
    # Stale x/y: wspolna kamera nie unosi sie ani nie przesuwa na boki.
    frame=project(background,12,0,z,1.06)
    frame.alpha_composite(rays)
    frame.alpha_composite(draw_particles(t,0))
    frame.alpha_composite(project(tower,7,0,z,1.0))
    near=project(reef,NEAR_DEPTH,0,z,1.08)
    if debug: print(f't={t:>2}  near scale={1.08*NEAR_DEPTH/(NEAR_DEPTH-z):.2f}  bbox={near.getchannel("A").getbbox()}')
    frame.alpha_composite(near)
    frame.alpha_composite(draw_particles(t,1))
    return frame.convert('RGB')

import sys
if '--preview' in sys.argv:
    for t in [0,10,20,30,40,45]: render_frame(t,True).save(f'/tmp/za-koral-{t:02}.jpg',quality=90)
    sys.exit(0)

ff=imageio_ffmpeg.get_ffmpeg_exe()
out=OUT/'najazd-za-koralowiec-45s.mp4'
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
     '-r',str(FPS),'-i','-','-an','-vf','fade=t=in:st=0:d=1.2,fade=t=out:st=43.5:d=1.5',
     '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
     '-movflags','+faststart',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for n in range(FPS*DURATION):
        p.stdin.write(render_frame(n/FPS).tobytes())
        if n%(FPS*10)==0: print(f'Render: {n//FPS}/{DURATION} s',flush=True)
    p.stdin.close()
    if p.wait()!=0: raise RuntimeError('Blad FFmpeg')
except BaseException:
    p.kill(); p.wait(); raise
print('Gotowe:',out)
