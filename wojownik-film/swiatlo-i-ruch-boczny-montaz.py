#!/usr/bin/env python3
"""Animated title sequences made from a still Pixabay photo; compose the complete film."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
import math, subprocess
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent; O=R/'docs/swiatlo-i-ruch-boczny'; tmp=Path('/tmp/ll-swiatlo-boczne-montaz');tmp.mkdir(exist_ok=True)
ff=imageio_ffmpeg.get_ffmpeg_exe(); W,H,FPS=854,480,30
f_regular='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f_bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
smoke=Image.open('/tmp/dym-pixabay-goranmx.jpg').convert('RGB')
intro_art=ImageEnhance.Brightness(ImageOps.fit(Image.open(R/'docs/kaplica-kuznia-most/zrodla/04-tlo.png').convert('RGB'),(1040,584),method=Image.Resampling.LANCZOS)).enhance(.56)
# This is an animated composition of a still photograph, not stock video.
smoke=ImageEnhance.Brightness(ImageOps.fit(smoke,(1060,596),method=Image.Resampling.LANCZOS)).enhance(.32)
def clamp(x): return max(0,min(1,x))
def tracked(draw,text,font,spacing,cy,fill):
 widths=[draw.textlength(c,font=font) for c in text];total=sum(widths)+spacing*(len(text)-1);x=(W-total)/2
 for c,w in zip(text,widths):draw.text((x,cy),c,font=font,fill=fill);x+=w+spacing

def cardframe(name,t):
 intro=name=='intro'; p=t/4
 if intro:
  fade=clamp(t/.55)*clamp((4-t)/.55);reveal=clamp((t-.18)/1.1);reveal=1-(1-reveal)**3
  x=int(102-30*p);y=int(52+9*p);out=intro_art.crop((x,y,x+W,y+H)).convert('RGBA')
  shade=Image.new('RGBA',(W,H),(4,9,14,115));sd=ImageDraw.Draw(shade);sd.rectangle((0,0,465,H),fill=(4,9,14,185));out=Image.alpha_composite(out,shade)
  overlay=Image.new('RGBA',(W,H));d=ImageDraw.Draw(overlay);alpha=int(240*fade*reveal);muted=(151,196,202,int(220*fade*reveal));white=(230,239,238,alpha)
  d.text((56,99),'L U I Z A  /  L E N A',font=ImageFont.truetype(f_regular,12),fill=muted)
  d.text((53,155+round(14*(1-reveal))),'ZA',font=ImageFont.truetype(f_bold,55),fill=white)
  d.text((53,218+round(14*(1-reveal))),'BRAMĄ',font=ImageFont.truetype(f_bold,48),fill=white)
  d.text((57,299),'O P O W I E Ś Ć   0 2',font=ImageFont.truetype(f_regular,12),fill=muted)
  d.line((57,286,57+int(220*reveal),286),fill=(128,192,201,int(210*fade)),width=2)
  d.line((465,105,465,105+int(270*reveal)),fill=(132,188,194,int(185*fade)),width=1)
  out=Image.alpha_composite(out,overlay).convert('RGB')
  if fade<1:out=Image.blend(Image.new('RGB',(W,H),(2,6,9)),out,fade)
  return out
 # Slow change in scale and position of the photograph.
 zoom=1.0+.055*p if intro else 1.055-.04*p
 w=int(1060*zoom);h=int(596*zoom);bg=smoke.resize((w,h),Image.Resampling.BILINEAR)
 x=int((w-W)/2+(p-.5)*30*(1 if intro else -1));y=int((h-H)/2+(p-.5)*12)
 out=bg.crop((x,y,x+W,y+H)).convert('RGBA')
 dim=Image.new('RGBA',(W,H),(2,7,11,90));out=Image.alpha_composite(out,dim)
 fade=clamp(t/.7)*clamp((4-t)/.6);reveal=clamp((t-.22)/.9);reveal=1-(1-reveal)**3
 text=Image.new('RGBA',(W,H));d=ImageDraw.Draw(text);alpha=int(240*reveal*fade);cold=(215,231,233,alpha);muted=(132,170,179,int(205*reveal*fade))
 if intro:
  tracked(d,'L U I Z A   /   L E N A',ImageFont.truetype(f_regular,12),.4,130-6*(1-reveal),muted)
  tracked(d,'BRAMA',ImageFont.truetype(f_bold,48),5,171+14*(1-reveal),cold)
  tracked(d,'WSPOMNIEŃ',ImageFont.truetype(f_bold,34),4,230+12*(1-reveal),cold)
  tracked(d,'O P O W I E Ś Ć   W   C I E N I U',ImageFont.truetype(f_regular,12),.2,305,muted)
 else:
  tracked(d,'KONIEC',ImageFont.truetype(f_bold,43),6,185-12*(1-reveal),cold)
  tracked(d,'D Z I Ę K U J E M Y   Z A   O G L Ą D A N I E',ImageFont.truetype(f_regular,12),.3,260,muted)
  tracked(d,'L U I Z A   /   L E N A',ImageFont.truetype(f_regular,11),.6,335,muted)
 length=round(130*reveal);d.line((W/2-length,290 if intro else 247,W/2+length,290 if intro else 247),fill=(119,178,184,int(180*fade)),width=1)
 out=Image.alpha_composite(out,text).convert('RGB')
 if fade<1:out=Image.blend(Image.new('RGB',(W,H),(2,6,9)),out,fade)
 return out

def run(cmd):subprocess.run(cmd,check=True)
for name in ('intro','outro'):
 p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',str(tmp/f'{name}.mp4')],stdin=subprocess.PIPE)
 try:
  for i in range(FPS*4):p.stdin.write(cardframe(name,i/FPS).tobytes())
  p.stdin.close();code=p.wait()
  if code:raise RuntimeError('Title render failed')
 except BaseException:p.kill();p.wait();raise
for i in range(1,7):
 run([ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(O/'plansze'/f'{i:02}.png'),'-t','10','-vf','format=yuv420p','-an','-c:v','libx264','-preset','fast','-crf','20',str(tmp/f'card-{i:02}.mp4')])
files=[tmp/'intro.mp4']+[O/'filmy'/f'{i:02}.mp4' for i in range(1,11)]+[tmp/f'card-{i:02}.mp4' for i in range(1,7)]+[tmp/'outro.mp4']
(tmp/'concat.txt').write_text(''.join("file '"+str(p)+"'\n" for p in files))
run([ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(tmp/'concat.txt'),'-i','/tmp/dark-fantasy-248213.mp3','-filter_complex','[1:a]asplit=2[a][b];[a]atrim=0:106.5,asetpts=PTS-STARTPTS[a0];[b]atrim=0:106.5,asetpts=PTS-STARTPTS[b0];[a0][b0]acrossfade=d=3,volume=0.55,afade=t=in:st=0:d=2,afade=t=out:st=133:d=4[music]','-t','137','-map','0:v:0','-map','[music]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(O/'film-swiatlo-ruch-boczny.mp4')])
print('Zapisano film')
