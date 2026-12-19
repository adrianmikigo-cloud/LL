#!/usr/bin/env python3
"""Powolna jazda boczna na trzech niezależnych planach, 20 s."""
from pathlib import Path
import math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
r=Path(__file__).resolve().parent.parent;a=r/'docs/warstwy-wojownik'
W,H,FPS,D=1280,720,24,20
bg=cv2.imread(str(a/'tlo-brama.jpg'));hero=cv2.imread(str(a/'wojownik-przezroczysty.png'),cv2.IMREAD_UNCHANGED)
height=455;width=round(hero.shape[1]*height/hero.shape[0]);hero=cv2.resize(hero,(width,height),interpolation=cv2.INTER_LANCZOS4)
fig=np.zeros((900,1600,4),np.uint8);fig[335:335+height,700:700+width]=hero
shadow=np.zeros_like(fig);cv2.ellipse(shadow,(795,786),(76,13),0,0,360,(2,4,6,90),-1);shadow[:,:,3]=cv2.GaussianBlur(shadow[:,:,3],(0,0),10)
column=cv2.imread(str(a/'kolumna-przezroczysta.png'),cv2.IMREAD_UNCHANGED)
# Kolumna znacznie bliżej kamery: duża, zmiękczona i częściowo poza kadrem.
h=900;w=round(column.shape[1]*h/column.shape[0]);column=cv2.resize(column,(w,h),interpolation=cv2.INTER_LANCZOS4);column=cv2.GaussianBlur(column,(3,3),.65)
column2=cv2.flip(column,1)
def transform(img,s,cx,cy):
 m=np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]])
 return cv2.warpAffine(img,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if img.shape[2]==3 else cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 a=fg[:,:,3:4].astype(np.float32)/255;return (fg[:,:,:3]*a+base*(1-a)).astype(np.uint8)
def put(base,obj,x,y):
 x,y=int(x),int(y);x0=max(0,x);y0=max(0,y);x1=min(W,x+obj.shape[1]);y1=min(H,y+obj.shape[0]);
 if x0<x1 and y0<y1:base[y0:y1,x0:x1]=over(base[y0:y1,x0:x1],obj[y0-y:y1-y,x0-x:x1-x])
 return base
def frame(n):
 t=n/FPS;u=t/D; sway=math.sin(t*.38)*1.0;cx=750+100*u+sway;cy=451+.5*math.sin(t*.45);s=.955+.006*u
 out=transform(bg,s,cx,cy)
 # Środkowy plan pokonuje większą drogę niż brama.
 for layer in (shadow,fig):out=over(out,transform(layer,s,cx+65*u,cy))
 # Pierwszy plan ma największy przesuw w tym samym kierunku.
 put(out,column,190-410*u+sway,-105);put(out,column2,1430-410*u+sway,-105)
 fade=max(0,min(1,t/.8,(D-t)/1))
 return (out*fade).astype('uint8')
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as tmp:
 v=Path(tmp)/'video.mp4';p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(v)],stdin=subprocess.PIPE)
 for n in range(D*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait():raise RuntimeError('encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(v),'-i',str(r/'docs/wojownik-10-ujec-film.mp4'),'-t',str(D),'-map','0:v','-map','1:a','-af','afade=t=out:st=18.5:d=1.5','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(r/'docs/wojownik-paralaksa-wyrazna.mp4')],check=True)
