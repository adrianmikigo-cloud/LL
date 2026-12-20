from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import math,subprocess,zipfile,sys
import imageio_ffmpeg
root=Path(__file__).resolve().parent.parent; assets=root/'fox-3d/rig'; bg=Image.open(assets/'background.jpg').convert('RGBA'); head=Image.open(assets/'head.png').convert('RGBA'); body=Image.open(assets/'body.png').convert('RGBA'); tail=Image.open(assets/'tail.png').convert('RGBA'); scarf=Image.open(assets/'scarf.png').convert('RGBA')
W,H=bg.size; FPS=24; SECS=15
out=root/'docs/lisek-rig-20-klatek-v2.zip'; video=root/'docs/lisek-rig-stale-tlo-v2.mp4'
def make(t):
 frame=bg.copy(); phase=2*math.pi*t/3.0
 # A two-part flat 2D puppet; no background camera motion.
 frame.alpha_composite(tail.rotate(7.0*math.sin(phase),resample=Image.Resampling.BICUBIC,center=(282,984)))
 frame.alpha_composite(body)
 frame.alpha_composite(scarf)
 face=head.copy();overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay)
 blink=min(t%3,3-(t%3));blink=max(0,1-abs(blink-1.35)/.13)
 if blink>.1:
  for x,y,rx,ry in [(350,773,17,19),(415,771,13,18)]:
   a=int(255*min(1,(blink-.1)/.3)); d.ellipse((x-rx-2,y-ry-1,x+rx+2,y+ry+2),fill=(198,112,57,a));d.arc((x-rx+1,y-4,x+rx-1,y+11),0,180,fill=(55,31,30,a),width=4)
 op=max(0,math.sin(t*10.8));
 if op>.1:
  h=2+5*op;d.ellipse((379,818,401,819+h),fill=(70,35,31,255),outline=(101,56,45,255),width=2)
  if h>5:d.ellipse((385,816+h,395,818+h),fill=(213,128,117,255))
 face=Image.alpha_composite(face,overlay)
 frame.alpha_composite(face.rotate(2.0*math.sin(phase+.5),resample=Image.Resampling.BICUBIC,center=(354,820)))
 return frame.convert('RGB')
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(video)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE); frames=root/'docs/klatki-rig-v2';frames.mkdir(exist_ok=True)
indices=set(round(i*(FPS*SECS-1)/19) for i in range(20));k=0
for n in range(FPS*SECS):
 im=make(n/FPS);p.stdin.write(im.tobytes())
 if n in indices:
  k+=1;im.save(frames/f'klatka-{k:02}.png',optimize=True)
p.stdin.close();assert p.wait()==0
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for f in sorted(frames.glob('*.png')):z.write(f,f.name)
print('frames:',k,'resolution:',(W,H))
