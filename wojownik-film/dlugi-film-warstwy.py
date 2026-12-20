#!/usr/bin/env python3
"""Ten camera moves through two previously prepared, matched layer sets."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2,math,subprocess,sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/dlugi-film-warstwy';O.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864; W,H=854,480; FPS,SECS=30,5
cv2.setNumThreads(2)
def load(p):
 im=Image.open(R/p).convert('RGBA');assert im.size==(CW,CH),(p,im.size);return im
A='docs/nowa-scena-paralaksa/warstwy/'
B='docs/tunel-najazd/warstwy/'
outdoor=[load(A+n) for n in ('01-tlo.png','02-ruiny.png','03-wojownik.png','04-pierwszy-plan.png')]
# Add the familiar guard to the same depth as the warrior; feet remain behind the foreground.
chars=outdoor[2].copy();guard=Image.open(R/'docs/pozy-wojownika/straznik.png').convert('RGBA');a=guard.getchannel('A').point(lambda x:255 if x>15 else 0);guard=guard.crop(a.getbbox()); guard=guard.resize((round(guard.width*260/guard.height),260),Image.Resampling.LANCZOS);chars.alpha_composite(guard,(1015,360));outdoor[2]=chars
indoor=[load(B+n) for n in ('01-tlo.png','02-boczne-ruiny.png','03-postacie.png','04-podloga-i-filar.png')]
sets=[[np.asarray(i) for i in scene] for scene in (outdoor,indoor)]
# angle direction; crop height; start/end camera zoom; 60 px source sweep before depth multiplier
configs=[(0,1,432,1.10,1.10),(0,-1,422,1.13,1.13),(0,1,455,1.07,1.16),(0,-1,405,1.16,1.08),(0,1,435,1.08,1.13),(1,-1,438,1.10,1.10),(1,1,450,1.08,1.16),(1,-1,416,1.16,1.08),(1,1,435,1.10,1.10),(1,-1,440,1.08,1.18)]
# Layers are separate full images: background is complete behind the overlaid elements.
# The same depth multiplier for characters and midground keeps them together.
depths=(.14,.60,.60,1.52)

def frame(idx,t):
 group,direction,cy,z0,z1=configs[idx];duration=20 if idx==9 else 7;u=max(0,min(1,t/duration));e=u*u*(3-2*u)
 travel=direction*(2*e-1)*60;z=z0+(z1-z0)*e
 # Render at 480p directly, mapping the 1280x720 virtual camera to the 854x480 output.
 result=Image.new('RGBA',(W,H),(8,14,20,255))
 for layer_index,(layer,depth) in enumerate(zip(sets[group],depths)):
  # The long tenth shot pushes toward the vanishing point for a full 20 seconds.
  # Independently scaled near planes visibly pass the camera faster than the backdrop.
  if idx==9:
   group_zoom=(1.08+(1.32,1.72,1.72,2.02)[layer_index]*e)
   step=(1280/W)/group_zoom; cy=462;cx=768 + travel*depth*.32
  else:
   step=(1280/W)/z;cx=768+travel*depth
  m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
  warped=cv2.warpAffine(layer,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
  result=Image.alpha_composite(result,Image.fromarray(warped,'RGBA'))
 # Light mist overlay (kept subtle so movement of the scene itself remains visible).
 if idx in (2,4,6,9):
  haze=Image.new('RGBA',(W,H));d=ImageDraw.Draw(haze,'RGBA');x=-160+30*math.sin(t*.4)
  for i in range(3):d.ellipse((x+i*330,385,x+i*330+400,435),fill=(150,193,204,15))
  result=Image.alpha_composite(result,haze.filter(ImageFilter.GaussianBlur(18)))
 fade=max(0,min(1,t/.30,(duration-t)/.35))
 if fade<1:result=Image.blend(Image.new('RGBA',(W,H),(7,12,18,255)),result,fade)
 return result.convert('RGB')


if '--preview' in sys.argv:
 img=Image.new('RGB',(1024,864))
 for j,t in enumerate((1,5,9,13,17,19)):
  im=frame(9,t).resize((512,288),Image.Resampling.LANCZOS);img.paste(im,((j%2)*512,(j//2)*288))
 img.save('/tmp/dlugi-najazd-preview.jpg',quality=92)
else:
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i in range(10):
  duration=20 if i==9 else 7;target=dest/f'{i+1:02}.mp4'
  p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(FPS*duration):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
