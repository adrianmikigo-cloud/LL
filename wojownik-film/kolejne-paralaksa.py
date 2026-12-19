#!/usr/bin/env python3
"""Trzy ujęcia z osobnymi tłami, postacią i warstwą pierwszego planu."""
from pathlib import Path
import math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
r=Path(__file__).resolve().parent.parent;a=r/'docs/warstwy-wojownik';W,H,FPS,D=1280,720,24,30
bgs=[cv2.imread(str(a/f'tlo-{n}.jpg')) for n in ('przejscie','schody','artefakt')]
hero=cv2.imread(str(a/'wojownik-przezroczysty.png'),cv2.IMREAD_UNCHANGED)
column=cv2.imread(str(a/'kolumna-przezroczysta.png'),cv2.IMREAD_UNCHANGED)
rocks=cv2.imread(str(a/'kamienie-przezroczyste.png'),cv2.IMREAD_UNCHANGED)
col=cv2.resize(column,(round(column.shape[1]*900/column.shape[0]),900),interpolation=cv2.INTER_AREA);col=cv2.GaussianBlur(col,(3,3),.65)
rock=cv2.resize(rocks,(740,round(rocks.shape[0]*740/rocks.shape[1])),interpolation=cv2.INTER_AREA);rock=cv2.GaussianBlur(rock,(3,3),.7)
# Postać jest jedną nieruchomą, oddzielną warstwą.
figs=[];shadows=[]
for height,px,py in [(455,700,335),(360,870,430),(445,430,345)]:
 h=cv2.resize(hero,(round(hero.shape[1]*height/hero.shape[0]),height),interpolation=cv2.INTER_AREA)
 fig=np.zeros((900,1600,4),np.uint8);fig[py:py+height,px:px+h.shape[1]]=h;figs.append(fig)
 sh=np.zeros_like(fig);cv2.ellipse(sh,(px+int(height*.21),py+height-4),(60,12),0,0,360,(2,4,6,85),-1);sh[:,:,3]=cv2.GaussianBlur(sh[:,:,3],(0,0),10);shadows.append(sh)
def transform(img,s,cx,cy):
 m=np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]])
 return cv2.warpAffine(img,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if img.shape[2]==3 else cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 alpha=fg[:,:,3:4].astype(np.float32)/255;return (fg[:,:,:3]*alpha+base*(1-alpha)).astype(np.uint8)
def put(base,obj,x,y):
 x,y=int(x),int(y);x0=max(0,x);y0=max(0,y);x1=min(W,x+obj.shape[1]);y1=min(H,y+obj.shape[0])
 if x0<x1 and y0<y1:base[y0:y1,x0:x1]=over(base[y0:y1,x0:x1],obj[y0-y:y1-y,x0-x:x1-x])
 return base
def frame(n):
 t=n/FPS;i=n//(10*FPS);local=t-i*10;u=local/10;direction=1 if i!=1 else -1;sway=.6*math.sin(t*.4)
 s=.95+.008*u;cx=800+direction*(-45+90*u)+sway;cy=450+.5*math.sin(t*.5)
 out=transform(bgs[i],s,cx,cy)
 for layer in (shadows[i],figs[i]):out=over(out,transform(layer,s,cx+direction*55*u,cy))
 # Prawdziwe osobne plany: przedmioty mijają kamerę szybciej niż postać.
 if i==1:
  put(out,cv2.flip(col,1),1050+280*u,-105);put(out,rock,-420+280*u,590)
 else:
  put(out,col,150-280*u,-105);put(out,rock,990-280*u,590)
 fade=max(0,min(1,local/.5,(10-local)/.5));return (out*(.12+.88*fade)).astype('uint8')
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 raw=Path(td)/'video.mp4';p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(D*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait():raise RuntimeError('encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(r/'docs/wojownik-10-ujec-film.mp4'),'-t',str(D),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(r/'docs/wojownik-kolejne-ujecia-paralaksa.mp4')],check=True)
