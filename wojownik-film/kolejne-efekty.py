#!/usr/bin/env python3
"""Ten additional visual-effect tests on the existing coherent scenery planes."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2,math,random,subprocess,sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/kolejne-efekty';O.mkdir(parents=True,exist_ok=True)
src=R/'wojownik-film/rozne-ujecia-warstwy.py';ns={'__file__':str(src),'__name__':'existing_scenes'}
exec(compile(src.read_text(encoding='utf8').rsplit("\nif '--preview' in sys.argv:",1)[0],str(src),'exec'),ns)
sets=ns['sets'];images=ns['np_sets'];W,H,FPS=854,480,30
cv2.setNumThreads(2)
shots=[('ruiny','ptaki',6,1),('ruiny','kamera',6,-1),('zima','zawieja',6,1),('zima','para',6,-1),('cmentarz','ogniki',6,1),('cmentarz','runa',6,-1),('las','wiatr',6,1),('las','fala',6,-1),('tunel','latarnia',6,1),('tunel','gwiazdy',15,-1)]
depths=(.14,.60,.60,1.52);rng=random.Random(8182)
p=[(rng.randrange(W),rng.randrange(H),rng.uniform(.7,1.4),rng.uniform(0,math.tau),rng.randrange(1,4)) for _ in range(95)]

def frame(i,t):
 scene,fx,duration,direction=shots[i];u=max(0,min(1,t/duration));e=u*u*(3-2*u);travel=direction*(2*e-1)*54;zoom=1.1+.045*e;cy=432
 # Gentle shared camera vibration, while individual depth rates remain distinct.
 hx=1.7*math.sin(t*7.3)+.8*math.sin(t*11) if fx=='kamera' else 0
 hy=1.2*math.sin(t*6.1+.6) if fx=='kamera' else 0
 result=Image.new('RGBA',(W,H),(7,13,19,255))
 for layer_i,(arr,depth) in enumerate(zip(images[scene],depths)):
  if fx=='gwiazdy':z=1.08+(1.32,1.72,1.72,2.02)[layer_i]*e;cx=768+travel*depth*.32;cy=462
  else:z=zoom;cx=768+travel*depth+hx
  step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy+hy-step*H/2]],np.float32)
  warped=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0));result=Image.alpha_composite(result,Image.fromarray(warped,'RGBA'))
 effect=Image.new('RGBA',(W,H));d=ImageDraw.Draw(effect,'RGBA')
 if fx=='ptaki':
  # Bird silhouettes traverse the distant sky, with slow wingbeats.
  for k in range(7):
   x=(W+80-65*t*(.8+.05*k)+k*100)%(W+180)-90;y=55+k*15+4*math.sin(t*.5+k);w=7+k%3;wing=2+4*math.sin(t*4+k)
   d.line((x-w,y-wing,x,y,x+w,y-wing),fill=(8,20,27,185),width=2)
 elif fx=='zawieja':
  for x,y,s,phase,r in p:
   xx=(x-(45+18*math.sin(t*.65))*t*s)%W;yy=(y+43*t*s)%H;rr=r*.65
   d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(224,239,249,160))
 elif fx=='para':
  # Short wisps on the cold air in front of the two figures; illustrative, not mouth-tracked.
  for x,y,phase in [(265,250,0),(583,255,1.4)]:
   for k in range(3):
    age=(t+phase+k*.65)%2.2;a=int(35*max(0,1-age/2.2));r=5+8*age
    d.ellipse((x+age*12-r,y-age*5-r,x+age*12+r,y-age*5+r),fill=(201,228,235,a))
  effect=effect.filter(ImageFilter.GaussianBlur(4))
 elif fx=='ogniki':
  for x,y,s,phase,r in p[:18]:
   xx=(x+15*math.sin(t*.6+phase))%W; yy=150+(y%200)-9*t*s; a=int(40+80*(.5+.5*math.sin(2*t+phase)))
   d.ellipse((xx-4,yy-6,xx+4,yy+6),fill=(80,225,231,a));d.ellipse((xx-1,yy-2,xx+1,yy+2),fill=(212,255,246,min(255,a+80)))
 elif fx=='runa':
  # Rotating graphic ring is a deliberately stylized overlay, not part of the stone texture.
  x,y=435,300;radius=25+4*math.sin(t*.7);a=int(65+40*(1+math.sin(t)))
  d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=(112,218,229,a),width=2)
  for k in range(12):
   theta=k*math.tau/12+t*.5;x1=x+(radius+4)*math.cos(theta);y1=y+(radius+4)*math.sin(theta);x2=x+(radius+10)*math.cos(theta);y2=y+(radius+10)*math.sin(theta);d.line((x1,y1,x2,y2),fill=(160,240,240,a),width=2)
 elif fx=='wiatr':
  for j in range(9):
   x=((j*131+110*t)%(W+200))-100;y=120+j*26+8*math.sin(t*.6+j)
   d.arc((x,y,x+110,y+25),190,345,fill=(198,225,218,85),width=2)
 elif fx=='fala':
  # Rings are an effect overlay at the visible gate, not moving scenery.
  x,y=427,220
  for k in range(3):
   age=(t*.36+k/3)%1; radius=12+age*90;a=int(105*(1-age));d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=(105,232,228,a),width=2)
 elif fx=='latarnia':
  x=100+650*(.5+.5*math.sin(t*.55));d.ellipse((x-100,65,x+100,320),fill=(248,197,125,36));effect=effect.filter(ImageFilter.GaussianBlur(60))
 elif fx=='gwiazdy':
  for x,y,s,phase,r in p[:42]:
   xx=(x+10*math.sin(t*.5+phase))%W;yy=(y-13*t*s)%H;a=int(55+90*(.5+.5*math.sin(t*1.5+phase)));d.ellipse((xx-1,yy-1,xx+1,yy+1),fill=(214,230,230,a))
 result=Image.alpha_composite(result,effect)
 fade=max(0,min(1,t/.3,(duration-t)/.35))
 if fade<1:result=Image.blend(Image.new('RGBA',(W,H),(7,12,18,255)),result,fade)
 return result.convert('RGB')

if '--preview' in sys.argv:
 canvas=Image.new('RGB',(1024,1440))
 for i,(_,fx,duration,_) in enumerate(shots):
  pic=frame(i,duration/2).resize((512,288),Image.Resampling.LANCZOS);canvas.paste(pic,((i%2)*512,(i//2)*288))
 canvas.save('/tmp/kolejne-efekty-preview.jpg',quality=91)
else:
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,fx,duration,_) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4';proc=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):proc.stdin.write(frame(i,n/FPS).tobytes())
   proc.stdin.close();rc=proc.wait()
   if rc:raise SystemExit(rc)
  except BaseException:proc.kill();proc.wait();raise
  print('Zapisano',target,flush=True)
