#!/usr/bin/env python3
"""60 sekund: szerokie panoramiczne tła, niezależne plany i polski lektor.
Wymaga Pillow/OpenCV, numpy, imageio-ffmpeg, MP3 w wojownik-film/lektor.
"""
from pathlib import Path
import math,subprocess,tempfile
import cv2,numpy as np,imageio_ffmpeg
r=Path(__file__).resolve().parent.parent;assets=r/'docs/warstwy-wojownik';pan=r/'docs/panoramy-warstwy';W,H,FPS,D=1280,720,24,60

def scaled_h(im,h):return cv2.resize(im,(round(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA if im.shape[0]>h else cv2.INTER_CUBIC)
bgs=[scaled_h(cv2.imread(str(pan/f'{s}.jpg')),900) for s in ('dolina','sanktuarium')]
hero=cv2.imread(str(assets/'wojownik-przezroczysty.png'),-1);guard=cv2.imread(str(assets/'straznik-przezroczysty.png'),-1);column=cv2.imread(str(assets/'kolumna-przezroczysta.png'),-1);chain=cv2.imread(str(assets/'lancuch-przezroczysty.png'),-1);rocks=cv2.imread(str(assets/'kamienie-przezroczyste.png'),-1);arch=cv2.imread(str(pan/'luk-przezroczysty.png'),-1)
col=cv2.GaussianBlur(scaled_h(column,920),(3,3),.65);chain=cv2.GaussianBlur(scaled_h(chain,680),(3,3),.65);rock=cv2.GaussianBlur(scaled_h(rocks,220),(3,3),.65)
# Postacie i ruiny są własnymi warstwami z kanałem alfa.
def place(obj,h,x,y,width):
 img=scaled_h(obj,h);canvas=np.zeros((900,width,4),np.uint8);ih,iw=img.shape[:2];canvas[y:y+ih,x:x+iw]=img;return canvas
widths=[b.shape[1] for b in bgs]
characters=[[(place(hero,250,750,570,widths[0]),1.06),(place(arch,235,1650,545,widths[0]),1.12)],[(place(hero,320,500,500,widths[1]),1.06),(place(guard,280,1160,535,widths[1]),1.04)],[(place(hero,310,440,515,widths[1]),1.07),(place(guard,310,1290,515,widths[1]),1.04)]]
def warp(im,scale,x,y):
 m=np.float32([[scale,0,-x*scale],[0,scale,-y*scale]])
 return cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE if im.shape[2]==3 else cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 a=fg[:,:,3:4].astype(np.float32)/255;return (fg[:,:,:3]*a+base*(1-a)).astype(np.uint8)
def put(base,obj,x,y):
 x,y=int(x),int(y);x0=max(0,x);y0=max(0,y);x1=min(W,x+obj.shape[1]);y1=min(H,y+obj.shape[0])
 if x0<x1 and y0<y1:base[y0:y1,x0:x1]=over(base[y0:y1,x0:x1],obj[y0-y:y1-y,x0-x:x1-x])
 return base
rng=np.random.default_rng(12);dust=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(1,5),rng.uniform(0,6)) for _ in range(25)]
def frame(n):
 t=n/FPS; i=n//(20*FPS); local=t-i*20;u=local/20;bg=bgs[0 if i==0 else 1];width=bg.shape[1]
 # Niewielki, szybki ruch na początku, po nim długi, spokojny przejazd.
 progress=.19*(1-math.exp(-local/1.1))+.81*u;direction=-1 if i==2 else 1
 if i==2:progress=1-progress
 s=.82;x=(width-W/s-8)*progress+4;y=(900-H/s)/2+.5*math.sin(t*.35)
 result=warp(bg,s,x,y)
 for layer,depth in characters[i]:
  result=over(result,warp(layer,s,x*depth,y))
 # Niezależny bliski plan: kolumna, łańcuch i kamienie.
 if i==0:
  put(result,col,130-300*u,-130);put(result,rock,1090-280*u,615)
 elif i==1:
  put(result,chain,100-230*u,-180);put(result,rock,1200-300*u,625)
 else:
  put(result,cv2.flip(col,1),1020+280*u,-130);put(result,rock,-350+240*u,625)
 overlay=result.copy()
 for x0,y0,sp,ph in dust:
  px=int((x0+t*sp)%W);py=int((y0-t*sp*.5)%H);v=int(95+30*math.sin(t*.4+ph));cv2.circle(overlay,(px,py),1,(v,v,v),-1,cv2.LINE_AA)
 result=cv2.addWeighted(result,.8,overlay,.2,0)
 fade=max(0,min(1,local/.7,(20-local)/.7));return (result*(.12+.88*fade)).astype('uint8')
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 v=Path(td)/'v.mp4';p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(v)],stdin=subprocess.PIPE)
 for n in range(D*FPS):p.stdin.write(frame(n))
 p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
 audios=[r/f'wojownik-film/lektor/{i:02}.mp3' for i in range(1,4)]
 filt='[1:a]volume=0.16,atrim=duration=60,afade=t=out:st=58:d=2[bed];[2:a]volume=1.4,adelay=700|700[a];[3:a]volume=1.4,adelay=20700|20700[b];[4:a]volume=1.4,adelay=40700|40700[c];[bed][a][b][c]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.94,atrim=duration=60[mix]'
 subprocess.run([ff,'-y','-loglevel','error','-i',str(v),'-stream_loop','-1','-i',str(r/'docs/wojownik-10-ujec-film.mp4'),'-i',str(audios[0]),'-i',str(audios[1]),'-i',str(audios[2]),'-filter_complex',filt,'-map','0:v','-map','[mix]','-t','60','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(r/'docs/wojownik-panoramiczna-historia.mp4')],check=True)
