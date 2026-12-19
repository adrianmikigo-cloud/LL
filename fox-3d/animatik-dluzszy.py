#!/usr/bin/env python3
"""Dłuższy animatik: nowo rysowane ujęcia, animowany rig i autorski dźwięk.
Wymaga Pillow, numpy, imageio-ffmpeg i wcześniejszego lisek-rig-stale-tlo-v2.mp4.
"""
import math, random, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent.parent; ASSETS=ROOT/'fox-3d/animatik-assets'; OUT=ROOT/'docs/lisek-historia-dluzsza.mp4'
W,H,FPS,DURATION=720,1280,24,33
imgs=[Image.open(ASSETS/f'shot-{i}.jpg').convert('RGB') for i in range(6)]
# name, start, end, zoom start/end, focus x/y start/end, rig source offset
shots=[(0,0,3.8,1.02,1.19,.48,.55,.52,.57,0),(1,3.8,6.8,1.05,1.20,.48,.55,.52,.58,0),('rig',6.8,10.8,1.04,1.16,.52,.60,.48,.63,0),(4,10.8,14,1.12,1.30,.50,.58,.55,.58,0),(2,14,17,1.08,1.22,.53,.62,.45,.60,0),('rig',17,21,1.22,1.30,.50,.62,.53,.62,4),(5,21,24,1.12,1.27,.47,.62,.55,.52,0),('rig',24,28,1.08,1.18,.53,.63,.47,.61,8),(3,28,33,1.22,1.02,.50,.60,.50,.43,0)]
rng=random.Random(41); dots=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(1,2.8),rng.uniform(0,6),rng.uniform(5,18)) for _ in range(28)]
def ease(t):return t*t*(3-2*t)
def frame(t,rigdir):
 s=next((s for s in shots if s[1]<=t<s[2]),shots[-1]); idx,start,end,z0,z1,x0,y0,x1,y1,offset=s
 u=max(0,min(1,(t-start)/(end-start))); e=ease(u);z=z0+(z1-z0)*e
 if idx=='rig':
  k=min(359,max(0,int((offset+t-start)*FPS)))+1; im=Image.open(rigdir/f'{k:04d}.jpg').convert('RGB')
 else: im=imgs[idx]
 iw,ih=im.size; cw=iw/z;ch=ih/z;cx=iw*(x0+(x1-x0)*e);cy=ih*(y0+(y1-y0)*e)
 left=max(0,min(iw-cw,cx-cw/2));top=max(0,min(ih-ch,cy-ch/2))
 img=im.crop((int(left),int(top),int(left+cw),int(top+ch))).resize((W,H),Image.Resampling.LANCZOS).convert('RGBA')
 o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o)
 for x,y,r,phase,speed in dots:
  xx=x+8*math.sin(t*.8+phase);yy=(y-t*speed)%H;a=int(25+75*(.5+.5*math.sin(t*1.6+phase)))
  d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(255,231,169,a))
 # Brief, low-intensity shot transitions: avoid prominent flashing.
 if 0<t-start<.18:
  a=int(45*(1-(t-start)/.18));d.rectangle((0,0,W,H),fill=(255,245,225,a))
 if t>32.2:d.rectangle((0,0,W,H),fill=(12,8,29,int(170*ease(min(1,(t-32.2)/.8)))))
 return Image.alpha_composite(img,o).convert('RGB')
# Original synthesized background: soft pads, bell notes and slight transition accents.
sr=44100;tt=np.arange(DURATION*sr,dtype=np.float64)/sr;mix=np.zeros(tt.shape,dtype=np.float64)
notes=[220,261.63,329.63,293.66,246.94,329.63,392,293.66]
for k in range(18):
 n=int(k*1.875*sr);length=min(int(3*sr),len(tt)-n)
 if length<=0:break
 t=np.arange(length)/sr;freq=notes[k%len(notes)];env=np.minimum(1,t/.5)*np.minimum(1,(length/sr-t)/.8)
 mix[n:n+length]+=.033*env*(np.sin(2*np.pi*freq*t)+.33*np.sin(2*np.pi*freq*1.5*t))
for k in range(68):
 n=int(k*.48*sr);length=min(int(.65*sr),len(tt)-n)
 if length<=0:break
 t=np.arange(length)/sr;freq=[659.25,783.99,880,987.77,783.99,659.25,587.33,783.99][k%8]
 mix[n:n+length]+=.026*np.exp(-t*5)*np.sin(2*np.pi*freq*t)
for cut in [s[1] for s in shots[1:]]:
 n=int(cut*sr);length=min(int(.25*sr),len(tt)-n);t=np.arange(length)/sr
 mix[n:n+length]+=.014*np.exp(-t*14)*np.sin(2*np.pi*(330*t+850*t*t))
mix*=np.minimum(1,tt/.4)*np.minimum(1,(DURATION-tt)/1)
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 td=Path(td);rigdir=td/'rig';rigdir.mkdir()
 subprocess.run([ff,'-y','-loglevel','error','-i',str(ROOT/'docs/lisek-rig-stale-tlo-v2.mp4'),'-vf','fps=24','-q:v','3',str(rigdir/'%04d.jpg')],check=True)
 wav=td/'music.wav';raw=td/'picture.mp4'
 with wave.open(str(wav),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(DURATION*FPS):p.stdin.write(frame(n/FPS,rigdir).tobytes())
 p.stdin.close();assert p.wait()==0
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(OUT)],check=True)
print(OUT)
