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
tower.alpha_composite(scaled,(140,260))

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



# Jedna ciagla, 60-sekundowa sciezka kamery. Punkty posrednie laczymy
# krzywa Hermite'a o ciaglych predkosciach, bez zatrzyman miedzy etapami.
KEYS = [
    (0,  0.00,  0.00, 0.00),
    (10,-0.05, -0.20, 0.02),
    (20,-0.13, -0.52, 0.06),
    (30,-0.22, -0.90, 0.11),
    (40,-0.31, -1.25, 0.18),
    (50,-0.29, -1.48, 0.27),
    (60,-0.16, -1.50, 0.38),
]

def camera(t):
    t=max(0.0,min(60.0,t))
    for i in range(len(KEYS)-1):
        a,b=KEYS[i],KEYS[i+1]
        if t<=b[0]: break
    span=b[0]-a[0]; u=(t-a[0])/span
    h00=2*u**3-3*u**2+1; h10=u**3-2*u**2+u
    h01=-2*u**3+3*u**2; h11=u**3-u**2
    result=[]
    for c in range(1,4):
        m0=0 if i==0 else (b[c]-KEYS[i-1][c])/(b[0]-KEYS[i-1][0])
        m1=0 if i+1==len(KEYS)-1 else (KEYS[i+2][c]-a[c])/(KEYS[i+2][0]-a[0])
        result.append(h00*a[c]+h10*span*m0+h01*b[c]+h11*span*m1)
    return result # x, y, z

def frame_at(t):
    camx,camy,camz=camera(t)
    # Zapas tla daje najwyzszy uzyteczny zakres unoszenia bez pustych krawedzi.
    frame=project(background,12,camx,camz,1.35,camy)
    frame.alpha_composite(rays)
    frame.alpha_composite(draw_particles(t,0))
    frame.alpha_composite(project(tower,7,camx,camz,1.0,camy))
    # Dopasowanie pionowe do podstawy latarni zapobiega przeswitom przy unoszeniu.
    reef_y=camy*(4.5-camz)/(7-camz)
    frame.alpha_composite(project(reef,4.5,camx,camz,1.14,reef_y))
    frame.alpha_composite(draw_particles(t,1))
    return frame.convert('RGB')

import sys
if '--preview' in sys.argv:
    for t in [0,15,30,45,59]: frame_at(t).save(f'/tmp/paralaksa-przelot-{t:02}.jpg',quality=90)
    print('Zapisano klatki kontrolne.')
    sys.exit(0)

FPS=30; DURATION=60
ff=imageio_ffmpeg.get_ffmpeg_exe()
out=OUT/'paralaksa-powolny-przelot-60s.mp4'
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
     '-r',str(FPS),'-i','-','-an','-vf','fade=t=in:st=0:d=1.2,fade=t=out:st=58.5:d=1.5',
     '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
     '-movflags','+faststart',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for n in range(FPS*DURATION):
        p.stdin.write(frame_at(n/FPS).tobytes())
        if n%(FPS*10)==0: print(f'Render: {n//FPS}/{DURATION} s',flush=True)
    p.stdin.close()
    if p.wait()!=0: raise RuntimeError('FFmpeg nie zakonczyl renderowania')
except BaseException:
    p.kill();p.wait();raise
print('Gotowe:',out)
