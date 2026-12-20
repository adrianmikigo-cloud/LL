#!/usr/bin/env python3
"""Five new separately layered locations, natural still poses and ten slow 2.5D shots."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import cv2,numpy as np,math,random,subprocess,sys
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/nowe-scenerie-naturalne';L=O/'warstwy';L.mkdir(parents=True,exist_ok=True)
CW,CH=1536,864;W,H,FPS=854,480,30;cv2.setNumThreads(2)

def guard_pose(label,box):
 # Pose sheet was authored on white: remove the white paper, not the dark armour.
 sheet=Image.open(R/'docs/straznik-plansza-jasna-4k-19.png').convert('RGB')
 x0,y0,x1,y1=box; sx=sheet.width/1568; sy=sheet.height/882
 cut=sheet.crop((round(x0*sx),round(y0*sy),round(x1*sx),round(y1*sy)))
 a=np.asarray(cut).astype(np.float32); whiteness=a.min(axis=2);alpha=np.clip((254-whiteness)*255/30,0,255)
 # unmatte grey edge pixels from white, avoiding pale halos at compositing scale
 aa=alpha/255;rgb=np.where(aa[:,:,None]>.02,(a-255*(1-aa[:,:,None]))/np.maximum(aa[:,:,None],.02),0)
 out=Image.fromarray(np.dstack((np.clip(rgb,0,255).astype('uint8'),alpha.astype('uint8'))),'RGBA')
 bbox=out.getchannel('A').point(lambda n:255 if n>30 else 0).getbbox();out=out.crop(bbox)
 out.save(L/'postacie'/f'straznik-{label}.png',optimize=True);return out

guards={
 'postawa':guard_pose('postawa',(721,279,847,450)),
 'tylem':guard_pose('tylem',(1043,279,1144,451)),
 'ramie':guard_pose('ramie',(1324,72,1462,250)),
 'garda':guard_pose('garda',(1024,72,1165,250)),
 'kleczy':guard_pose('kleczy',(1324,481,1455,652)),
}

def sprite(im,h):
 if isinstance(im,str):im=Image.open(R/im).convert('RGBA')
 a=im.getchannel('A').point(lambda n:255 if n>15 else 0);im=im.crop(a.getbbox());return im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)

def key(path):
 im=Image.open(path).convert('RGB').resize((CW,CH),Image.Resampling.LANCZOS);a=np.asarray(im).astype(np.float32)
 r,g,b=a[:,:,0],a[:,:,1],a[:,:,2];diff=g-np.maximum(r,b);alpha=np.clip((75-diff)/55,0,1)
 a[:,:,1]=np.where(alpha<.99,np.minimum(g,np.maximum(r,b)+8),g)
 return Image.fromarray(np.dstack([a.astype('uint8'),(alpha*255).astype('uint8')]),'RGBA')

names=['klasztor','obserwatorium','swiatynia-wody','biblioteka','wawoz'];
# Separate static illustrations are selected for each shot, not a cycle of walking frames.
configs=[('most','tylem'),('swiatynia','ramie'),('drzwi','postawa'),('swiatynia','garda'),('drzwi','postawa'),('most','kleczy'),('swiatynia','tylem'),('most','garda'),('drzwi','ramie'),('most','postawa')]
sets=[]
for i in range(5):
 bg=Image.open(O/'zrodla'/f'{i+1:02}-tlo.png').convert('RGBA').resize((CW,CH),Image.Resampling.LANCZOS)
 front=key(O/'zrodla'/f'{i+1:02}-przod.png')
 # Generated temple arches cross the characters; retain only the small rock group
 # at bottom right, so no accidental floating walls or large occlusion are introduced.
 if i==2:
  arr=np.array(front);arr[:700,:,3]=0;arr[:,:1240,3]=0;front=Image.fromarray(arr,'RGBA')
 folder=L/names[i];folder.mkdir(exist_ok=True)
 bg.save(folder/'01-tlo.png',optimize=True);front.save(folder/'03-przod.png',optimize=True)
 sets.append([bg,Image.new('RGBA',(CW,CH)),None,front])

characters=[]
for k,(hero_name,guard_name) in enumerate(configs):
 chars=Image.new('RGBA',(CW,CH));shadow=Image.new('RGBA',(CW,CH));d=ImageDraw.Draw(shadow)
 # same ground line for standing figures, with soft contact shadows
 d.ellipse((363,702,595,731),fill=(3,8,12,100));d.ellipse((968,702,1160,731),fill=(3,8,12,100));chars=Image.alpha_composite(chars,shadow.filter(ImageFilter.GaussianBlur(9)))
 h=sprite(f'docs/pozy-wojownika/{hero_name}.png',280)
 g=sprite(guards[guard_name],210 if guard_name=='kleczy' else 270)
 chars.alpha_composite(h,(390,715-h.height));chars.alpha_composite(g,(985,715-g.height))
 chars.save(L/names[k//2]/f'02-postacie-{k+1:02}.png',optimize=True);characters.append(chars)
images=[[np.asarray(v) if v is not None else None for v in layers] for layers in sets]
chars_arrays=[np.asarray(c) for c in characters]
shots=[(i//2,1 if i%2==0 else -1,15 if i==9 else 6,i in (2,3)) for i in range(10)]
depths=(.14,.60,.60,1.52);rng=random.Random(4927)
flakes=[(rng.randrange(W),rng.randrange(H),rng.uniform(.7,1.4),rng.uniform(0,math.tau),rng.uniform(.3,.8)) for _ in range(90)]
def frame(i,t):
 scene,direction,duration,snow=shots[i];u=max(0,min(1,t/duration));base=5/6;travel=direction*54*u
 result=Image.new('RGBA',(W,H),(7,13,19,255));layers=images[scene]
 for j,depth in enumerate(depths):
  arr=chars_arrays[i] if j==2 else layers[j]
  if i==9:z=base+([2.40,2.80,2.80,3.10][j]-base)*u;cx=768+travel*depth*.32;cy=432+30*u
  else:z=base+(.39 if i%2==0 else .40)*u*(1.0 if j==0 else 1.15 if j in (1,2) else 1.5);cx=768+travel*depth;cy=432
  step=(1280/W)/z;m=np.array([[step,0,cx-step*W/2],[0,step,cy-step*H/2]],np.float32)
  piece=cv2.warpAffine(arr,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0));result=Image.alpha_composite(result,Image.fromarray(piece,'RGBA'))
 if snow:
  overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay,'RGBA')
  for x,y,s,phase,r in flakes:
   yy=(y+t*(18+8*s))%H;xx=(x+5*math.sin(t*.5+phase))%W;d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(220,239,250,100))
  result=Image.alpha_composite(result,overlay)
 return result.convert('RGB')

if '--preview' in sys.argv:
 canvas=Image.new('RGB',(1024,2880))
 for i,(_,_,duration,_) in enumerate(shots):
  for c,t in enumerate((0,duration*.55)):
   pic=frame(i,t).resize((512,288),Image.Resampling.LANCZOS);canvas.paste(pic,(c*512,i*288))
 canvas.save('/tmp/nowe-scenerie-naturalne-preview.jpg',quality=91)
elif __name__=='__main__':
 dest=O/'filmy';dest.mkdir(exist_ok=True);ff=imageio_ffmpeg.get_ffmpeg_exe()
 for i,(_,_,duration,_) in enumerate(shots):
  target=dest/f'{i+1:02}.mp4';p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
  try:
   for n in range(duration*FPS):p.stdin.write(frame(i,n/FPS).tobytes())
   p.stdin.close();rc=p.wait()
   if rc:raise SystemExit(rc)
  except BaseException:p.kill();p.wait();raise
  print('Zapisano',target,flush=True)
