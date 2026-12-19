#!/usr/bin/env python3
"""Powolny przejazd boczny, minimalny ręczny dryf, oddzielne tło i postać."""
from pathlib import Path
import math, subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
r=Path(__file__).resolve().parent.parent;a=r/'docs/warstwy-wojownik'
W,H,FPS,D=1280,720,24,20
bg=cv2.imread(str(a/'tlo-brama.jpg'));hero=cv2.imread(str(a/'wojownik-przezroczysty.png'),cv2.IMREAD_UNCHANGED)
height=455;width=round(hero.shape[1]*height/hero.shape[0]);hero=cv2.resize(hero,(width,height),interpolation=cv2.INTER_LANCZOS4)
figure=np.zeros((900,1600,4),np.uint8);px,py=700,335;figure[py:py+height,px:px+width]=hero
# Miękki cień w planie postaci.
shadow=np.zeros((900,1600,4),np.uint8);cv2.ellipse(shadow,(px+95,py+height-4),(76,13),0,0,360,(2,4,6,90),-1);shadow[:,:,3]=cv2.GaussianBlur(shadow[:,:,3],(0,0),10)
def transform(img,s,cx,cy):
 m=np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]])
 return cv2.warpAffine(img,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if img.ndim==3 and img.shape[2]==3 else cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 alpha=fg[:,:,3:4].astype(np.float32)/255
 return (fg[:,:,:3]*alpha+base*(1-alpha)).astype('uint8')
def frame(n):
 t=n/FPS;u=t/D
 # Jednostajna główna jazda, w przeciwieństwie do mocnych przyspieszeń na środku.
 # Ręczny dryf poniżej 1.5 piksela na obrazie.
 cx=720+150*u+1.1*math.sin(t*.43);cy=451+.65*math.sin(t*.52+.5)
 s=.955+.010*u
 result=transform(bg,s,cx,cy)
 result=over(result,transform(shadow,s*1.004,cx-5*u,cy))
 result=over(result,transform(figure,s*1.004,cx-5*u,cy))
 fade=max(0,min(1,t/1.0,(D-t)/1.2))
 return (result*fade).astype(np.uint8)
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp);v=tmp/'video.mp4'
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(v)],stdin=subprocess.PIPE)
 for n in range(D*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(v),'-i',str(r/'docs/wojownik-10-ujec-film.mp4'),'-t',str(D),'-map','0:v','-map','1:a','-af','afade=t=out:st=18.5:d=1.5','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(r/'docs/wojownik-powolny-najazd.mp4')],check=True)
