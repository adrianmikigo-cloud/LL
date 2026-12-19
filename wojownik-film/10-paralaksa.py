#!/usr/bin/env python3
"""Montaż 30 s: osobne plany, najazdy kamery, pył i dźwięk.
Wymaga warstw wygenerowanych przez warstwy-10-przygotuj.py.
"""
from pathlib import Path
import math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
root=Path(__file__).resolve().parent.parent;assets=root/'wojownik-film/warstwy-10'
W,H,FPS=1280,720,24
backgrounds=[cv2.imread(str(assets/f'{i:02}-tlo.jpg')) for i in range(1,11)]
fronts=[cv2.imread(str(assets/f'{i:02}-front.png'),cv2.IMREAD_UNCHANGED) for i in range(1,11)]
rng=np.random.default_rng(2026)
particles=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(2,8),rng.uniform(0,6)) for _ in range(38)]
def warp(im,s,cx,cy):
 M=np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*cy]])
 return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def frame(n):
 t=n/FPS;i=n//(FPS*3);u=(t-i*3)/3;e=u*u*(3-2*u);dr=1 if i%2==0 else -1
 # osobne transformacje dla planu bliskiego i dalszego
 s=.85+.035*e;cx=800+dr*(e-.5)*45;cy=450-9*e
 bg=warp(backgrounds[i],s,cx,cy)
 fg=warp(fronts[i],s*(1+.014*e),cx+dr*18*e,cy+7*e)
 alpha=fg[:,:,3:4].astype(np.float32)*(1/255)
 out=(fg[:,:,:3]*alpha+bg*(1-alpha)).astype(np.uint8)
 # Pył porusza się niezależnie od ilustracji.
 overlay=out.copy()
 for x,y,speed,phase in particles:
  px=int((x+dr*(t*speed+9*math.sin(t*.6+phase)))%W);py=int((y-t*speed*.6)%H)
  c=int(105+40*math.sin(t+phase));cv2.circle(overlay,(px,py),1,(c,c,c),-1,cv2.LINE_AA)
 out=cv2.addWeighted(out,.76,overlay,.24,0)
 # Subtelne filmowe przejścia do ciemności.
 fade=max(0,min(1,u/.07,(1-u)/.07));return (out*(.30+.70*fade)).astype(np.uint8)
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 raw=Path(td)/'video.mp4'
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(30*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait(): raise RuntimeError('encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(root/'docs/wojownik-10-ujec-film.mp4'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(root/'docs/wojownik-10-paralaksa.mp4')],check=True)
