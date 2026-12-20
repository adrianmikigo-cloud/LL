#!/usr/bin/env python3
"""Ten shots: matched planes, revised cemetery, snow only, and no other overlays."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,cv2,math,random,subprocess,sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/czyste-plany-snieg';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
src=R/'wojownik-film/rozne-ujecia-warstwy.py';ns={'__file__':str(src),'__name__':'matched_layers'}
exec(compile(src.read_text(encoding='utf8').rsplit("\nif '--preview' in sys.argv:",1)[0],str(src),'exec'),ns)
sets=ns['sets'];W,H,FPS=854,480,30;CW,CH=1536,864;cv2.setNumThreads(2)
# New, fully painted cemetery background has no foreground tiles beneath the independently generated floor.
bg=Image.open(O/'zrodla/cmentarz-tlo.png').convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS)
front=ns['key'](O/'zrodla/cmentarz-przod.png');shifted=Image.new('RGBA',(CW,CH));shifted.alpha_composite(front,(0,110));front=shifted
# Rebuild the characters with softer contact shadows on the painted soil.
chars=Image.new('RGBA',(CW,CH));shadow=Image.new('RGBA',(CW,CH));sd=ImageDraw.Draw(shadow,'RGBA')
sd.ellipse((415,686,615,712),fill=(5,10,13,90));sd.ellipse((945,686,1105,712),fill=(5,10,13,90))
chars=Image.alpha_composite(chars,shadow.filter(ImageFilter.GaussianBlur(9)))
hero=ns['sprite']('docs/pozy-wojownika/drzwi.png',290);guard=ns['sprite']('docs/pozy-wojownika/straznik.png',255)
chars.alpha_composite(hero,(410,700-hero.height));chars.alpha_composite(guard,(945,700-guard.height))
sets['cmentarz']=[bg,Image.new('RGBA',(CW,CH)),chars,front]
for label,im in (('01-tlo',bg),('02-postacie',sets['cmentarz'][2]),('03-nagrobek-i-podloga',front)):im.save(L/f'{label}.png',optimize=True)
images={name:[np.asarray(im) for im in layers] for name,layers in sets.items()}
# scene, direction, start zoom, end zoom, seconds, snow
shots=[('ruiny',1,1.10,1.10,6,False),('ruiny',-1,1.14,1.08,6,False),
 ('zima',1,1.10,1.10,6,True),('zima',-1,1.08,1.16,6,True),
 ('cmentarz',1,1.10,1.10,6,False),('cmentarz',-1,1.14,1.08,6,False),
 ('las',1,1.10,1.10,6,False),('las',-1,1.08,1.15,6,False),
 ('tunel',1,1.10,1.10,6,False),('tunel',-1,1.08,2.40,15,False)]
depths=(.14,.60,.60,1.52);rng=random.Random(4927)
flakes=[(rng.randrange(W),rng.randrange(H),rng.uniform(.7,1.4),rng.uniform(0,math.tau),rng.randrange(2,5)) for _ in range(90)]
def frame(i,t):
 scene,direction,z0,z1,duration,snow=shots[i];u=max(0,min(1,t/duration));e=u*u*(3-2*u);travel=direction*(2*e-1)*54;z=z0+(z1-z0)*e;cy=432
 result=Image.new('RGBA',(W,H),(7,13,19,255))
 for j,(arr,depth) in enumerate(zip(images[scene],depths)):
  if i==9:z=1.08+(1.32,1.72,1.72,2.02)[j]*e;cx=768+travel*depth*.32;cy=462
  else:cx=(700 if scene=='cmentarz' else 768)+travel*depth
  step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
  warped=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0));result=Image.alpha_composite(result,Image.fromarray(warped,'RGBA'))
 # Snow is the only added animated visual effect. No fog, glows, birds, runes or particles elsewhere.
 if snow:
  overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay,'RGBA')
  for x,y,s,phase,r in flakes:
   speed=25 if r<4 else 69; yy=(y+t*speed*s)%H;xx=(x+8*math.sin(t*.7+phase))%W;rr=r*.5 if r<4 else r*1.2
   d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(220,239,250,110 if r<4 else 190))
  result=Image.alpha_composite(result,overlay)
 # A short fade at each edit; no animated effects other than snow.
 fade=max(0,min(1,t/.3,(duration-t)/.35))
 if fade<1:result=Image.blend(Image.new('RGBA',(W,H),(7,12,18,255)),result,fade)
 return result.convert('RGB')

if '--preview' in sys.argv:
 canvas=Image.new('RGB',(1024,1440))
 for i,(_,_,_,_,duration,_) in enumerate(shots):
  pic=frame(i,duration/2).resize((512,288),Image.Resampling.LANCZOS);canvas.paste(pic,((i%2)*512,(i//2)*288))
 canvas.save('/tmp/czyste-plany-snieg-preview.jpg',quality=91)
else:
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,_,_,_,duration,_) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4';p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
