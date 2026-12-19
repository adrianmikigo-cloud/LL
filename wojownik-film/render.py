#!/usr/bin/env python3
"""Animatik z sześciu ilustracji i autorskich syntetycznych efektów dźwiękowych."""
from pathlib import Path
import math, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parent.parent
FPS=24; W,H=1280,720; D=18
shots=[(0,4,0),(4,6.5,1),(6.5,8.5,2),(8.5,11,3),(11,13,4),(13,18,5)]
imgs=[Image.open(ROOT/f'docs/wojownik-ujecia/{i:02}.jpg').convert('RGB') for i in range(1,7)]
rng=np.random.default_rng(42); ff=imageio_ffmpeg.get_ffmpeg_exe()
def frame(t):
 a,b,i=next((x for x in shots if x[0]<=t<x[1]), shots[-1]); u=(t-a)/(b-a); e=u*u*(3-2*u)
 im=imgs[i]; w,h=im.size
 z=[1.03+.12*e,1.1+.09*e,1.04+.11*e,1.16,1.05+.10*e,1.03+.16*e][i]
 cw,ch=w/z,h/z; focus=[(.5,.52),(.53,.5),(.50,.46),(.35+.30*e,.53),(.50,.5),(.56,.52)][i]
 x=max(0,min(w-cw,w*focus[0]-cw/2));y=max(0,min(h-ch,h*focus[1]-ch/2))
 im=im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((W,H),Image.Resampling.BILINEAR).convert('RGBA')
 if i==3:
  o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o)
  for k in range(14):
   yy=(k*71+int(t*215))%H;xx=(k*229+int(t*850))%(W+300)-150
   d.line((xx,yy,xx+110+(k%3)*40,yy-3),fill=(210,220,225,38),width=2)
  im=Image.alpha_composite(im,o)
 fade=min(1,t/.45,(D-t)/.8)
 if fade<1:
  im=Image.blend(Image.new('RGBA',(W,H),(5,8,14,255)),im,max(0,fade))
 return im.convert('RGB')
sr=44100; tt=np.arange(sr*D)/sr
# Syntetyczne tło: ciemny dron i delikatny przefiltrowany szum wiatru.
noise=rng.normal(0,1,len(tt)); wind=np.convolve(noise,np.ones(700)/700,mode='same')
audio=.035*np.sin(2*np.pi*55*tt)+.018*np.sin(2*np.pi*82.4*tt)+wind*(.25+.15*np.sin(2*np.pi*.1*tt))
def burst(start,length,signal):
 a=int(start*sr); n=int(length*sr); t=np.arange(n)/sr
 audio[a:a+n]+=signal(t,n)
# skórzany, cichy szelest przy zaciśnięciu dłoni
burst(4.4,.5,lambda t,n: .045*rng.normal(0,1,n)*np.exp(-t*13)*np.sin(2*np.pi*700*t))
# ostry syntetyczny błysk przy oku
burst(6.7,1.0,lambda t,n: .13*np.exp(-t*7)*(np.sin(2*np.pi*1600*t)+.5*np.sin(2*np.pi*2410*t)))
# biegnące kroki i szum przyspieszenia
for start in [8.60,9.03,9.46,9.89,10.32,10.75]:
 burst(start,.18,lambda t,n: .18*np.exp(-t*20)*np.sin(2*np.pi*(90*t-80*t*t)))
burst(8.5,2.4,lambda t,n: .024*rng.normal(0,1,n)*np.sin(np.pi*t/2.4)**2)
# Niskie uderzenie i czysty ton artefaktu.
burst(13,1.5,lambda t,n:.14*np.exp(-t*3)*np.sin(2*np.pi*(65*t-10*t*t)))
burst(13.1,4.8,lambda t,n:.024*np.sin(2*np.pi*440*t)*np.sin(np.pi*t/4.8)**2+.018*np.sin(2*np.pi*660*t)*np.sin(np.pi*t/4.8)**2)
audio*=np.minimum(1,tt/.6)*np.minimum(1,(D-tt)/.9)
with tempfile.TemporaryDirectory() as d:
 d=Path(d); raw=d/'video.mp4'; wav=d/'sound.wav'
 with wave.open(str(wav),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(audio,-.95,.95)*32767).astype('<i2').tobytes())
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(FPS*D):p.stdin.write(frame(n/FPS).tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError('video encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(wav),'-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(ROOT/'docs/wojownik-cinematic-animatik.mp4')],check=True)
