#!/usr/bin/env python3
"""1080p60 single long 2.5D push, separate idle cycles and light in the sky."""
from pathlib import Path
import sys,math,time,subprocess
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFilter
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/zoom-1080-czekanie';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;DURATION=150;FPS=60;W,H=(960,540) if '--preview' in sys.argv else (1920,1080);cv2.setNumThreads(2)
def read_rgba(p):return np.array(Image.open(p).convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS))
prev=R/'docs/zoom-od-przodu/warstwy';base=Image.open(prev/'02-dalszy-plan.png').convert('RGB')
shadow=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(shadow);d.ellipse((685,473,736,484),fill=(2,7,10,100));d.ellipse((796,473,842,484),fill=(2,7,10,100));shadow=shadow.filter(ImageFilter.GaussianBlur(3));background=np.array(Image.alpha_composite(base.convert('RGBA'),shadow).convert('RGB'))
foreground=read_rgba(prev/'01-przedni-plan.png')
Image.fromarray(background).save(L/'02-dalszy-plan.png',optimize=True);Image.fromarray(foreground).save(L/'01-przedni-plan.png',optimize=True)
# Extract all idle sprites with one common bounding box for each character.
# The sprites remain at source resolution until the final on-screen resize.
cycles={};boxes={}
for who in ('wojownik','straznik'):
 raw={mode:[np.array(Image.open(O/'klatki'/who/mode/f'{i:02}.png').convert('RGBA')) for i in range(13)] for mode in ('oddech','spojrzenie','ciezar')}
 union=np.zeros((432,768),np.uint8)
 for imgs in raw.values():
  for arr in imgs:union=np.maximum(union,arr[:,:,3])
 yy,xx=np.nonzero(union>24);x0=max(0,xx.min()-2);x1=min(768,xx.max()+3);y0=max(0,yy.min()-2);y1=min(432,yy.max()+3);boxes[who]=(int(x0),int(y0),int(x1),int(y1))
 cycles[who]={mode:[np.ascontiguousarray(im[y0:y1,x0:x1]) for im in imgs] for mode,imgs in raw.items()}
Image.fromarray(cycles['wojownik']['oddech'][0],'RGBA').save(L/'03-wojownik-kadr-01.png',optimize=True)
Image.fromarray(cycles['straznik']['oddech'][0],'RGBA').save(L/'04-straznik-kadr-01.png',optimize=True)
# The glow mask is limited to the visible light-blue SKY of the background.
yy=np.arange(CH,dtype=np.float32)[:,None];sky=((background[:,:,2]>155)&(background[:,:,0]>100)&(yy<205)).astype('uint8')*255
sky=cv2.GaussianBlur(sky,(0,0),7).astype(np.float32)/255
sky_tint=(sky[:,:,None]*np.array([24.,33.,40.],np.float32)[None,None,:]).astype('float32')
cv2.imwrite(str(L/'05-maska-nieba.png'),(sky*255).astype('uint8'))
GRADE=np.array([.94,.97,1.00],np.float32);background=np.clip(background.astype(np.float32)*GRADE,0,255).astype('uint8');foreground[:,:,:3]=np.clip(foreground[:,:,:3].astype(np.float32)*GRADE,0,255).astype('uint8')
for seq in cycles.values():
 for frames in seq.values():
  for a in frames:a[:,:,:3]=np.clip(a[:,:,:3].astype(np.float32)*GRADE,0,255).astype('uint8')
def pulse(t):
 v=0.
 for start in (5,16,27,38):
  u=(t-start)/4
  if 0<=u<=1:v=max(v,math.sin(math.pi*u)**2)
 return v
def affine(z):
 step=(1280/W)/z;return np.array([[step,0,768-step*W/2],[0,step,432-step*H/2]],np.float32)
def composite(base,layer):
 alpha=layer[:,:,3];a=cv2.merge((alpha,alpha,alpha));inv=cv2.bitwise_not(a)
 return cv2.add(cv2.multiply(base,inv,scale=1/255),cv2.multiply(layer[:,:,:3],a,scale=1/255))
def idle(who,t):
 # Return to baseline after each gradual movement; offsets differ for each figure.
 local=(t+(0 if who=='wojownik' else 7))%24
 if local<4:mode='oddech';u=local/4
 elif local<8:mode='spojrzenie';u=(local-4)/4
 elif local<12:mode='oddech';u=(local-8)/4
 elif local<16:mode='ciezar';u=(local-12)/4
 elif local<20:mode='oddech';u=(local-16)/4
 else:return cycles[who]['oddech'][0]
 pos=12*(.5-.5*math.cos(2*math.pi*u));lo=int(pos);hi=min(12,lo+1);blend=pos-lo
 if blend<.01:return cycles[who][mode][lo]
 return cv2.addWeighted(cycles[who][mode][lo],1-blend,cycles[who][mode][hi],blend,0)
def add_actor(out,who,t,z):
 arr=idle(who,t);scale=(W/1280)*z;world_h=89 if who=='wojownik' else 88
 hh=max(1,round(world_h*scale));ww=max(1,round(hh*arr.shape[1]/arr.shape[0]));res=cv2.resize(arr,(ww,hh),interpolation=cv2.INTER_LINEAR)
 world_x=716 if who=='wojownik' else 822;x=int(W/2+(world_x-768)*scale-ww/2);y=int(H/2+(478-432)*scale-hh)
 x0=max(0,x);y0=max(0,y);x1=min(W,x+ww);y1=min(H,y+hh)
 if x0<x1 and y0<y1:out[y0:y1,x0:x1]=composite(out[y0:y1,x0:x1],res[y0-y:y1-y,x0-x:x1-x])
 return out
def frame(t):
 u=max(0,min(1,t/DURATION));z0=5/6;zb=z0*math.exp(math.log(4.2/z0)*u);zf=z0*(zb/z0)**1.46
 intensity=pulse(t);a=background if intensity<.001 else np.clip(background.astype(np.float32)+sky_tint*intensity,0,255).astype('uint8')
 out=cv2.warpAffine(a,affine(zb),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(5,10,16))
 out=add_actor(out,'wojownik',t,zb);out=add_actor(out,'straznik',t,zb)
 # The nearest floor and pillars are fully out of frame after 90 s.
 if t<90:
  fg=cv2.warpAffine(foreground,affine(zf),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0));out=composite(out,fg)
 return out
if '--preview' in sys.argv:
 times=(0,8,18,28,50,75,125,149.9);sheet=Image.new('RGB',(1024,4*315),(7,13,19));d=ImageDraw.Draw(sheet)
 for i,t in enumerate(times):
  im=Image.fromarray(frame(t),'RGB').resize((512,288),Image.Resampling.LANCZOS);x=i%2*512;y=i//2*315;sheet.paste(im,(x,y));d.text((x+6,y+292),f'{t:.1f} s',fill='white')
 sheet.save('/tmp/zoom-1080-preview.jpg',quality=92)
elif __name__=='__main__':
 dest=O/'filmy';dest.mkdir(exist_ok=True);bench=next((int(x.split('=',1)[1]) for x in sys.argv if x.startswith('--benchmark=')),None)
 target=Path('/tmp/zoom-1080-benchmark.mp4') if bench else dest/'najazd-150s-1080p60.mp4';count=bench or DURATION*FPS;ff=imageio_ffmpeg.get_ffmpeg_exe()
 p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-b:v','3200k','-maxrate','4200k','-bufsize','8400k','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
 start=time.monotonic()
 try:
  for n in range(count):
   p.stdin.write(frame(n/FPS).tobytes())
   if n%900==0:print('Klatka',n,'/',count,'czas',round(time.monotonic()-start,1),flush=True)
  p.stdin.close();rc=p.wait()
  if rc:raise SystemExit(rc)
 except BaseException:p.kill();p.wait();raise
 print('Zapisano',target,'sekund renderowania',round(time.monotonic()-start,1),flush=True)
