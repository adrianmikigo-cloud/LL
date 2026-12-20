#!/usr/bin/env python3
"""Front-facing draw poses and foreshortened blade, intercut with wides and faces."""
from pathlib import Path
import math,random,subprocess,sys
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFilter
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/bron-w-strone-widza';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;W,H,FPS=854,480,30;cv2.setNumThreads(2)
def load(p):return np.asarray(Image.open(p).convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS))
base=R/'docs/wojownicy-nowa-wyprawa/warstwy/karawanseraj';bg=load(base/'01-tlo.png');front=load(base/'03-przod.png')
faces=[load(R/'docs/wojownicy-twarze/warstwy/wojownik-01.png'),load(R/'docs/wojownicy-twarze/warstwy/straznik-01.png')]
eyes=load(R/'docs/wojownicy-oczy/warstwy/oczy-straznik.png')
def key(p):
 a=np.asarray(Image.open(p).convert('RGB').resize((CW,CH),Image.Resampling.LANCZOS)).astype(np.float32);r,g,b=a[:,:,0],a[:,:,1],a[:,:,2];diff=g-np.maximum(r,b);alpha=np.clip((75-diff)/55,0,1);a[:,:,1]=np.where(alpha<.99,np.minimum(g,np.maximum(r,b)+8),g)
 a=np.dstack([a.astype('uint8'),(alpha*255).astype('uint8')]);a[:,:,3]=cv2.GaussianBlur(cv2.erode(a[:,:,3],np.ones((3,3),np.uint8)),(3,3),.45)
 return Image.fromarray(a,'RGBA')
poses={}
for who in ('wojownik','straznik'):
 poses[who]=[]
 for n in range(1,6):
  im=key(O/'zrodla'/f'{who}-{n:02}.png');im.save(L/f'{who}-{n:02}.png',optimize=True);poses[who].append(np.asarray(im))
def wide_character(who,suffix,x):
 arr=load(R/'docs/przed-bitwa/warstwy'/f'{who}-{suffix}.png');s=.58;ground=742;m=np.array([[s,0,x-768*s],[0,s,ground-850*s]],np.float32)
 return Image.fromarray(cv2.warpAffine(arr,m,(CW,CH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),'RGBA')
wide=[]
for suffix in ('01','04'):
 shadow=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(shadow);d.ellipse((300,729,420,752),fill=(2,7,10,110));d.ellipse((1090,729,1210,752),fill=(2,7,10,110));shadow=shadow.filter(ImageFilter.GaussianBlur(8))
 out=Image.alpha_composite(shadow,wide_character('wojownik',suffix,360));out=Image.alpha_composite(out,wide_character('straznik',suffix,1150));wide.append(np.asarray(out))
shots=[('wide',10),('hero-start',10),('hero-draw',10),('hero-face',10),('hero-aim',10),('wide-pan',10),('guard-draw',10),('eyes',10),('guard-aim',10),('ending',12)]
GRADE=np.array([.94,.97,1.00],np.float32);rng=random.Random(734);dust=[(rng.randrange(W),rng.randrange(H),rng.uniform(.5,1.2),rng.uniform(0,math.tau)) for _ in range(36)]
def warp(arr,z,cx=768,cy=432):
 step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
 return Image.fromarray(cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),'RGBA')
def sequence(who,t):
 seq=poses[who];ix=0
 for k,boundary in enumerate((1.6,3.4,5.2,7.0)):
  if t<boundary:return seq[k]
  if t<boundary+.18:return np.asarray(Image.blend(Image.fromarray(seq[k]),Image.fromarray(seq[k+1]),(t-boundary)/.18))
 return seq[-1]
def frame(i,t):
 mode,dur=shots[i];u=max(0,min(1,t/dur));out=Image.new('RGBA',(W,H),(7,13,19,255))
 if mode in ('wide','wide-pan','ending'):
  for arr,dep in zip((bg,wide[0 if mode=='wide' else 1],front),(.14,.6,1.52)):
   if mode=='wide-pan':z=.85;cx=768+58*u*dep;cy=432
   else:z=.85+(.12 if mode=='wide' else .42)*u*(1 if dep<.2 else 1.1);cx=768;cy=432-20*u
   out=Image.alpha_composite(out,warp(arr,z,cx,cy))
 elif mode=='eyes':
  out=Image.alpha_composite(out,warp(eyes,.87+.13*u,768,432-20*u))
 else:
  out=Image.alpha_composite(out,warp(bg,.86+.04*u,768,432-10*u))
  if mode=='hero-face':arr=faces[0];z=1.02+.17*u;cy=432-85*u
  else:
   who='straznik' if mode.startswith('guard') else 'wojownik'
   arr=sequence(who,t) if mode.endswith('draw') else poses[who][0 if mode.endswith('start') else -1]
   z=(.88+.15*u) if mode.endswith('draw') else ((.86+.12*u) if mode.endswith('start') else (1.00+.18*u))
   cy=(350-25*u) if mode.endswith('aim') else (432-70*u)
  out=Image.alpha_composite(out,warp(arr,z,768,cy))
 rgb=np.clip(np.asarray(out.convert('RGB')).astype(np.float32)*GRADE,0,255).astype('uint8');im=Image.fromarray(rgb,'RGB')
 if mode in ('hero-draw','guard-draw','wide-pan','ending'):
  overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay,'RGBA')
  for x,y,s,p in dust:
   xx=(x+t*3+math.sin(t*.3+p)*4)%W;yy=(y-t*3*s)%H;d.ellipse((xx-.5,yy-.5,xx+.5,yy+.5),fill=(208,217,218,38))
  im=Image.alpha_composite(im.convert('RGBA'),overlay).convert('RGB')
 return im
if '--preview' in sys.argv:
 out=Image.new('RGB',(1024,2880))
 for i,(_,dur) in enumerate(shots):
  for c,t in enumerate((1,dur*.8)):out.paste(frame(i,t).resize((512,288),Image.Resampling.LANCZOS),(512*c,288*i))
 out.save('/tmp/bron-widz-preview.jpg',quality=92)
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
