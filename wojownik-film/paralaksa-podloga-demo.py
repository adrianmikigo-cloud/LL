#!/usr/bin/env python3
"""Render a short, silent parallax test using the new floor cutout."""
from pathlib import Path
import math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parent.parent
W,H,FPS,DURATION=1280,720,24,14

def image(path,height=None,width=None):
 im=Image.open(ROOT/path).convert('RGBA')
 if width is not None: height=round(im.height*width/im.width)
 else: width=round(im.width*height/im.height)
 return im.resize((width,height),Image.Resampling.LANCZOS)

bg=image('docs/panoramy-warstwy/drzwi.jpg',height=760)
hero=image('docs/pozy-wojownika/most.png',height=325)
guard=image('docs/pozy-wojownika/straznik.png',height=300)
floor=image('docs/paralaksa-podlogi/01.png',width=2120)
rubble=image('docs/paralaksa-plany-2/03-gruzy.png',width=830)
rng=random.Random(18);motes=[(rng.randrange(W),rng.randrange(450,710),rng.choice([1,1,2]),rng.uniform(.3,1.2),rng.randrange(255)) for _ in range(45)]

def draw(t):
 u=t/DURATION
 # Smooth, unidirectional camera pan; the foreground moves faster than the background.
 progress=u*u*(3-2*u)
 fr=Image.new('RGBA',(W,H),(9,16,22,255));fr.alpha_composite(bg,(-round(70+670*progress),-15))
 shadow=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(shadow)
 for cx,cy,rx in [(round(380-170*progress),582,80),(round(923-270*progress),580,70)]:d.ellipse((cx-rx,cy-8,cx+rx,cy+8),fill=(1,5,8,85))
 fr=Image.alpha_composite(fr,shadow.filter(ImageFilter.GaussianBlur(12)))
 fr.alpha_composite(hero,(round(305-170*progress),257))
 fr.alpha_composite(guard,(round(800-270*progress),282))
 # A coherent floor with a built-in column; its near edge extends below the frame.
 fr.alpha_composite(floor,(round(115-750*progress),370))
 fr.alpha_composite(rubble,(round(960-510*progress),650))
 haze=Image.new('RGBA',(W,H));hd=ImageDraw.Draw(haze,'RGBA')
 for j in range(3):
  x=(j*590-300-int(t*6))%1800-300;hd.ellipse((x,560+j*15,x+620,650+j*17),fill=(135,172,182,13))
 haze=haze.filter(ImageFilter.GaussianBlur(25));fr=Image.alpha_composite(fr,haze)
 d=ImageDraw.Draw(fr,'RGBA')
 for x,y,r,s,ph in motes:
  xx=(x-s*t*10)%W;yy=y+math.sin(t*.7+ph)*4;alpha=int(35+20*(1+math.sin(t+ph)));d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(188,211,215,alpha))
 # Fade in and out without concealing the main camera move.
 fade=min(1,t/0.7,(DURATION-t)/0.8)
 if fade<1:fr=Image.blend(Image.new('RGBA',(W,H),(6,11,16,255)),fr,max(0,fade))
 return fr.convert('RGB')

if __name__=='__main__':
 import sys
 if '--preview' in sys.argv:
  sheet=Image.new('RGB',(1280,720))
  for n,t in enumerate((1,5,9,13)):
   fr=draw(t).resize((640,360),Image.Resampling.LANCZOS);sheet.paste(fr,((n%2)*640,(n//2)*360))
  sheet.save('/tmp/paralaksa-scena-preview.jpg',quality=90)
 else:
  target=ROOT/'docs/wojownik-paralaksa-kamienny-plan.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe()
  cmd=[ff,'-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  try:
   for n in range(FPS*DURATION):p.stdin.write(draw(n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:
   p.kill();p.wait();raise
