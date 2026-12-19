#!/usr/bin/env python3
"""Wersja poprawiona: niezależne plany, cienie, nowe zakończenie, miękkie cięcia."""
from pathlib import Path
import math, subprocess, tempfile
import cv2,numpy as np,imageio_ffmpeg
r=Path(__file__).resolve().parent.parent;a=r/'docs/warstwy-wojownik';pan=r/'docs/panoramy-warstwy';W,H,FPS,D=1280,720,24,60

def scaled_h(im,h):return cv2.resize(im,(round(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA if im.shape[0]>h else cv2.INTER_CUBIC)
bgs=[scaled_h(cv2.imread(str(pan/f'{s}.jpg')),900) for s in ('dolina','sanktuarium','final')]
hero=cv2.imread(str(a/'wojownik-przezroczysty.png'),-1);guard=cv2.imread(str(a/'straznik-przezroczysty.png'),-1)
column=cv2.imread(str(a/'kolumna-przezroczysta.png'),-1);chain=cv2.imread(str(a/'lancuch-przezroczysty.png'),-1);rocks=cv2.imread(str(a/'kamienie-przezroczyste.png'),-1)
col=cv2.GaussianBlur(scaled_h(column,920),(5,5),1.0);chain=cv2.GaussianBlur(scaled_h(chain,680),(3,3),.7);rock=cv2.GaussianBlur(scaled_h(rocks,220),(5,5),.8)
def character(obj,h,x,y,width):
 img=scaled_h(obj,h);canvas=np.zeros((900,width,4),np.uint8);ih,iw=img.shape[:2];canvas[y:y+ih,x:x+iw]=img
 # Delikatny cień kontaktowy na oddzielnej warstwie o tym samym ruchu.
 sh=np.zeros_like(canvas);cv2.ellipse(sh,(x+int(iw*.35),y+ih-3),(int(iw*.37),11),0,0,360,(4,6,8,110),-1);sh[:,:,3]=cv2.GaussianBlur(sh[:,:,3],(0,0),9)
 return sh,canvas
widths=[x.shape[1] for x in bgs]
characters=[[(character(hero,250,1070,570,widths[0]),1.04)],[(character(hero,320,500,500,widths[1]),1.035),(character(guard,280,1160,535,widths[1]),1.02)],[(character(hero,310,1160,510,widths[2]),1.035),(character(guard,310,1760,510,widths[2]),1.02)]]
def warp(im,scale,x,y):
 m=np.float32([[scale,0,-x*scale],[0,scale,-y*scale]])
 return cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if im.shape[2]==3 else cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 a=fg[:,:,3:4].astype(np.float32)/255;return (fg[:,:,:3]*a+base*(1-a)).astype(np.uint8)
def put(base,obj,x,y):
 x,y=int(x),int(y);x0=max(0,x);y0=max(0,y);x1=min(W,x+obj.shape[1]);y1=min(H,y+obj.shape[0])
 if x0<x1 and y0<y1:base[y0:y1,x0:x1]=over(base[y0:y1,x0:x1],obj[y0-y:y1-y,x0-x:x1-x])
 return base
rng=np.random.default_rng(12);dust=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(1,5),rng.uniform(0,6)) for _ in range(22)]
def shot(i,local):
 t=i*20+local;u=min(1,max(0,local/20));bg=bgs[i];width=bg.shape[1]
 # Szybszy, łagodnie hamujący początek i długi powolny przejazd.
 progress=.19*(1-math.exp(-local/1.1))+.81*u;s=.82
 x=(width-W/s-8)*progress+4;y=(900-H/s)/2+.45*math.sin(t*.35)
 result=warp(bg,s,x,y)
 for (sh,layer),depth in characters[i]:
  result=over(result,warp(sh,s,x*depth,y));result=over(result,warp(layer,s,x*depth,y))
 # Naturalne, niezależne warstwy pierwszego planu, zakotwiczone poza kadrem.
 if i==0:put(result,col,100-240*u,-130);put(result,rock,1160-200*u,630)
 elif i==1:put(result,chain,95-180*u,-180);put(result,rock,1250-220*u,630)
 else:put(result,cv2.flip(col,1),1320-240*u,-130);put(result,rock,-430-160*u,635)
 overlay=result.copy()
 for x0,y0,sp,ph in dust:
  px=int((x0+t*sp)%W);py=int((y0-t*sp*.5)%H);v=int(95+30*math.sin(t*.4+ph));cv2.circle(overlay,(px,py),1,(v,v,v),-1,cv2.LINE_AA)
 return cv2.addWeighted(result,.84,overlay,.16,0)
def frame(n):
 t=n/FPS;i=min(2,n//(20*FPS));local=t-i*20;out=shot(i,local)
 # Obraz i ruch przechodzą miękko pomiędzy ujęciami, bez migania na czarno.
 if i<2 and local>=19.2:
  u=(local-19.2)/.8;u=u*u*(3-2*u);nxt=shot(i+1,local-19.2);out=cv2.addWeighted(out,1-u,nxt,u,0)
 fade=min(1,t/1.0,(D-t)/1.0);return (out*max(0,fade)).astype('uint8')
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 v=Path(td)/'v.mp4';p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(v)],stdin=subprocess.PIPE)
 for n in range(D*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
 clips=[r/'wojownik-film/lektor/01.mp3',r/'wojownik-film/lektor/02.mp3',r/'wojownik-film/lektor/03-poprawiony.mp3']
 f='[1:a]volume=0.13,atrim=duration=60,afade=t=out:st=58:d=2[bed];[2:a]volume=1.1,adelay=700|700[a];[3:a]volume=1.1,adelay=20700|20700[b];[4:a]atempo=1.1,volume=1.1,adelay=40700|40700[c];[bed][a][b][c]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.9:level=false,volume=0.95,atrim=duration=60[mix]'
 subprocess.run([ff,'-y','-loglevel','error','-i',str(v),'-stream_loop','-1','-i',str(r/'docs/wojownik-10-ujec-film.mp4'),'-i',str(clips[0]),'-i',str(clips[1]),'-i',str(clips[2]),'-filter_complex',f,'-map','0:v','-map','[mix]','-t','60','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(r/'docs/wojownik-panoramiczna-historia-v2.mp4')],check=True)
