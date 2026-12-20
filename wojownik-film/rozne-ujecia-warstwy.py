#!/usr/bin/env python3
"""Fourteen distinct layer-based motion-comic shots across five settings."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, cv2, math, random, subprocess, sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/nowy-film-rozne-ujecia';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;W,H=854,480;FPS=30
cv2.setNumThreads(2)
def load(path):
 im=Image.open(R/path).convert('RGBA');assert im.size==(CW,CH);return im

def sprite(path,height):
 im=Image.open(R/path).convert('RGBA'); a=im.getchannel('A').point(lambda n:255 if n>15 else 0);im=im.crop(a.getbbox());return im.resize((round(im.width*height/im.height),height),Image.Resampling.LANCZOS)

def key(path):
 im=Image.open(path).convert('RGB').resize((CW,CH),Image.Resampling.LANCZOS);arr=np.asarray(im).astype(np.float32)
 r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2];excess=g-np.maximum(r,b);alpha=np.clip((75-excess)/55,0,1)
 arr[:,:,1]=np.where(alpha<.99,np.minimum(g,np.maximum(r,b)+8),g)
 return Image.fromarray(np.dstack([arr.astype(np.uint8),(alpha*255).astype(np.uint8)]),'RGBA')

A='docs/nowa-scena-paralaksa/warstwy/';B='docs/tunel-najazd/warstwy/'
outdoor=[load(A+n) for n in ('01-tlo.png','02-ruiny.png','03-wojownik.png','04-pierwszy-plan.png')]
guard=sprite('docs/pozy-wojownika/straznik.png',260); outdoor[2].alpha_composite(guard,(1015,360))
tunnel=[load(B+n) for n in ('01-tlo.png','02-boczne-ruiny.png','03-postacie.png','04-podloga-i-filar.png')]
sets={'ruiny':outdoor,'tunel':tunnel}
for name in ('zima','cmentarz','las'):
 bg=Image.open(O/f'zrodla/{name}-tlo.png').convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS)
 front=key(O/f'zrodla/{name}-przod.png');empty=Image.new('RGBA',(CW,CH))
 # Lower tall foreground cutouts so they frame rather than conceal the characters.
 if name in ('cmentarz','las'):
  shifted=Image.new('RGBA',(CW,CH));shifted.alpha_composite(front,(0,145 if name=='cmentarz' else 70));front=shifted
 chars=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(chars,'RGBA')
 d.ellipse((395,680,660,715),fill=(5,10,13,105));d.ellipse((925,680,1125,715),fill=(5,10,13,105))
 hero=sprite('docs/pozy-wojownika/swiatynia.png' if name=='zima' else 'docs/pozy-wojownika/drzwi.png',290)
 chars.alpha_composite(hero,(410,700-hero.height));g=sprite('docs/pozy-wojownika/straznik.png',255);chars.alpha_composite(g,(945,700-g.height))
 sets[name]=[bg,empty,chars,front]
 for i,(label,im) in enumerate((('tlo',bg),('postacie',chars),('przod',front)),1):
  (L/name).mkdir(exist_ok=True);im.save(L/name/f'{i:02}-{label}.png',optimize=True)
np_sets={name:[np.asarray(x) for x in images] for name,images in sets.items()}
# Each row: scene, direction, zoom start/end, effect, duration. Different effect/movement per scene.
shots=[
 ('ruiny',1,1.10,1.10,'none',6),('ruiny',0,1.08,1.23,'none',6),('ruiny',-1,1.12,1.10,'fog',6),
 ('zima',1,1.10,1.10,'snow',6),('zima',0,1.08,1.23,'rays',6),('zima',-1,1.21,1.09,'dust',6),
 ('cmentarz',1,1.10,1.10,'rain',6),('cmentarz',0,1.08,1.22,'warm',6),('cmentarz',-1,1.20,1.08,'fog',6),
 ('las',1,1.10,1.10,'dust',6),('las',0,1.08,1.24,'blue',6),
 ('tunel',-1,1.10,1.10,'fog',6),('tunel',0,1.22,1.08,'rays',6),('tunel',-1,1.08,2.40,'long',15)]
depths=(.14,.60,.60,1.52)
rng=random.Random(4839);particles=[(rng.randrange(W),rng.randrange(H),rng.uniform(.7,1.4),rng.randrange(2,5),rng.random()*10) for _ in range(95)]

def frame(idx,t):
 scene,direction,z0,z1,effect,duration=shots[idx];u=max(0,min(1,t/duration));e=u*u*(3-2*u)
 travel=direction*(2*e-1)*60;z=z0+(z1-z0)*e;cy=462 if effect=='long' else 432
 result=Image.new('RGBA',(W,H),(8,14,20,255))
 for layer_i,(arr,depth) in enumerate(zip(np_sets[scene],depths)):
  if effect=='long':
   z=1.08+(1.32,1.72,1.72,2.02)[layer_i]*e;cx=768+travel*depth*.32
  else:cx=768+travel*depth
  step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
  piece=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
  result=Image.alpha_composite(result,Image.fromarray(piece,'RGBA'))
 fx=Image.new('RGBA',(W,H));d=ImageDraw.Draw(fx,'RGBA')
 if effect=='fog':
  x=-200+32*math.sin(t*.4)
  for i in range(4):d.ellipse((x+i*300,375,x+i*300+390,440),fill=(170,200,210,17))
  fx=fx.filter(ImageFilter.GaussianBlur(20))
 elif effect=='rays':
  alpha=12+int(5*(1+math.sin(t*.8)));d.polygon(((370,0),(410,0),(620,410),(500,410)),fill=(205,232,245,alpha));fx=fx.filter(ImageFilter.GaussianBlur(15))
 elif effect in ('warm','blue'):
  a=int(16+8*(1+math.sin(t*1.1))); color=(255,164,75,a) if effect=='warm' else (72,215,238,a)
  d.ellipse((W//2-58,H//2-75,W//2+58,H//2+40),fill=color);fx=fx.filter(ImageFilter.GaussianBlur(24))
 elif effect in ('snow','rain','dust'):
  for x,y,s,r,phase in particles:
   if effect=='rain':
    xx=(x-55*t*s)%W; yy=(y+250*t*s)%H;d.line((xx,yy,xx-3,yy+10),fill=(188,210,222,95),width=1)
   elif effect=='snow':
    xx=(x+8*math.sin(t*.9+phase))%W;yy=(y+38*t*s)%H;d.ellipse((xx-r/2,yy-r/2,xx+r/2,yy+r/2),fill=(232,244,250,185))
   else:
    xx=(x+12*t*s)%W;yy=(y+3*math.sin(t+phase))%H;d.ellipse((xx-1,yy-1,xx+1,yy+1),fill=(207,221,205,85))
 result=Image.alpha_composite(result,fx)
 fade=max(0,min(1,t/.3,(duration-t)/.35))
 if fade<1:result=Image.blend(Image.new('RGBA',(W,H),(7,12,18,255)),result,fade)
 return result.convert('RGB')

if '--preview' in sys.argv:
 canvas=Image.new('RGB',(1024,2016))
 for i,shot in enumerate(shots):
  pic=frame(i,shot[-1]/2).resize((512,288),Image.Resampling.LANCZOS);canvas.paste(pic,((i%2)*512,(i//2)*288))
 canvas.save('/tmp/rozne-ujecia-preview.jpg',quality=90)
else:
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,shot in enumerate(shots):
  duration=shot[-1];target=dest/f'{i+1:02}.mp4';p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(FPS*duration):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
