#!/usr/bin/env python3
"""Trzy sceny z osobnymi postaciami i pierwszym planem; nieruchome pozy 2D."""
from pathlib import Path
import math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
r=Path(__file__).resolve().parent.parent;a=r/'docs/warstwy-wojownik';W,H,FPS,D=1280,720,24,30
bgs=[cv2.imread(str(a/f'tlo-{n}.jpg')) for n in ('brama-mrok','konfrontacja','artefakt')]
hero=cv2.imread(str(a/'wojownik-przezroczysty.png'),-1);guard=cv2.imread(str(a/'straznik-przezroczysty.png'),-1);chain=cv2.imread(str(a/'lancuch-przezroczysty.png'),-1);column=cv2.imread(str(a/'kolumna-przezroczysta.png'),-1);rocks=cv2.imread(str(a/'kamienie-przezroczyste.png'),-1)
def resize_h(img,h):return cv2.resize(img,(round(img.shape[1]*h/img.shape[0]),h),interpolation=cv2.INTER_AREA)
col=cv2.GaussianBlur(resize_h(column,900),(3,3),.65); chain=cv2.GaussianBlur(resize_h(chain,650),(3,3),.8);rock=resize_h(rocks,285)
def place(img,h,x,y):
 img=resize_h(img,h);canvas=np.zeros((900,1600,4),np.uint8);h,w=img.shape[:2];canvas[y:y+h,x:x+w]=img;return canvas
hero_layers=[place(hero,500,370,300),None,place(hero,375,380,415)]
guard_layers=[place(guard,315,985,470),place(guard,740,850,65),place(guard,340,985,450)]
def warp(im,s,cx,cy):
 m=np.float32([[s,0,W/2-s*cx],[0,s,H/2-s*cy]])
 return cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if im.shape[2]==3 else cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 a=fg[:,:,3:4].astype(np.float32)/255;return (fg[:,:,:3]*a+base*(1-a)).astype(np.uint8)
def put(base,obj,x,y):
 x,y=int(x),int(y);x0=max(0,x);y0=max(0,y);x1=min(W,x+obj.shape[1]);y1=min(H,y+obj.shape[0])
 if x0<x1 and y0<y1:base[y0:y1,x0:x1]=over(base[y0:y1,x0:x1],obj[y0-y:y1-y,x0-x:x1-x])
 return base
def frame(n):
 t=n/FPS;i=n//240;local=t-i*10;u=local/10;dr=1 if i!=1 else -1
 cx=800+dr*(-40+80*u)+.6*math.sin(t*.4);cy=449+.5*math.sin(t*.45);s=.95+.009*u
 out=warp(bgs[i],s,cx,cy)
 # Bliscy i dalecy bohaterowie są osobnymi planami z niezależnym ruchem.
 out=over(out,warp(guard_layers[i],s,cx+dr*(28*u),cy))
 if hero_layers[i] is not None:out=over(out,warp(hero_layers[i],s,cx+dr*(67*u),cy))
 if i==0:put(out,col,130-270*u,-105)
 elif i==1:put(out,chain,100+300*u,-160)
 else:put(out,rock,1010-270*u,560)
 fade=max(0,min(1,local/.55,(10-local)/.55));return (out*(.12+.88*fade)).astype('uint8')
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 raw=Path(td)/'video.mp4';p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(D*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait():raise RuntimeError('encoding failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(r/'docs/wojownik-10-ujec-film.mp4'),'-t',str(D),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(r/'docs/wojownik-straznik-paralaksa.mp4')],check=True)
