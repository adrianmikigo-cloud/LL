#!/usr/bin/env python3
"""Ten shots from existing layers: alternating lateral tracks and zooms, one shared 2D grade."""
from pathlib import Path
from PIL import Image, ImageDraw
import cv2, numpy as np, math, random, subprocess, sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/swiatlo-i-ruch-boczny';SOURCE=R/'docs/kaplica-kuznia-most/warstwy';O.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;W,H,FPS=854,480,30;cv2.setNumThreads(2)
names=['kaplica','zimowa-wieza','kuznia','most-w-chmurach','sala-posagow']
sets=[];characters=[]
for i,name in enumerate(names):
 path=SOURCE/name
 bg=Image.open(path/'01-tlo.png').convert('RGBA');front=Image.open(path/'03-przod.png').convert('RGBA')
 assert bg.size==(CW,CH) and front.size==(CW,CH)
 sets.append((np.asarray(bg),np.asarray(front)))
 for n in (2*i+1,2*i+2):
  im=Image.open(path/f'02-postacie-{n:02}.png').convert('RGBA');assert im.size==(CW,CH);characters.append(np.asarray(im))
# Odd shots: fixed 0.85 scale and slow 70px sideways camera. Even shots: push in;
# shot 10 keeps the longer push. A 0.85 start gives a small safety margin to avoid
# exposing the background edge while tracking; full front plane remains visible.
shots=[(i//2,1 if i%2==0 else -1,15 if i==9 else 6,i in (2,3),i%2==0) for i in range(10)]
depths=(.14,.60,1.52);rng=random.Random(4927)
flakes=[(rng.randrange(W),rng.randrange(H),rng.uniform(.7,1.4),rng.uniform(0,math.tau),rng.uniform(.3,.8)) for _ in range(90)]
# Stationary screen-space luminance field and mild cool common grade, applied AFTER
# compositing. Same operation on all layers, not a simulated physical light source.
Y,X=np.mgrid[0:H,0:W].astype(np.float32);rad=((X/W-.30)/.85)**2+((Y/H-.12)/.85)**2
brightness=(.91+.11*np.exp(-rad*1.2))[:,:,None]
LIGHT=(brightness*np.array([.97,1.0,1.035],np.float32)[None,None,:]).astype(np.float32)
def frame(i,t,shared_light=True):
 scene,direction,duration,snow,no_zoom=shots[i];u=max(0,min(1,t/duration));base=.85 if no_zoom else 5/6;travel=direction*(70 if no_zoom else 54)*u
 result=Image.new('RGBA',(W,H),(7,13,19,255));layers=(sets[scene][0],characters[i],sets[scene][1])
 for j,(arr,depth) in enumerate(zip(layers,depths)):
  if no_zoom:z=base;cx=768+travel*depth;cy=432
  elif i==9:z=base+([2.40,2.80,3.10][j]-base)*u;cx=768+travel*depth*.32;cy=432+30*u
  else:z=base+(.39 if i%2==0 else .40)*u*([1,1.15,1.5][j]);cx=768+travel*depth;cy=432
  step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
  piece=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0));result=Image.alpha_composite(result,Image.fromarray(piece,'RGBA'))
 if snow:
  overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay,'RGBA')
  for x,y,s,phase,r in flakes:
   yy=(y+t*(18+8*s))%H;xx=(x+5*math.sin(t*.5+phase))%W;d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(220,239,250,100))
  result=Image.alpha_composite(result,overlay)
 rgb=np.asarray(result.convert('RGB'))
 if shared_light:rgb=np.clip(rgb.astype(np.float32)*LIGHT,0,255).astype(np.uint8)
 return Image.fromarray(rgb,'RGB')

if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1024,2880))
 for i,(_,_,duration,_,_) in enumerate(shots):
  for c,t in enumerate((0,duration*.60)):
   pic=frame(i,t).resize((512,288),Image.Resampling.LANCZOS);sheet.paste(pic,(c*512,i*288))
 sheet.save('/tmp/swiatlo-ruch-preview.jpg',quality=91)
 before=frame(4,3,False);after=frame(4,3,True)
 comparison=Image.new('RGB',(W*2,H));comparison.paste(before,(0,0));comparison.paste(after,(W,0));comparison.save('/tmp/swiatlo-porownanie.jpg',quality=94)
elif __name__=='__main__':
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,_,duration,_,_) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4';p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
