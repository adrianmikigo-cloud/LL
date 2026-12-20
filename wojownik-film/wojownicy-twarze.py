#!/usr/bin/env python3
"""Intercut wide 2.5D shots with separately keyed, still close-up portraits."""
from pathlib import Path
import runpy, sys, math, subprocess
import numpy as np, cv2
from PIL import Image
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent
O=R/'docs/wojownicy-twarze';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
# Reuse the matching wide shots and shared color grade. run_path does not render them.
core=runpy.run_path(str(R/'wojownik-film/wojownicy-nowa-wyprawa.py'))
W,H,FPS=854,480,30;CW,CH=1536,864
names=['wojownik-01','straznik-01','wojownik-02','straznik-02']
portraits=[]
for name in names:
 im=core['key'](O/'zrodla'/f'{name}.png')
 # Shrink the matte very slightly, then feather to remove chroma fringes.
 arr=np.array(im);alpha=arr[:,:,3];alpha=cv2.erode(alpha,np.ones((3,3),np.uint8),iterations=1);arr[:,:,3]=cv2.GaussianBlur(alpha,(3,3),.45)
 im=Image.fromarray(arr,'RGBA');im.save(L/f'{name}.png',optimize=True);portraits.append(np.asarray(im))
# 01 push, 02 side, 03–04 countershot faces, 05 side, 06 push,
# 07–08 tighter faces, 09 side, 10 long push. All are separate still illustrations.
shots=[('wide',1,6),('wide',0,6),('face',0,6),('face',1,6),('wide',2,6),('wide',5,6),('face',2,6),('face',3,6),('wide',8,6),('wide',9,15)]
scene_for_face=[0,0,4,4]
def frame(i,t):
 typ,n,duration=shots[i]
 if typ=='wide':return core['frame'](n,t)
 u=max(0,min(1,t/duration));scene=scene_for_face[n]
 bg=np.asarray(core['sets'][scene][0]);fg=portraits[n]
 out=Image.new('RGBA',(W,H),(7,13,19,255))
 # Slow push toward each expression. Different scale rates preserve separated planes.
 for arr,zoom,drift in ((bg,1.02+.07*u,22*u),(fg,1.03+.16*u,8*u)):
  step=(1280/W)/zoom
  cx=768+drift;cy=432
  m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
  piece=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
  out=Image.alpha_composite(out,Image.fromarray(piece,'RGBA'))
 rgb=np.asarray(out.convert('RGB'));rgb=np.clip(rgb.astype(np.float32)*core['LIGHT'],0,255).astype('uint8')
 return Image.fromarray(rgb,'RGB')
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1024,2880))
 for i,(_,_,dur) in enumerate(shots):
  for c,t in enumerate((0,dur*.7)):
   sheet.paste(frame(i,t).resize((512,288),Image.Resampling.LANCZOS),(512*c,288*i))
 sheet.save('/tmp/wojownicy-twarze-preview.jpg',quality=92)
elif __name__=='__main__':
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,_,duration) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4'
  p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
