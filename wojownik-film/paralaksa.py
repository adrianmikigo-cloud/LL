#!/usr/bin/env python3
"""Krótki animatik 2.5D z oddzielnym tłem, wojownikiem i pierwszym planem.
Wymaga plików w wojownik-film/paralaksa, OpenCV, numpy i imageio-ffmpeg.
"""
from pathlib import Path
import math, subprocess, tempfile, wave
import cv2, numpy as np, imageio_ffmpeg
ROOT=Path(__file__).resolve().parent.parent
assets=ROOT/'wojownik-film/paralaksa'; W,H,FPS,D=1280,720,24,10
bg=cv2.imread(str(assets/'tlo.jpg'),cv2.IMREAD_COLOR)
hero=cv2.imread(str(assets/'wojownik.png'),cv2.IMREAD_UNCHANGED)
orig=cv2.imread(str(ROOT/'docs/wojownik-ujecia/01.jpg'))
mask=np.zeros(orig.shape[:2],np.uint8)
# Wycinki kamiennych skał: osobny, bliższy pierwszy plan.
for poly in [[[0,480],[92,480],[170,760],[350,900],[0,900]],[[1600,310],[1515,320],[1440,770],[1260,900],[1600,900]]]:
 cv2.fillPoly(mask,[np.array(poly,np.int32)],255)
foreground=np.dstack([orig,cv2.GaussianBlur(mask,(7,7),1.2)])
rng=np.random.default_rng(7)
particles=[(rng.uniform(0,W),rng.uniform(70,H),rng.uniform(.7,2.2),rng.uniform(0,7),rng.uniform(3,12)) for _ in range(55)]
def transform(im,scale,cx,cy):
 m=np.float32([[scale,0,W/2-scale*cx],[0,scale,H/2-scale*cy]])
 return cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def over(base,fg):
 a=fg[:,:,3:4].astype(np.float32)/255
 return (fg[:,:,:3]*a+base*(1-a)).astype(np.uint8)
def frame(t):
 u=t/D;e=u*u*(3-2*u)
 # Szeroki, powolny lot kamery; postać i kamienie przesuwają się niezależnie od tła.
 s=.83+.075*e; cx=760+65*e+4*math.sin(t*.5);cy=480-24*e+2*math.sin(t*.4)
 out=transform(bg,s,cx,cy)
 h=transform(hero,s*(1+.045*e),cx+18*e,cy+8*e)
 out=over(out,h)
 front=transform(foreground,s*(1.055+.035*e),cx+50*e,cy-4*e)
 out=over(out,front)
 # warstwa półprzezroczystej niskiej mgły i pyłu
 fog=np.zeros_like(out); cv2.ellipse(fog,(int(520+65*math.sin(t*.3)),650),(590,95),0,0,360,(52,58,61),-1)
 fog=cv2.GaussianBlur(fog,(0,0),48);out=cv2.addWeighted(out,1,fog,.18,0)
 overlay=out.copy()
 for x,y,r,phase,speed in particles:
  px=int((x+math.sin(t*.45+phase)*14+t*speed*.5)%W);py=int((y-t*speed)%H)
  intensity=int(90+60*(.5+.5*math.sin(t+phase)))
  cv2.circle(overlay,(px,py),max(1,int(r)),(intensity,intensity,intensity),-1,cv2.LINE_AA)
 out=cv2.addWeighted(overlay,.34,out,.66,0)
 fade=max(0,min(1,t/.6,(D-t)/.8));return (out*fade).astype('uint8')
sr=44100;t=np.arange(sr*D)/sr;rng=np.random.default_rng(22)
noise=rng.normal(0,1,len(t));wind=np.convolve(noise,np.ones(800)/800,mode='same')
audio=(wind*(.30+.12*np.sin(2*np.pi*.11*t))+.025*np.sin(2*np.pi*55*t)+.014*np.sin(2*np.pi*82.4*t))*np.minimum(1,t/.8)*np.minimum(1,(D-t)/1)
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as d:
 d=Path(d);wav=d/'wind.wav';raw=d/'video.mp4'
 with wave.open(str(wav),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(FPS*D):p.stdin.write(frame(n/FPS).tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError('Video encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(wav),'-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(ROOT/'docs/wojownik-paralaksa.mp4')],check=True)
