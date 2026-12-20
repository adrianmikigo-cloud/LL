#!/usr/bin/env python3
"""Ten intercut wide, body, face and eye shots with restrained 2D effects."""
from pathlib import Path
import runpy, sys, math, random, subprocess
import numpy as np, cv2
from PIL import Image,ImageDraw
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/wojownicy-oczy';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
core=runpy.run_path(str(R/'wojownik-film/wojownicy-nowa-wyprawa.py'))
W,H,FPS=854,480,30;CW,CH=1536,864
# Separate new waist-up portraits; pupil detail shots are single full-frame artwork.
bodies=[]
for name in ('wojownik-polpostac','straznik-polpostac'):
 arr=np.array(core['key'](O/'zrodla'/f'{name}.png'));alpha=cv2.erode(arr[:,:,3],np.ones((3,3),np.uint8));arr[:,:,3]=cv2.GaussianBlur(alpha,(3,3),.45)
 im=Image.fromarray(arr,'RGBA');im.save(L/f'{name}.png',optimize=True);bodies.append(np.asarray(im))
eyes=[]
for name in ('oczy-wojownik','oczy-straznik'):
 im=Image.open(O/'zrodla'/f'{name}.png').convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS)
 im.save(L/f'{name}.png',optimize=True);eyes.append(np.asarray(im))
# Wide and portrait stills from the preceding film, used to keep continuity.
face=[]
for name in ('wojownik-01','straznik-01'):
 face.append(np.asarray(Image.open(R/'docs/wojownicy-twarze/warstwy'/f'{name}.png').convert('RGBA')))
# kind, source, location, duration, distinctive effect
shots=[('wide',1,0,6,'promien'),('body',0,0,6,'pyl'),('eyes',0,0,6,'refleks'),('body',1,0,6,'mgla'),('eyes',1,0,6,'czerwien'),('wide',2,1,6,'snieg'),('face',0,4,6,'winieta'),('body',1,4,6,'iskry'),('wide',8,4,6,'bez'),('wide',9,4,15,'bez')]
rng=random.Random(725);dots=[(rng.randrange(W),rng.randrange(H),rng.uniform(.5,1.4),rng.uniform(0,math.tau)) for _ in range(46)]
Y,X=np.mgrid[0:H,0:W].astype(np.float32);XX=X/W;YY=Y/H
fog=np.exp(-((YY-.80)/.19)**2).astype(np.float32)
def warp(arr,z,cx=768,cy=432):
 step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
 return Image.fromarray(cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),'RGBA')
def effect(im,name,t,u):
 if name in ('pyl','iskry'):
  o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o,'RGBA')
  for x,y,s,phase in dots:
   xx=(x+t*(3 if name=='pyl' else 6)+math.sin(t*.35+phase)*5)%W
   yy=(y-t*(3 if name=='pyl' else 12)*s)%H
   col=(208,214,206,42) if name=='pyl' else (228,147,87,80)
   radius=.5 if name=='pyl' else .7;d.ellipse((xx-radius,yy-radius,xx+radius,yy+radius),fill=col)
  return Image.alpha_composite(im.convert('RGBA'),o).convert('RGB')
 arr=np.asarray(im.convert('RGB')).astype(np.float32)
 if name=='promien':
  stripe=np.maximum(0,1-np.abs(XX-(.26+YY*.22+.025*math.sin(t*.3)))/.085)**2
  arr+=stripe[:,:,None]*np.array([5.,8.,10.],np.float32)
 elif name=='mgla':
  v=(.025+.015*np.sin(XX*14+t*.45))*fog
  arr=arr*(1-v[:,:,None])+v[:,:,None]*np.array([164.,184.,190.],np.float32)
 elif name=='refleks':
  v=np.maximum(0,1-np.abs(XX-(.08+.14*u+YY*.08))/.035)**2
  arr+=v[:,:,None]*np.array([5.,7.,9.],np.float32)
 elif name=='czerwien':
  glow=np.exp(-(((XX-.5)/.31)**2+((YY-.41)/.095)**2)*3)*(0.5+0.5*math.sin(t*.7))
  arr+=glow[:,:,None]*np.array([10.,1.,0.],np.float32)
 elif name=='winieta':
  edge=np.clip(((XX-.5)**2+(YY-.48)**2)*(.25+.04*math.sin(t*.4)),0,.16)
  arr*=1-edge[:,:,None]
 return Image.fromarray(np.clip(arr,0,255).astype('uint8'),'RGB')
def frame(i,t):
 kind,n,scene,duration,fx=shots[i];u=max(0,min(1,t/duration))
 if kind=='wide':im=core['frame'](n,t)
 else:
  out=Image.new('RGBA',(W,H),(7,13,19,255))
  if kind=='eyes':out=Image.alpha_composite(out,warp(eyes[n],.88+.15*u,768+8*u,432))
  else:
   bg=np.asarray(core['sets'][scene][0]);layer=bodies[n] if kind=='body' else face[n]
   out=Image.alpha_composite(out,warp(bg,.86+.05*u,768+14*u))
   z0,z1=(.95,1.38) if kind=='body' else (1.03,1.19)
   out=Image.alpha_composite(out,warp(layer,z0+(z1-z0)*u,768+6*u))
  rgb=np.asarray(out.convert('RGB'));rgb=np.clip(rgb.astype(np.float32)*core['LIGHT'],0,255).astype('uint8');im=Image.fromarray(rgb,'RGB')
 return effect(im,fx,t,u)
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1024,2880))
 for i,(_,_,_,dur,_) in enumerate(shots):
  for c,t in enumerate((0,dur*.7)):
   sheet.paste(frame(i,t).resize((512,288),Image.Resampling.LANCZOS),(512*c,288*i))
 sheet.save('/tmp/wojownicy-oczy-preview.jpg',quality=92)
elif __name__=='__main__':
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,_,_,duration,_) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4';p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
