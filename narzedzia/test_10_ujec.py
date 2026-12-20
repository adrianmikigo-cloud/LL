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
mid.save(OUT/'latarnia-maska.png')
front.save(OUT/'rafa-maska.png')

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


# Dziesiec alternatyw ruchu na tym samym kadrze. 6 sekund kazda, 60 lacznie.
from PIL import ImageFont
FPS=30
DURATION=6
items=[
 ('01', 'PRZEJAZD BOCZNY', 'WOLNY / W PRAWO'),
 ('02', 'PRZEJAZD BOCZNY', 'SZYBKI / W PRAWO'),
 ('03', 'PRZEJAZD BOCZNY', 'WOLNY / W LEWO'),
 ('04', 'NAJAZD KAMERY', 'BARDZO POWOLNY'),
 ('05', 'NAJAZD KAMERY', 'SZYBKI'),
 ('06', 'ODJAZD KAMERY', 'POWOLNY'),
 ('07', 'ODJAZD KAMERY', 'SZYBKI'),
 ('08', 'PRZEJAZD PO SKOSIE', 'POWOLNY'),
 ('09', 'RUCH PO LUKU', 'SYMULACJA 2.5D'),
 ('10', 'UJECIE LACZONE', 'PRZEJAZD + SZYBKI NAJAZD'),
]
font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font_bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
try:
    font_title=ImageFont.truetype(font_bold,22); font_small=ImageFont.truetype(font_path,15)
except OSError:
    font_title=font_small=ImageFont.load_default()

def label(item):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((27,25,450,110),radius=7,fill=(3,21,29,193),outline=(105,193,194,145),width=1)
    d.text((43,35),item[0]+'  /  '+item[1],font=font_title,fill=(239,247,242,245))
    d.text((44,73),item[2]+'   ·   6 s',font=font_small,fill=(158,220,217,235))
    return im
labels=[label(v) for v in items]

def smooth(v):
    v=max(0.0,min(1.0,v)); return v*v*(3-2*v)

def camera(shot, t):
    slow=smooth(t/6); quick=smooth((t-.5)/2.0)
    if shot==0: return -.25*slow,0,0
    if shot==1: return -.25*quick,0,0
    if shot==2: return .25*slow,0,0
    if shot==3: return 0,.62*slow,0
    if shot==4: return 0,.80*quick,0
    if shot==5: return 0,.70*(1-slow),0
    if shot==6: return 0,.70*(1-quick),0
    if shot==7: return -.25*slow,.25*slow,-.38*slow
    if shot==8: return -.23*math.sin(math.pi*slow),.38*math.sin(math.pi*slow),0
    return -.22*quick,.65*quick,0

ff=imageio_ffmpeg.get_ffmpeg_exe()
out=OUT/'test-10-ujec-60-sekund.mp4'
cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
     '-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','20',
     '-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for shot in range(len(items)):
        for n in range(FPS*DURATION):
            t=n/FPS
            camx,camz,camy=camera(shot,t)
            frame=project(background,12,camx,camz,1.14,camy)
            frame.alpha_composite(rays)
            frame.alpha_composite(draw_particles(t,0))
            frame.alpha_composite(project(tower,7,camx,camz,1.0,camy))
            frame.alpha_composite(project(reef,4.5,camx,camz,1.14,camy))
            frame.alpha_composite(draw_particles(t,1))
            frame.alpha_composite(labels[shot])
            p.stdin.write(frame.convert('RGB').tobytes())
        print(f'Ujecie {shot+1}/10 gotowe',flush=True)
    p.stdin.close()
    if p.wait()!=0: raise RuntimeError('FFmpeg nie zakonczyl renderowania')
except BaseException:
    p.kill();p.wait();raise
print('Gotowe:',out)
