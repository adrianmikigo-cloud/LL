#!/usr/bin/env python3
"""A large continuous push through three separately generated tunnel planes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2, math, subprocess,sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent; O=R/'docs/tunel-najazd';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864; W,H=1280,720;FPS=30;SECS=12
cv2.setNumThreads(2)

def extract(name):
 im=Image.open(O/f'zrodla/{name}.png').convert('RGB').resize((CW,CH),Image.Resampling.LANCZOS)
 arr=np.asarray(im).astype(np.float32);r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
 # Green screen: isolated green has much larger G than R and B. Feather only the transition.
 excess=g-np.maximum(r,b);alpha=np.clip((75-excess)/55,0,1)
 # Correct green fringing in semi-transparent edge pixels.
 arr[:,:,1]=np.where(alpha<.99,np.minimum(g,np.maximum(r,b)+8),g)
 return Image.fromarray(np.dstack([arr.astype('uint8'),(alpha*255).astype('uint8')]),'RGBA')

def sprite(path,h):
 im=Image.open(R/path).convert('RGBA'); a=im.getchannel('A').point(lambda x:255 if x>15 else 0); im=im.crop(a.getbbox()); return im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)

def make_layers():
 bg=Image.open(O/'zrodla/tlo.png').convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS)
 mid=extract('srodek');front=extract('przod')
 # Match generated rubble to the darker tunnel light.
 for layer, gain in ((mid,.73),(front,.86)):
  rgb=layer.convert('RGB').point(lambda value:round(value*gain));rgb.putalpha(layer.getchannel('A'));layer.paste(rgb)
 chars=Image.new('RGBA',(CW,CH)); d=ImageDraw.Draw(chars,'RGBA')
 d.ellipse((360,699,665,735),fill=(4,9,12,100));d.ellipse((880,699,1115,735),fill=(4,9,12,100))
 hero=sprite('docs/pozy-wojownika/drzwi.png',285);guard=sprite('docs/pozy-wojownika/straznik.png',260)
 chars.alpha_composite(hero,(395,715-hero.height));chars.alpha_composite(guard,(900,715-guard.height))
 for n,im in [('01-tlo',bg),('02-boczne-ruiny',mid),('03-postacie',chars),('04-podloga-i-filar',front)]:im.save(L/f'{n}.png',optimize=True)
 return [np.asarray(im) for im in (bg,mid,chars,front)]

layers=make_layers()
# Crop all layers about the same vanishing point. Near layers grow faster.
def frame(t):
 u=max(0,min(1,t/SECS));e=u*u*(3-2*u)
 center=(768,462); result=Image.new('RGBA',(W,H),(8,14,20,255))
 for arr,factor in zip(layers,(1.12,1.48,1.30,1.80)):
  z=1+factor*e;inv=1/z
  m=np.array([[inv,0,center[0]-W/(2*z)],[0,inv,center[1]-H/(2*z)]],np.float32)
  warped=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
  result=Image.alpha_composite(result,Image.fromarray(warped,'RGBA'))
 # Atmospheric haze is an independent overlay, not an animated roof.
 fx=Image.new('RGBA',(W,H));d=ImageDraw.Draw(fx,'RGBA')
 for j in range(3):
  x=(-120+j*520+18*math.sin(t*.23+j));y=590+j*8
  d.ellipse((x,y,x+600,y+65),fill=(137,181,197,12))
 fx=fx.filter(ImageFilter.GaussianBlur(30));result=Image.alpha_composite(result,fx)
 fade=max(0,min(1,t/.6,(SECS-t)/.7))
 if fade<1:result=Image.blend(Image.new('RGBA',(W,H),(6,12,18,255)),result,fade)
 return result.convert('RGB')

if '--preview' in sys.argv:
 canvas=Image.new('RGB',(1280,1080))
 for j,t in enumerate((1,3,5,7,9,11)):
  im=frame(t).resize((640,360),Image.Resampling.LANCZOS);canvas.paste(im,(640*(j%2),360*(j//2)))
 canvas.save('/tmp/tunel-preview.jpg',quality=92)
else:
 ff=imageio_ffmpeg.get_ffmpeg_exe();target=O/'bez-dzwieku.mp4'
 cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for n in range(FPS*SECS):p.stdin.write(frame(n/FPS).tobytes())
  p.stdin.close();code=p.wait()
  if code:raise SystemExit(code)
 except BaseException:p.kill();p.wait();raise
 print('Zapisano',target,flush=True)
