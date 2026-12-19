#!/usr/bin/env python3
"""54 s 2.5D: różne pozy, mgła, światło, głębia, pył i ruch planów."""
from pathlib import Path
import math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
r=Path(__file__).resolve().parent.parent;a=r/'docs/warstwy-wojownik';pan=r/'docs/panoramy-warstwy';poses=r/'docs/pozy-wojownika';W,H,FPS,D=1280,720,24,54
def scale(im,h):return cv2.resize(im,(round(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA if im.shape[0]>h else cv2.INTER_CUBIC)
bgs=[scale(cv2.imread(str(pan/f'{s}.jpg')),900) for s in ('most','swiatynia','drzwi')]; widths=[x.shape[1] for x in bgs]
hero=[cv2.imread(str(poses/f'{n}.png'),-1) for n in ('most','swiatynia','drzwi')];guard=cv2.imread(str(poses/'straznik.png'),-1)
column=cv2.imread(str(a/'kolumna-przezroczysta.png'),-1);chain=cv2.imread(str(a/'lancuch-przezroczysty.png'),-1);rocks=cv2.imread(str(a/'kamienie-przezroczyste.png'),-1)
col=cv2.GaussianBlur(scale(column,920),(3,3),.65);colblur=cv2.GaussianBlur(col,(0,0),6);chain=cv2.GaussianBlur(scale(chain,680),(3,3),.65);rock=cv2.GaussianBlur(scale(rocks,220),(5,5),.8)
def character(obj,h,x,y,width):
 im=scale(obj,h);canvas=np.zeros((900,width,4),np.uint8);ih,iw=im.shape[:2];canvas[y:y+ih,x:x+iw]=im
 sh=np.zeros_like(canvas);cv2.ellipse(sh,(x+int(iw*.28),y+ih-3),(int(iw*.28),10),0,0,360,(4,6,8,105),-1);sh[:,:,3]=cv2.GaussianBlur(sh[:,:,3],(0,0),9)
 return sh,canvas
characters=[[(character(hero[0],230,900,390,widths[0]),1.04)],[(character(hero[1],250,900,500,widths[1]),1.035),(character(guard,250,1500,500,widths[1]),1.02)],[(character(hero[2],260,1500,505,widths[2]),1.035),(character(guard,240,1900,525,widths[2]),1.02)]]
def warp(im,s,x,y):
 mat=np.float32([[s,0,-x*s],[0,s,-y*s]])
 return cv2.warpAffine(im,mat,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if im.shape[2]==3 else cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 alpha=fg[:,:,3:4].astype(np.float32)/255;return (fg[:,:,:3]*alpha+base*(1-alpha)).astype(np.uint8)
def put(base,obj,x,y):
 x,y=int(x),int(y);x0=max(0,x);y0=max(0,y);x1=min(W,x+obj.shape[1]);y1=min(H,y+obj.shape[0])
 if x0<x1 and y0<y1:base[y0:y1,x0:x1]=over(base[y0:y1,x0:x1],obj[y0-y:y1-y,x0-x:x1-x])
 return base
rng=np.random.default_rng(49);dust=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(2,7),rng.uniform(0,6)) for _ in range(38)]
# Niskoczęstotliwościowa mgła; tekstura niezależna od obrazu.
noise=rng.random((30,100)).astype('float32');noise=cv2.GaussianBlur(noise,(0,0),1.3);noise=cv2.resize(noise,(1800,H),interpolation=cv2.INTER_CUBIC);noise=(noise-noise.min())/(noise.max()-noise.min()+1e-6)
y=np.arange(H,dtype='float32')[:,None];fogstrength=np.clip((y-300)/400,0,1)**1.8
sky_mask=(np.clip((260-np.arange(H,dtype='float32'))/130,0,1)*.26)[:,None,None]
xx=np.arange(W,dtype='float32')[None,:,None]
def mist(out,t,amount):
 start=int((t*9)%520);f=noise[:,start:start+W]*fogstrength*amount;return np.clip(out*(1-f[:,:,None])+np.array([136,145,145],dtype='float32')*f[:,:,None],0,255).astype(np.uint8)
def focus_column(t):
 # Ostrość bliskiej kolumny stopniowo przechodzi na dalsze plany.
 sharp=max(0,1-t/3.5);return cv2.addWeighted(col,1-sharp,colblur,sharp,0)
def shot(i,local):
 t=i*18+local;u=min(1,max(0,local/18));bg=bgs[i];width=bg.shape[1];progress=.19*(1-math.exp(-local/1.1))+.81*u;s=.82
 # Miękki dryf i bardzo subtelne drgnięcie w pobliżu finału.
 shake=math.exp(-((t-44)/.28)**2)*1.8*math.sin(t*39)
 x=(width-W/s-8)*progress+4+shake;y=(900-H/s)/2+.45*math.sin(t*.35)
 out=warp(bg,s,x,y)
 if i==0:
  moved=warp(bg,s,x+7*math.sin(t*.23),y);out=np.clip(out*(1-sky_mask)+moved*sky_mask,0,255).astype('uint8')
 out=mist(out,t,.10)
 # Niebieskie światło pulsuje na bramie, ale bez silnych błysków.
 if i==2:
  gx=int((2050-x)*s);gy=int((430-y)*s);glow=np.zeros_like(out);radius=int(65+8*math.sin(t*.8));cv2.circle(glow,(gx,gy),radius,(160,100,15),-1,cv2.LINE_AA);glow=cv2.GaussianBlur(glow,(0,0),40);out=cv2.addWeighted(out,1,glow,.18+.03*math.sin(t*.8),0)
 for (sh,layer),depth in characters[i]:out=over(out,warp(sh,s,x*depth,y));out=over(out,warp(layer,s,x*depth,y))
 out=mist(out,t+4,.035)
 if i==0:put(out,focus_column(local),100-240*u,-130);put(out,rock,1160-200*u,630)
 elif i==1:put(out,chain,95-180*u,-180);put(out,rock,1250-220*u,630)
 else:put(out,cv2.flip(col,1),1320-240*u,-130);put(out,rock,-430-160*u,635)
 overlay=out.copy()
 for x0,y0,sp,ph in dust:
  px=int((x0+t*sp)%W);py=int((y0-t*sp*.5)%H);v=int(108+35*math.sin(t*.4+ph));cv2.circle(overlay,(px,py),1,(v,v,v),-1,cv2.LINE_AA)
 return cv2.addWeighted(out,.76,overlay,.24,0)
def frame(n):
 t=n/FPS;i=min(2,n//(18*FPS));local=t-i*18;out=shot(i,local)
 # Ruchoma kolumna zasłania krawędź przejścia pomiędzy ujęciami.
 if i<2 and local>=17.2:
  u=(local-17.2)/.8;u=u*u*(3-2*u);edge=u*(W+col.shape[1])-col.shape[1]/2;mask=np.clip((edge-xx+22)/44,0,1);nxt=shot(i+1,local-17.2)
  out=(out*(1-mask)+nxt*mask).astype(np.uint8);put(out,col,edge-col.shape[1]/2,-130)
 fade=max(0,min(1,t/1,(D-t)/1));return (out*fade).astype('uint8')
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 raw=Path(td)/'v.mp4';p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(D*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
 # Już zmiksowany lektor, efekty i muzyka z poprzedniej wersji.
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(r/'docs/wojownik-brama-wspomnien-muzyka.mp4'),'-map','0:v','-map','1:a','-t',str(D),'-c:v','copy','-c:a','copy','-movflags','+faststart',str(r/'docs/wojownik-brama-wspomnien-efekty.mp4')],check=True)
