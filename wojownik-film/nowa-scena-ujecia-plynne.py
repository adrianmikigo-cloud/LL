#!/usr/bin/env python3
"""Three 30 fps 2.5D camera tests; registered layers and subpixel sampling."""
from pathlib import Path
import math, subprocess, sys
import cv2, numpy as np
from PIL import Image
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent.parent
P=ROOT/'docs/nowa-scena-paralaksa/warstwy'
W,H,FPS,SECS=1280,720,30,8
names=['01-tlo.png','02-ruiny.png','03-wojownik.png','04-pierwszy-plan.png','05-mgla.png']
layers=[Image.open(P/n).convert('RGBA') for n in names]
assert all(im.size==(1536,864) for im in layers)
layers_np=[np.asarray(im) for im in layers]
cv2.setNumThreads(2)
# Relative parallax: same camera movement, near planes move farther.
depth=[.22,.46,.64,1.0,.3]

def ease(u):return u*u*(3-2*u)
def frame(shot,t):
 u=max(0,min(1,t/SECS));e=ease(u)
 if shot==1: cam=-58+116*e;zoom=1.0; cy=432
 elif shot==2: cam=0;zoom=1.0+.15*e;cy=432-16*e
 else: cam=-44+88*e;zoom=1.0+.11*e;cy=432-8*e
 result=Image.new('RGBA',(W,H),(9,15,20,255));inv=1/zoom
 for idx,im in enumerate(layers_np):
  cx=768+cam*depth[idx]
  # Tiny smooth vertical breathing deformation, anchored to the character's lower edge.
  breath=1+.008*math.sin(2*math.pi*t/3.5) if idx==2 else 1.0
  yy=inv/breath
  pivot=625
  yoff=pivot+(cy-H/(2*zoom)-pivot)/breath
  # Fractional sampling avoids one-pixel stepping from integer layer shifts.
  a=(inv,0,cx-W/(2*zoom),0,yy,yoff)
  matrix=np.array([[a[0],a[1],a[2]],[a[3],a[4],a[5]]],dtype=np.float32)
  warped=cv2.warpAffine(im,matrix,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
  piece=Image.fromarray(warped,'RGBA')
  result=Image.alpha_composite(result,piece)
 # camera is continuous during the shot; brief dark fades are only at cuts
 fade=max(0,min(1,t/.35,(SECS-t)/.45))
 if fade<1:result=Image.blend(Image.new('RGBA',(W,H),(8,14,19,255)),result,fade)
 return result.convert('RGB')

if '--preview' in sys.argv:
 canvas=Image.new('RGB',(1280,1080))
 for shot in range(1,4):
  for j,t in enumerate((1,7)):
   im=frame(shot,t).resize((640,360),Image.Resampling.LANCZOS);canvas.paste(im,(640*j,360*(shot-1)))
 canvas.save('/tmp/scena-plynne-preview.jpg',quality=92)
else:
 dest=ROOT/'docs/nowa-scena-paralaksa/ujecia';dest.mkdir(parents=True,exist_ok=True)
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 for shot in range(1,4):
  target=dest/f'ujecie-{shot:02}.mp4';cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  try:
   for n in range(FPS*SECS):p.stdin.write(frame(shot,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
