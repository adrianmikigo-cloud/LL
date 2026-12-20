#!/usr/bin/env python3
"""One uninterrupted 150 s 2.5D push from foreground through the second layer."""
from pathlib import Path
import cv2,numpy as np,math,sys,subprocess
from PIL import Image,ImageDraw,ImageFilter
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/zoom-od-przodu';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;W,H,FPS=854,480,30;DURATION=150;cv2.setNumThreads(2)
def clean(im):
 a=np.array(im.convert('RGBA'));a[:,:,3]=cv2.GaussianBlur(cv2.erode(a[:,:,3],np.ones((3,3),np.uint8)),(3,3),.45);return Image.fromarray(a,'RGBA')
def sprite(p,h):
 im=Image.open(p).convert('RGBA');box=im.getchannel('A').point(lambda a:255 if a>15 else 0).getbbox();im=im.crop(box);im=im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS);return clean(im)
background=Image.open(O/'zrodla/02-dalszy-plan.png').convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS)
a=np.asarray(Image.open(O/'zrodla/01-przedni-plan.png').convert('RGB').resize((CW,CH),Image.Resampling.LANCZOS)).astype(np.float32)
r,g,b=a[:,:,0],a[:,:,1],a[:,:,2];diff=g-np.maximum(r,b);alpha=np.clip((75-diff)/55,0,1);a[:,:,1]=np.where(alpha<.99,np.minimum(g,np.maximum(r,b)+8),g)
# Generated floor reached over the characters' landing. Fade only its central upper
# triangle, leaving the side columns intact and making the distant background visible.
ys=np.arange(CH)[:,None];fade=np.clip((ys-545)/35,0,1);alpha[:,370:1165]*=fade
foreground=Image.fromarray(np.dstack((a.astype('uint8'),(alpha*255).astype('uint8'))),'RGBA')
# Characters stand ON the second plate, near its upper half and the far landing.
# Separate files, but they use exactly the same projection as that second plate.
chars=Image.new('RGBA',(CW,CH));shadow=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(shadow);d.ellipse((685,473,736,484),fill=(2,7,10,100));d.ellipse((796,473,842,484),fill=(2,7,10,100));chars=Image.alpha_composite(chars,shadow.filter(ImageFilter.GaussianBlur(3)))
h=sprite(R/'docs/pozy-wojownika/most.png',89);g=sprite(R/'docs/nowe-scenerie-naturalne/warstwy/postacie/straznik-postawa.png',88)
chars.alpha_composite(h,(694,478-h.height));chars.alpha_composite(g,(804,478-g.height))
background.save(L/'02-dalszy-plan.png',optimize=True);foreground.save(L/'01-przedni-plan.png',optimize=True);chars.save(L/'03-postacie.png',optimize=True)
bg=np.asarray(background);fg=np.asarray(foreground);people=np.asarray(chars);GRADE=np.array([.94,.97,1.00],np.float32)
def warp(arr,z,cx=768,cy=432):
 step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
 return Image.fromarray(cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0)),'RGBA')
def frame(t):
 u=max(0,min(1,t/DURATION));z0=5/6;zb=z0*math.exp(math.log(4.2/z0)*u);zf=z0*(zb/z0)**1.46
 # One single focal point, no zoom reset, no change of focal length direction.
 result=Image.new('RGBA',(W,H),(5,10,16,255))
 for arr,z in ((bg,zb),(people,zb),(fg,zf)):result=Image.alpha_composite(result,warp(arr,z))
 rgb=np.clip(np.asarray(result.convert('RGB')).astype(np.float32)*GRADE,0,255).astype('uint8');return Image.fromarray(rgb,'RGB')
if '--preview' in sys.argv:
 times=(0,15,30,50,75,100,125,149.9);sheet=Image.new('RGB',(1024,4*315),(7,13,19));d=ImageDraw.Draw(sheet)
 for i,t in enumerate(times):
  im=frame(t).resize((512,288),Image.Resampling.LANCZOS);x=i%2*512;y=i//2*315;sheet.paste(im,(x,y));d.text((x+6,y+292),f'{t:.1f} s',fill='white')
 sheet.save('/tmp/zoom-od-przodu-preview.jpg',quality=92)
elif __name__=='__main__':
 dest=O/'filmy';dest.mkdir(exist_ok=True);target=dest/'najazd-150s.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe()
 p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
 try:
  for n in range(DURATION*FPS):
   p.stdin.write(frame(n/FPS).tobytes())
   if n%900==0:print('Klatka',n,'/',DURATION*FPS,flush=True)
  p.stdin.close();rc=p.wait()
  if rc:raise SystemExit(rc)
 except BaseException:p.kill();p.wait();raise
 print('Zapisano',target,flush=True)
