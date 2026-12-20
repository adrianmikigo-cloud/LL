#!/usr/bin/env python3
"""Short 2.5D camera test using registered, same-canvas scene layers."""
from pathlib import Path
from PIL import Image
import imageio_ffmpeg, subprocess, sys
ROOT=Path(__file__).resolve().parent.parent
P=ROOT/'docs/nowa-scena-paralaksa/warstwy'
W,H,FPS,SECS=1280,720,24,10
names=['01-tlo.png','02-ruiny.png','03-wojownik.png','04-pierwszy-plan.png','05-mgla.png']
layers=[Image.open(P/name).convert('RGBA') for name in names]
assert all(im.size==(1536,864) for im in layers)
# A fixed viewport within overscan. Values describe total horizontal depth response,
# not arbitrary unrelated animations: the camera's eased move is shared by all.
responses=[14,28,40,65,18]
def frame(t):
 u=t/SECS;ease=u*u*(3-2*u);camera=2*ease-1
 out=Image.new('RGBA',(W,H),(6,12,18,255))
 for im,amp in zip(layers,responses):
  x=128+round(amp*camera);piece=im.crop((x,72,x+W,72+H));out=Image.alpha_composite(out,piece)
 fade=max(0,min(1,t/.45,(SECS-t)/.55))
 if fade<1:out=Image.blend(Image.new('RGBA',(W,H),(7,13,19,255)),out,fade)
 return out.convert('RGB')
if '--preview' in sys.argv:
 o=Image.new('RGB',(1280,360))
 for j,t in enumerate((1,9)):o.paste(frame(t).resize((640,360),Image.Resampling.LANCZOS),(j*640,0))
 o.save('/tmp/nowa-scena-poczatek-koniec.jpg',quality=93)
else:
 target=ROOT/'docs/nowa-scena-paralaksa/animacja.mp4';ff=imageio_ffmpeg.get_ffmpeg_exe()
 cmd=[ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for n in range(FPS*SECS):p.stdin.write(frame(n/FPS).tobytes())
  p.stdin.close();rc=p.wait()
  if rc:raise SystemExit(rc)
 except BaseException:p.kill();p.wait();raise
