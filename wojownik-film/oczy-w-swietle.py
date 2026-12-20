#!/usr/bin/env python3
"""Ten shots; character push-ins deliberately target heads, with uniform RGB grade."""
from pathlib import Path
import math,random,subprocess,sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/oczy-w-swietle';O.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;W,H,FPS=854,480,30;cv2.setNumThreads(2)
old=R/'docs/wojownicy-nowa-wyprawa/warstwy'; scenes=['karawanseraj','sniezny-klasztor','akwedukt']
def load(p):return np.asarray(Image.open(p).convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS))
backgrounds=[load(old/name/'01-tlo.png') for name in scenes];fronts=[load(old/name/'03-przod.png') for name in scenes]
chars=[load(old/'karawanseraj'/'02-postacie-02.png'),load(old/'sniezny-klasztor'/'02-postacie-03.png'),load(old/'akwedukt'/'02-postacie-09.png'),load(old/'akwedukt'/'02-postacie-10.png')]
details=R/'docs/wojownicy-oczy/warstwy';bodies=[load(details/'wojownik-polpostac.png'),load(details/'straznik-polpostac.png')]
eyes=[load(details/'oczy-wojownik.png'),load(details/'oczy-straznik.png')]
faces=[load(R/'docs/wojownicy-twarze/warstwy/wojownik-01.png'),load(R/'docs/wojownicy-twarze/warstwy/straznik-01.png')]
# 12-second opening, 102 seconds of scenes, 60 seconds of boards, six-second ending: exactly 180 seconds.
# kind, illustration, environment, duration, effect; head portraits pivot upward.
shots=[('widepush',0,0,10,'light'),('body',0,0,10,'dust'),('eye',0,0,10,'reflection'),('body',1,0,10,'mist'),('eye',1,0,10,'red'),('widepan',1,1,10,'snow'),('face',0,2,10,'vignette'),('body',1,2,10,'sparks'),('widepan',2,2,10,'none'),('widepush',3,2,12,'none')]
rng=random.Random(452);flakes=[(rng.randrange(W),rng.randrange(H),rng.uniform(.7,1.4),rng.uniform(0,math.tau),rng.uniform(.3,.8)) for _ in range(90)];particles=[(rng.randrange(W),rng.randrange(H),rng.uniform(.5,1.3),rng.uniform(0,math.tau)) for _ in range(36)]
Y,X=np.mgrid[0:H,0:W].astype(np.float32);XX=X/W;YY=Y/H
# Constant per-channel grade: no varying illumination across the character or scene.
GRADE=np.array([.94,.97,1.00],np.float32)
def warp(arr,z,cx=768,cy=432):
 step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
 return Image.fromarray(cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),'RGBA')
def frame(i,t):
 kind,n,scene,duration,fx=shots[i];u=max(0,min(1,t/duration));out=Image.new('RGBA',(W,H),(7,13,19,255))
 if kind.startswith('wide'):
  for arr,dep in zip((backgrounds[scene],chars[n],fronts[scene]),(.14,.6,1.52)):
   if kind=='widepan':z=.85;cx=768+65*u*dep;cy=432
   else:z=(5/6)+(.38 if i==0 else 1.20)*u*(1 if dep<.2 else 1.12 if dep<1 else 1.35);cx=768;cy=432-25*u
   out=Image.alpha_composite(out,warp(arr,z,cx,cy))
 elif kind=='eye':
  # The eyes occupy the centre of their single-image frame.
  out=Image.alpha_composite(out,warp(eyes[n],.86+.13*u,768,432-20*u))
 else:
  out=Image.alpha_composite(out,warp(backgrounds[scene],.86+.04*u,768+5*u,432-10*u))
  layer=bodies[n] if kind=='body' else faces[n]
  # Centre shifts visibly up: enlarged framing heads/eyes, never down into torso.
  z0,z1=(.91,1.30) if kind=='body' else (1.02,1.21)
  out=Image.alpha_composite(out,warp(layer,z0+(z1-z0)*u,768,432-(175 if kind=='body' else 95)*u))
 arr=np.asarray(out.convert('RGB')).astype(np.float32)*GRADE
 # Decorative overlays are separate, faint 2D effects, not changes of character lighting.
 if fx=='light':
  v=np.maximum(0,1-np.abs(XX-(.13+.08*u+YY*.2))/.07)**2;arr+=v[:,:,None]*np.array([3,4,5],np.float32)
 elif fx=='reflection':
  v=np.maximum(0,1-np.abs(XX-(.07+.22*u+YY*.08))/.035)**2;arr+=v[:,:,None]*np.array([4,5,7],np.float32)
 elif fx=='red':
  glow=np.exp(-(((XX-.5)/.30)**2+((YY-.41)/.09)**2)*3)*(.5+.5*math.sin(t*.6));arr+=glow[:,:,None]*np.array([8,1,0],np.float32)
 elif fx=='mist':
  # Thin lower-screen fog, kept below the face.
  v=np.exp(-((YY-.91)/.09)**2)*(.018+.008*np.sin(XX*15+t*.4));arr=arr*(1-v[:,:,None])+v[:,:,None]*np.array([154,171,177],np.float32)
 elif fx=='vignette':
  # no vignette over faces: keep light on the character even
  pass
 im=Image.fromarray(np.clip(arr,0,255).astype('uint8'),'RGB')
 if fx in ('snow','dust','sparks'):
  overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay,'RGBA')
  if fx=='snow':
   for x,y,s,phase,r in flakes:
    yy=(y+t*(18+8*s))%H;xx=(x+5*math.sin(t*.5+phase))%W;d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(220,239,250,100))
  else:
   for x,y,s,phase in particles:
    xx=(x+t*4+math.sin(t*.35+phase)*5)%W;yy=(y-t*(3 if fx=='dust' else 9)*s)%H
    d.ellipse((xx-.5,yy-.5,xx+.5,yy+.5),fill=(210,216,212,40) if fx=='dust' else (228,147,87,72))
  im=Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB')
 return im
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1024,2880))
 for i,(_,_,_,duration,_) in enumerate(shots):
  for col,t in enumerate((0,duration*.85)):sheet.paste(frame(i,t).resize((512,288),Image.Resampling.LANCZOS),(512*col,288*i))
 sheet.save('/tmp/oczy-w-swietle-preview.jpg',quality=92)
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
