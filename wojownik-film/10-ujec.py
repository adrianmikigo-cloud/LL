#!/usr/bin/env python3
"""Dziesięć ilustracji z powolnym ruchem kamery i syntetycznym tłem audio."""
from pathlib import Path
import math, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageEnhance
import imageio_ffmpeg
root=Path(__file__).resolve().parent.parent; fps=24; duration=30; w,h=1280,720
imgs=[Image.open(root/f'docs/wojownik-10-ujec/{i:02}.jpg').convert('RGB') for i in range(1,11)]
def frame(n):
 t=n/fps;i=min(9,int(t/3));u=(t-i*3)/3;e=u*u*(3-2*u);img=imgs[i]
 zoom=1.04+.12*e;cw,ch=1600/zoom,900/zoom
 direction=1 if i%2 else -1
 cx=800+direction*(e-.5)*120;cy=450+15*math.sin(u*math.pi)
 x=max(0,min(1600-cw,cx-cw/2)); y=max(0,min(900-ch,cy-ch/2))
 out=img.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((w,h),Image.Resampling.BILINEAR)
 fade=min(1,(t-i*3)/.22,((i+1)*3-t)/.22)
 return ImageEnhance.Brightness(out).enhance(.25+.75*max(0,fade))
sr=44100;ts=np.arange(duration*sr)/sr;rng=np.random.default_rng(31)
noise=rng.normal(0,1,len(ts)); wind=np.convolve(noise,np.ones(700)/700,mode='same')
a=(.025*np.sin(2*np.pi*55*ts)+.012*np.sin(2*np.pi*82.4*ts)+wind*(.20+.08*np.sin(2*np.pi*.09*ts)))*np.minimum(1,ts/.6)*np.minimum(1,(duration-ts)/1)
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 td=Path(td); wav=td/'a.wav'; raw=td/'v.mp4'
 with wave.open(str(wav),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(duration*fps):p.stdin.write(frame(n).tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(wav),'-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(root/'docs/wojownik-10-ujec-film.mp4')],check=True)
