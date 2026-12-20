#!/usr/bin/env python3
"""Render five silent 2.5D mood tests with distinct settings and shot designs."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import imageio_ffmpeg
import math, random, subprocess, sys

ROOT=Path(__file__).resolve().parent.parent
W,H,FPS,SECS=960,540,24,8

def resize(path,width=None,height=None):
 im=Image.open(ROOT/path).convert('RGBA')
 if width is None:width=round(im.width*height/im.height)
 if height is None:height=round(im.height*width/im.width)
 return im.resize((width,height),Image.Resampling.LANCZOS)

BG={i:resize(f'docs/proby-paralaksy/tlo-{i:02}.jpg',height=575) for i in range(1,6)
}
hero=resize('docs/pozy-wojownika/most.png',height=225)
guard=resize('docs/pozy-wojownika/straznik.png',height=213)
foreground=[resize('docs/paralaksa-plany-2/01-skalny-wystep.png',height=315),resize('docs/paralaksa-plany-2/03-gruzy.png',width=1050),resize('docs/paralaksa-plany-2/04-pomnik.png',width=870),resize('docs/paralaksa-plany-2/05-korzenie.png',width=790)]
rng=random.Random(200);motes=[(rng.randrange(W),rng.randrange(300,H),rng.choice([1,1,2]),rng.randrange(100)) for _ in range(28)]

def frame(i,t):
 u=t/SECS;p=u*u*(3-2*u);im=Image.new('RGBA',(W,H),(6,14,19,255));bg=BG[i]
 # Small lateral movements, reversed in some shots, avoid exposing any canvas edges.
 if i==1:x=-230-300*p
 elif i==2:x=-430+230*p
 elif i==3:x=-285-100*p
 elif i==4:x=-400+170*p
 else:x=-280-215*p
 im.alpha_composite(bg,(round(x),-18))
 shadow=Image.new('RGBA',(W,H));d=ImageDraw.Draw(shadow)
 if i==1:people=[(hero,170-60*p,197),(guard,613-90*p,211)]
 elif i==2:people=[(hero,115+40*p,155)]
 elif i==3:people=[(hero,440-22*p,200)]
 elif i==4:people=[(hero,235+40*p,190),(guard,610+55*p,203)]
 else:people=[(hero,310-65*p,194),(guard,650-110*p,207)]
 for char,cx,cy in people:
  bx=cx+char.width*.48;by=cy+char.height*.95
  d.ellipse((bx-48,by-6,bx+48,by+6),fill=(3,9,12,85))
 im=Image.alpha_composite(im,shadow.filter(ImageFilter.GaussianBlur(9)))
 for char,cx,cy in people:im.alpha_composite(char,(round(cx),round(cy)))
 # Each foreground is its own independently cut object; no moving ceiling.
 if i==1:im.alpha_composite(foreground[0],(round(770-210*p),300))
 elif i==2:im.alpha_composite(foreground[1],(round(-50+110*p),455))
 elif i==3:im.alpha_composite(foreground[2],(round(-300-130*p),448))
 elif i==4:im.alpha_composite(foreground[0],(round(-220+180*p),285))
 else:im.alpha_composite(foreground[3],(round(550-200*p),432))
 haze=Image.new('RGBA',(W,H));d=ImageDraw.Draw(haze)
 for j in range(3):
  x=(j*430-int(t*8)+i*70)%1500-300;d.ellipse((x,380+j*17,x+400,430+j*17),fill=(150,190,203,11))
 im=Image.alpha_composite(im,haze.filter(ImageFilter.GaussianBlur(18)))
 dust=Image.new('RGBA',(W,H));d=ImageDraw.Draw(dust)
 for x,y,r,ph in motes:
  x=(x-t*8+ph)%W;d.ellipse((x-r,y-r,x+r,y+r),fill=(198,224,225,45))
 im=Image.alpha_composite(im,dust)
 fade=max(0,min(1,t/.5,(SECS-t)/.5))
 if fade<1:im=Image.blend(Image.new('RGBA',(W,H),(7,13,18,255)),im,fade)
 return im.convert('RGB')

if '--preview' in sys.argv:
 out=Image.new('RGB',(960,1350))
 for i in range(1,6):out.paste(frame(i,3.6).resize((480,270)),(((i-1)%2)*480,((i-1)//2)*270))
 out.save('/tmp/piec-prob.jpg',quality=90)
else:
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i in range(1,6):
  target=ROOT/f'docs/proby-paralaksy/proba-{i:02}.mp4';cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  try:
   for n in range(FPS*SECS):proc.stdin.write(frame(i,n/FPS).tobytes())
   proc.stdin.close();rc=proc.wait()
   if rc:raise SystemExit(rc)
  except BaseException:proc.kill();proc.wait();raise
  print('Zapisano',target,flush=True)
