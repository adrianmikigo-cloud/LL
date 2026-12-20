#!/usr/bin/env python3
"""Ten differentiated 480p effect tests using registered scene layers."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2,math,random,subprocess,sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent; O=R/'docs/test-nowe-efekty';O.mkdir(parents=True,exist_ok=True)
# Reuse the exact matched layers from the previous film, not flattened frames.
source=R/'wojownik-film/rozne-ujecia-warstwy.py'
namespace={'__file__':str(source),'__name__':'matched_scenes'}
exec(compile(source.read_text(encoding='utf8').split("if '--preview' in sys.argv:")[0],str(source),'exec'),namespace)
sets=namespace['sets'];images=namespace['np_sets'];W,H,FPS=854,480,30
cv2.setNumThreads(2)
# Each effect appears only once, and each setting gets a different effect in each of its two shots.
shots=[('ruiny','ostrosc',6,1),('ruiny','cien',6,-1),('zima','snieg-glebia',6,1),('zima','blysniecia',6,-1),('cmentarz','mgla-plany',6,1),('cmentarz','blyskawica',6,-1),('las','swietliki',6,1),('las','liscie',6,-1),('tunel','promienie-pyl',6,1),('tunel','dlugi-najazd',15,-1)]
depths=(.14,.60,.60,1.52)
rng=random.Random(24680);particles=[(rng.randrange(W),rng.randrange(H),rng.uniform(.6,1.5),rng.uniform(0,math.tau),rng.randrange(2,5)) for _ in range(90)]

def mist(t,near=False):
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im,'RGBA'); shift=55*math.sin(t*.32+(1.2 if near else 0))
 for i in range(4):
  x=-180+i*310+shift*(1.5 if near else .5);y=(372 if near else 330)+12*math.sin(i)
  d.ellipse((x,y,x+410,y+(76 if near else 55)),fill=(160,193,203,25 if near else 15))
 return im.filter(ImageFilter.GaussianBlur(20))

def frame(i,t):
 scene,fx,duration,direction=shots[i];u=max(0,min(1,t/duration));e=u*u*(3-2*u)
 travel=direction*(2*e-1)*58;zoom=1.1+.06*e;cy=432
 result=Image.new('RGBA',(W,H),(7,13,19,255))
 for layer_i,(arr,depth) in enumerate(zip(images[scene],depths)):
  if fx=='dlugi-najazd':
   z=1.08+(1.32,1.72,1.72,2.02)[layer_i]*e;cx=768+travel*depth*.32;cy=462
  else:z=zoom;cx=768+travel*depth
  step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
  warped=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
  if fx=='ostrosc' and layer_i in (0,3):
   sigma=(1-e)*3.4 if layer_i==0 else e*3.4
   if sigma>.15:warped=cv2.GaussianBlur(warped,(0,0),sigma)
  result=Image.alpha_composite(result,Image.fromarray(warped,'RGBA'))
  if fx=='mgla-plany' and layer_i==1:result=Image.alpha_composite(result,mist(t,False))
 if fx=='mgla-plany':result=Image.alpha_composite(result,mist(t,True))
 effect=Image.new('RGBA',(W,H));d=ImageDraw.Draw(effect,'RGBA')
 if fx=='cien':
  # Broad soft cloud shadow crossing the scene; not moving the underlying geometry.
  x=-280+((t/duration)*1320);d.ellipse((x,-190,x+450,680),fill=(3,12,21,75));effect=effect.filter(ImageFilter.GaussianBlur(65))
 elif fx=='snieg-glebia':
  for x,y,s,p,r in particles:
   speed=25 if r<4 else 69; yy=(y+t*speed*s)%H;xx=(x+8*math.sin(t*.7+p))%W;rr=r*.5 if r<4 else r*1.2
   d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(220,239,250,110 if r<4 else 190))
 elif fx=='blysniecia':
  points=[(114,388),(238,412),(373,430),(560,420),(687,400),(776,430)]
  for j,(x,y) in enumerate(points):
   a=max(0,math.sin(t*2.0+j*1.6))**8; length=3+int(7*a); alpha=int(210*a)
   d.line((x-length,y,x+length,y),fill=(226,248,255,alpha),width=1);d.line((x,y-length,x,y+length),fill=(226,248,255,alpha),width=1)
 elif fx=='blyskawica':
  a=max(0,1-abs(t-3.1)/.45)*.20
  if a>0:
   d.rectangle((0,0,W,H),fill=(190,211,235,round(255*a)));d.line([(620,0),(606,32),(618,36),(596,70)],fill=(222,238,250,round(145*a/.20)),width=2)
 elif fx=='swietliki':
  for x,y,s,p,r in particles[:35]:
   xx=(x+18*math.sin(t*.65+p))%W;yy=(y-12*t*s+10*math.sin(t*.9+p))%H; a=int(40+95*(.5+.5*math.sin(t*2+p)))
   d.ellipse((xx-2,yy-2,xx+2,yy+2),fill=(183,236,168,a))
 elif fx=='liscie':
  for x,y,s,p,r in particles[:38]:
   xx=(x+55*t*s+20*math.sin(t*.9+p))%W;yy=(y+38*t*s)%H
   d.polygon([(xx-4,yy),(xx,yy-2),(xx+5,yy+1),(xx,yy+3)],fill=(135,162,129,150))
 elif fx=='promienie-pyl':
  d.polygon([(315,0),(370,0),(610,440),(475,440)],fill=(169,215,231,25));effect=effect.filter(ImageFilter.GaussianBlur(14));d=ImageDraw.Draw(effect,'RGBA')
  for x,y,s,p,r in particles[:60]:
   xx=(x+9*math.sin(t*.7+p))%W;yy=(y-12*t*s)%H;d.ellipse((xx-1,yy-1,xx+1,yy+1),fill=(224,233,210,105))
 elif fx=='dlugi-najazd':
  alpha=int(9+12*(.5+.5*math.sin(t*.65)));d.ellipse((W/2-55,H/2-54,W/2+55,H/2+50),fill=(80,211,232,alpha));effect=effect.filter(ImageFilter.GaussianBlur(27))
 result=Image.alpha_composite(result,effect)
 fade=max(0,min(1,t/.3,(duration-t)/.35))
 if fade<1:result=Image.blend(Image.new('RGBA',(W,H),(7,12,18,255)),result,fade)
 return result.convert('RGB')

if '--preview' in sys.argv:
 canvas=Image.new('RGB',(1024,1440))
 for i,(_,fx,duration,_) in enumerate(shots):
  t=3.1 if fx=='blyskawica' else duration/2
  pic=frame(i,t).resize((512,288),Image.Resampling.LANCZOS);canvas.paste(pic,((i%2)*512,(i//2)*288))
 canvas.save('/tmp/test-nowe-efekty-preview.jpg',quality=91)
else:
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,fx,duration,_) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4';p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
