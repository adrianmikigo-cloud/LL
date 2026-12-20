#!/usr/bin/env python3
"""Ten 2.5D scene tests with two static-illustration characters and effects."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import imageio_ffmpeg,cv2,numpy as np
import math,random,subprocess,sys
ROOT=Path(__file__).resolve().parent.parent
P=ROOT/'docs/test-10-ujec-480p';(P/'filmy').mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;W,H,FPS,SECS=1280,720,30,5
cv2.setNumThreads(2)

def resize_height(p,h):
 im=Image.open(ROOT/p).convert('RGBA');return im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)
# Landscape sources are independent artworks; each is one flat backdrop.
backgrounds=[resize_height(f'docs/test-10-ujec-480p/zrodla/nowa-{i:02}.png' if i in (4,5,10) else f'docs/10-animacji-warstwy/tla/{i:02}.jpg',900) for i in range(1,11)]
def pose(n):
 im=Image.open(ROOT/f'docs/wojownik-pozy-40/{n:02}.png').convert('RGBA')
 # Crop transparent padding before sizing, rather than scaling the original 900x1200 canvas.
 alpha=im.getchannel('A').point(lambda a:255 if a>10 else 0);im=im.crop(alpha.getbbox())
 h=290 if n not in (5,7,9,10) else 230
 return im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)
hero=[pose(n) for n in (1,2,3,4,5,6,7,9,10)]
foregrounds=[resize_height(f'docs/wycinki-paralaksa/{i:02}/01-podloze.png',900) for i in range(1,11)]
sides={i:resize_height(f'docs/wycinki-paralaksa/{i:02}/02-boczne-skaly.png',900) for i in (3,8)}
guard=resize_height('docs/pozy-wojownika/straznik.png',285)
rock=resize_height('docs/paralaksa-plany-2/01-skalny-wystep.png',350)
rubble=resize_height('docs/paralaksa-plany-2/03-gruzy.png',145)
roots=resize_height('docs/paralaksa-plany-2/05-korzenie.png',200)
# dx hero, guard, base height, source pose, foreground and effect
configs=[
 (350,940,690,2,'none','dust'),
 (230,530,620,0,'none','mist'),
 (385,930,694,3,'none','light'),
 (430,970,710,6,'none','mist'),
 (400,980,690,7,'none','dust'),
 (390,930,690,8,'none','rain'),
 (400,950,690,1,'none','snow'),
 (380,950,690,4,'none','embers'),
 (360,960,690,5,'none','rain'),
 (400,930,690,2,'none','mist'),
]
# Separate reusable atmospheric overlay: no single surface is split and moved apart.
fog=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(fog)
for x,y in [(-200,600),(300,625),(850,600),(1350,630)]:d.ellipse((x,y,x+620,y+95),fill=(152,190,202,26))
fog=fog.filter(ImageFilter.GaussianBlur(40))
shadow=Image.new('RGBA',(200,50));sd=ImageDraw.Draw(shadow);sd.ellipse((25,12,175,38),fill=(3,8,12,180));shadow=shadow.filter(ImageFilter.GaussianBlur(7))
part=[]
for i in range(10):
 rng=random.Random(352+i);part.append([(rng.randrange(CW),rng.randrange(CH),rng.randrange(1,4),rng.uniform(.7,1.3),rng.randrange(300)) for _ in range(115)])

def ease(u):return u*u*(3-2*u)
def bg_crop(bg,shift,which):
 # All scenery remains continuous: there is no independently animated ceiling.
 center=bg.width/2
 if which==2:center-=250
 if which==3:center=CW/2+100
 maxshift=(bg.width-CW)/2-3
 start=max(0,min(bg.width-CW,center-CW/2+shift)) if maxshift>=0 else 0
 a=np.asarray(bg);m=np.array([[1,0,float(start)],[0,1,18]],dtype=np.float32)
 return Image.fromarray(cv2.warpAffine(a,m,(CW,CH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE),'RGBA')

def frame(scene,t):
 u=max(0,min(1,t/SECS));e=ease(u); hx,gx,base,pose,fg,effect=configs[scene-1]
 # Alternate slow tracks, pushes and combined movement.
 directions={2:120,3:-105,4:125,5:-100,6:80,7:-115,8:75,9:-90,10:90}
 cam=(e-.5)*directions[scene]
 # Varied push-ins and pull-backs, kept modest to preserve shot edges.
 zoom=(1.12-.10*e) if scene in (4,9) else (1+(0.18 if scene in (3,6,8,10) else 0.06)*e)
 canvas=bg_crop(backgrounds[scene-1],cam*.28,scene)
 # Separate side rocks cut from the same source, with restrained differential movement.
 if scene in sides:
  side_layer=bg_crop(sides[scene],cam*.28 + 18*(e-.5),scene)
  canvas.alpha_composite(side_layer)
 # Full sprite moves imperceptibly as a breath; no individual limb is animated.
 breaths=[1+.006*math.sin(2*math.pi*t/3.5),1+.005*math.sin(2*math.pi*t/4.3+1.0)]
 for base_x,spr,b,ground in [(hx,hero[pose],breaths[0],base),(gx,guard,breaths[1],base-55 if scene==2 else base)]:
  x=round(base_x-cam*.58+(e*30 if spr is not guard and scene in (2,3,7,9) else 0));scale=.88 if scene==2 and spr is guard else 1; width=round(spr.width*scale);height=round(spr.height*b*scale);sp=spr.resize((width,height),Image.Resampling.BILINEAR)
  # Position the visible body over a soft shadow; the cloak extends to the right.
  shadow_x=x+round(width*(.58 if spr is not guard else .54))-100
  canvas.alpha_composite(shadow,(shadow_x,ground-24));canvas.alpha_composite(sp,(x,ground-height))
 # Align the cutout to the background, adding only a very small foreground shift.
 if scene not in (4,5,10):
  ground_layer=bg_crop(foregrounds[scene-1],cam*.28 + 14*(e-.5),scene)
  canvas.alpha_composite(ground_layer)
 if fg=='rock':canvas.alpha_composite(rock,(round(-95-cam*1.05) if scene in (4,8) else round(1350-cam*1.05),520))
 elif fg=='rubble':canvas.alpha_composite(rubble,(round(950-cam*1.05),790))
 elif fg=='roots':canvas.alpha_composite(roots,(round(1130-cam*1.05),735))
 canvas.alpha_composite(fog,(round(-10*math.sin(t*.25)),0))
 fx=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(fx)
 if effect=='light':
  # Subtle cool light rays, alpha only; no strong strobe.
  a=int(7+4*(1+math.sin(t*.7)));d.polygon([(700,0),(760,0),(1150,680),(950,680)],fill=(180,224,237,a))
 if effect in ('rain','snow','embers','dust'):
  for x,y,r,s,seed in part[scene-1]:
   if effect=='rain':
    xx=(x-t*75*s)%CW; yy=(y+t*320*s)%CH;d.line((xx,yy,xx-4,yy+13),fill=(180,202,212,75),width=1)
   elif effect=='snow':
    xx=(x+15*math.sin(t*.7+seed))%CW;yy=(y+t*43*s)%CH;d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(220,238,244,145))
   elif effect=='embers':
    xx=(x+9*math.sin(t+seed))%CW;yy=(y-t*38*s)%CH;d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(251,149,62,140))
   else:
    xx=(x-t*11*s)%CW;yy=(y+math.sin(t+seed)*5)%CH;d.ellipse((xx-r/2,yy-r/2,xx+r/2,yy+r/2),fill=(204,219,217,65))
 canvas=Image.alpha_composite(canvas,fx)
 # Shared optical push-in; sampled fractionally to avoid discrete crop stepping.
 inv=1/zoom;aff=(inv,0,CW/2-W/(2*zoom),0,inv,CH/2-H/(2*zoom))
 matrix=np.array([[aff[0],0,aff[2]],[0,aff[4],aff[5]]],dtype=np.float32)
 out=Image.fromarray(cv2.warpAffine(np.asarray(canvas),matrix,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE),'RGBA')
 fade=max(0,min(1,t/.35,(SECS-t)/.4))
 if fade<1:out=Image.blend(Image.new('RGBA',(W,H),(7,12,18,255)),out,fade)
 return out.convert('RGB')


# Nine distinct scenes; final tenth scene is the dedicated layered tunnel rendered separately.
shots=[2,3,4,5,6,7,8,9,10]
if '--preview' in sys.argv:
 out=Image.new('RGB',(1280,1800))
 for j,scene in enumerate(shots):
  im=frame(scene,2.5).resize((640,360),Image.Resampling.LANCZOS);out.paste(im,((j%2)*640,(j//2)*360))
 out.save('/tmp/test-10-ujec-480-preview.jpg',quality=90)
else:
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 for idx,scene in enumerate(shots,1):
  target=P/f'filmy/{idx:02}.mp4'
  cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','854x480','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  try:
   for n in range(SECS*FPS):
    im=frame(scene,n/FPS).resize((854,480),Image.Resampling.LANCZOS);p.stdin.write(im.tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
