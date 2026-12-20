#!/usr/bin/env python3
"""Oryginalny animatik 2D: ruch kadru, ciecia, ilustracje i syntetyczna muzyka.
Wymaga Python 3, Pillow, numpy, imageio-ffmpeg; python fox-3d/animatik.py
"""
import math, random, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent.parent; ASSETS=ROOT/'fox-3d/animatik-assets'; OUT=ROOT/'docs/lisek-animatik.mp4'
W,H,FPS,DURATION=720,1280,24,15
imgs=[Image.open(ASSETS/f'shot-{i}.jpg').convert('RGB') for i in range(4)]
# Authored shots: picture, start, end, zoom from/to, x and y focal point from/to.
shots=[(0,0,2.5,1.02,1.28,.48,.56,.53,.59),(1,2.5,5.1,1.08,1.24,.46,.56,.54,.58),(2,5.1,8.2,1.06,1.25,.55,.62,.46,.60),(2,8.2,10.2,1.38,1.52,.66,.46,.63,.41),(3,10.2,15,1.28,1.02,.50,.62,.50,.43)]
rng=random.Random(12); dust=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(1,3),rng.uniform(0,6),rng.uniform(5,20)) for _ in range(28)]
def smooth(t): return t*t*(3-2*t)
def render(t):
 shot=next((s for s in shots if s[1]<=t<s[2]),shots[-1]); idx,start,end,z0,z1,x0,y0,x1,y1=shot
 u=min(1,max(0,(t-start)/(end-start))); e=smooth(u); z=z0+(z1-z0)*e
 im=imgs[idx];iw,ih=im.size;cw=iw/z;ch=ih/z
 cx=iw*(x0+(x1-x0)*e);cy=ih*(y0+(y1-y0)*e)
 left=max(0,min(iw-cw,cx-cw/2));top=max(0,min(ih-ch,cy-ch/2))
 frame=im.crop((int(left),int(top),int(left+cw),int(top+ch))).resize((W,H),Image.Resampling.LANCZOS).convert('RGBA')
 o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o)
 for x,y,r,phase,speed in dust:
  xx=x+8*math.sin(t*.8+phase);yy=(y-t*speed)%H;a=int(30+100*(.5+.5*math.sin(t*2+phase)))
  d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(255,231,169,a))
 # Short soft flash reinforces the hard visual cuts without copying source video.
 for cut in (2.5,5.1,8.2,10.2):
  delta=abs(t-cut)
  if delta<.10:
   a=int(80*(1-delta/.1));d.rectangle((0,0,W,H),fill=(255,245,220,a))
 if t>14.3:d.rectangle((0,0,W,H),fill=(12,8,29,int(160*smooth(min(1,(t-14.3)/.7)))))
 return Image.alpha_composite(frame,o).convert('RGB')
# A quiet original synthesised score: layered tones and short sparkly bells.
sr=44100;tt=np.arange(DURATION*sr,dtype=np.float64)/sr; audio=np.zeros(tt.shape,dtype=np.float64)
for k in range(8):
 start=k*1.875; n=int(start*sr); length=min(int(2.8*sr),len(tt)-n); t=np.arange(length)/sr
 freq=[220,261.63,329.63,293.66,246.94,329.63,392,293.66][k];env=np.minimum(1,t/.5)*np.minimum(1,(length/sr-t)/.8)
 audio[n:n+length]+=.035*env*(np.sin(2*np.pi*freq*t)+.35*np.sin(2*np.pi*freq*1.5*t))
for k in range(30):
 start=k*.48; n=int(start*sr);length=min(int(.65*sr),len(tt)-n)
 if length<=0:continue
 t=np.arange(length)/sr;freq=[659.25,783.99,880,987.77,783.99,659.25,587.33,783.99][k%8]
 audio[n:n+length]+=.030*np.exp(-t*5)*np.sin(2*np.pi*freq*t)
for cut in [2.5,5.1,8.2,10.2]:
 n=int(cut*sr);length=min(int(.30*sr),len(tt)-n);t=np.arange(length)/sr
 audio[n:n+length]+=.022*np.exp(-t*14)*np.sin(2*np.pi*(330*t+850*t*t))
audio*=np.minimum(1,tt/.3)*np.minimum(1,(DURATION-tt)/1)
with tempfile.TemporaryDirectory() as td:
 wav=Path(td)/'music.wav'; raw=Path(td)/'picture.mp4'
 with wave.open(str(wav),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
 ff=imageio_ffmpeg.get_ffmpeg_exe();cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(DURATION*FPS):p.stdin.write(render(i/FPS).tobytes())
 p.stdin.close();assert p.wait()==0
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(OUT)],check=True)
print(OUT)
