#!/usr/bin/env python3
"""Two characters draw and aim through generated 2D key poses, with short dissolves."""
from pathlib import Path
import math,random,subprocess,sys
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFilter
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/przed-bitwa';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
W,H,FPS=854,480,30;CW,CH=1536,864;cv2.setNumThreads(2)
base=R/'docs/wojownicy-nowa-wyprawa/warstwy/karawanseraj'
def load(p):return np.asarray(Image.open(p).convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS))
bg=load(base/'01-tlo.png');front=load(base/'03-przod.png')
faces=[load(R/'docs/wojownicy-twarze/warstwy/wojownik-01.png'),load(R/'docs/wojownicy-twarze/warstwy/straznik-01.png')]
eyes=[load(R/'docs/wojownicy-oczy/warstwy/oczy-wojownik.png'),load(R/'docs/wojownicy-oczy/warstwy/oczy-straznik.png')]
def key(path):
 a=np.asarray(Image.open(path).convert('RGB').resize((CW,CH),Image.Resampling.LANCZOS)).astype(np.float32)
 r,g,b=a[:,:,0],a[:,:,1],a[:,:,2];diff=g-np.maximum(r,b);alpha=np.clip((75-diff)/55,0,1);a[:,:,1]=np.where(alpha<.99,np.minimum(g,np.maximum(r,b)+8),g)
 a=np.dstack((a.astype('uint8'),(alpha*255).astype('uint8')));a[:,:,3]=cv2.GaussianBlur(cv2.erode(a[:,:,3],np.ones((3,3),np.uint8)),(3,3),.45)
 return Image.fromarray(a,'RGBA')
poses={}
for who in ('wojownik','straznik'):
 poses[who]=[]
 for suffix in ('01','02','03','035','04'):
  im=key(O/'zrodla'/f'{who}-{suffix}.png');im.save(L/f'{who}-{suffix}.png',optimize=True);poses[who].append(np.asarray(im))
# Camera and actions: hand -> partial draw -> guard -> half-extension -> aim.
# A brief dissolve joins independently generated still drawings; it is not continuous skeletal motion.
shots=[('wide',10),('hero-face',10),('hero-draw',10),('guard-face',10),('guard-draw',10),('hero-aim',10),('eyes',10),('guard-aim',10),('wide-pan',10),('ending',12)]
rng=random.Random(852);dust=[(rng.randrange(W),rng.randrange(H),rng.uniform(.5,1.2),rng.uniform(0,math.tau)) for _ in range(40)]
GRADE=np.array([.94,.97,1.00],np.float32)
def warp(arr,z,cx=768,cy=432):
 step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
 return Image.fromarray(cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),'RGBA')
def pose(who,t,mode):
 seq=placed[who]
 if mode=='one':return seq[0]
 if mode=='drawn':return seq[2]
 if mode=='aimed':return seq[4]
 ids=(0,1,2) if mode=='draw' else (2,3,4)
 # brief dissolves only at transitions, to reduce hard visual pops
 if t<2.1:return seq[ids[0]]
 if t<2.30:return np.asarray(Image.blend(Image.fromarray(seq[ids[0]]),Image.fromarray(seq[ids[1]]),(t-2.1)/.2))
 if t<5.1:return seq[ids[1]]
 if t<5.30:return np.asarray(Image.blend(Image.fromarray(seq[ids[1]]),Image.fromarray(seq[ids[2]]),(t-5.1)/.2))
 return seq[ids[2]]
def character_canvas(which,arr):
 # Source frames are consistently anchored before they are resized; sword tips remain visible.
 x=360 if which=='wojownik' else 1150;s=.58;ground=742
 mat=np.array([[s,0,x-768*s],[0,s,ground-850*s]],np.float32)
 return Image.fromarray(cv2.warpAffine(arr,mat,(CW,CH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),'RGBA')
placed={who:[np.asarray(character_canvas(who,arr)) for arr in seq] for who,seq in poses.items()}
shadow=Image.new('RGBA',(CW,CH));sd=ImageDraw.Draw(shadow);sd.ellipse((300,729,420,752),fill=(2,7,10,110));sd.ellipse((1090,729,1210,752),fill=(2,7,10,110));shadow=shadow.filter(ImageFilter.GaussianBlur(8))
def frame(i,t):
 mode,duration=shots[i];u=max(0,min(1,t/duration));out=Image.new('RGBA',(W,H),(7,13,19,255))
 if mode in ('hero-face','guard-face','eyes'):
  out=Image.alpha_composite(out,warp(bg,.86+.04*u,768,432-10*u))
  if mode=='eyes':out=Image.alpha_composite(out,warp(eyes[1],.86+.14*u,768,432-16*u))
  else:
   f=faces[0 if mode=='hero-face' else 1];out=Image.alpha_composite(out,warp(f,1.02+.18*u,768,432-90*u))
 else:
  hero='one';guard='one'
  if mode=='hero-draw':hero='draw'
  if mode=='guard-draw':hero='drawn';guard='draw'
  if mode=='hero-aim':hero='aim';guard='drawn'
  if mode=='guard-aim':hero='aimed';guard='aim'
  if mode in ('wide-pan','ending'):hero=guard='aimed'
  sprites=Image.alpha_composite(shadow,Image.fromarray(pose('wojownik',t,hero),'RGBA'))
  sprites=Image.alpha_composite(sprites,Image.fromarray(pose('straznik',t,guard),'RGBA'))
  arrs=(bg,np.asarray(sprites),front)
  for arr,dep in zip(arrs,(.14,.60,1.52)):
   if mode=='wide-pan':z=.85;cx=768+58*u*dep;cy=432
   elif mode=='ending':z=.85+.42*u*(1 if dep<.2 else 1.1 if dep<1 else 1.35);cx=768;cy=432-28*u
   else:z=.85+.10*u*(1 if dep<.2 else 1.1);cx=768;cy=432-12*u
   out=Image.alpha_composite(out,warp(arr,z,cx,cy))
 rgb=np.clip(np.asarray(out.convert('RGB')).astype(np.float32)*GRADE,0,255).astype('uint8');im=Image.fromarray(rgb,'RGB')
 if mode in ('hero-draw','guard-draw','hero-aim','guard-aim','wide-pan','ending'):
  overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay,'RGBA')
  for x,y,s,p in dust:
   xx=(x+t*3+math.sin(t*.3+p)*4)%W;yy=(y-t*3*s)%H;d.ellipse((xx-.5,yy-.5,xx+.5,yy+.5),fill=(208,217,218,38))
  im=Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB')
 return im
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1024,2880))
 for i,(_,dur) in enumerate(shots):
  for c,t in enumerate((1,dur*.72)):
   sheet.paste(frame(i,t).resize((512,288),Image.Resampling.LANCZOS),(512*c,288*i))
 sheet.save('/tmp/przed-bitwa-preview.jpg',quality=92)
elif __name__=='__main__':
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,duration) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4';p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
