#!/usr/bin/env python3
"""Próba paralaksy z dwóch osobnych teł i postaci z prawdziwą alfą."""
from pathlib import Path
import math,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
import imageio_ffmpeg
r=Path(__file__).resolve().parent.parent; assets=r/'docs/warstwy-wojownik'; W,H,FPS,D=1280,720,24,12
backgrounds=[Image.open(assets/f'tlo-{n}.jpg').convert('RGB') for n in ('brama','artefakt')]
hero=Image.open(assets/'wojownik-przezroczysty.png').convert('RGBA')
# Stała poza, bez udawania animacji chodu lub poruszania peleryną.
def frame(n):
 t=n/FPS; scene=int(t//6);u=(t%6)/6;e=u*u*(3-2*u)
 im=backgrounds[scene];zoom=1.045+.09*e;cw,ch=1600/zoom,900/zoom
 cx=800+(e-.5)*(65 if scene==0 else -65);cy=450-10*e
 x=max(0,min(1600-cw,cx-cw/2));y=max(0,min(900-ch,cy-ch/2))
 bg=im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((W,H),Image.Resampling.BILINEAR).convert('RGBA')
 ht=int((385 if scene==0 else 410)*(1+.055*e));wt=int(hero.width*ht/hero.height)
 fig=hero.resize((wt,ht),Image.Resampling.LANCZOS)
 px=int((520 if scene==0 else 255)+(-14 if scene==0 else 20)*e);py=int(665-ht+4*e)
 shadow=Image.new('RGBA',(W,H));d=ImageDraw.Draw(shadow)
 d.ellipse((px+35,654,px+wt*.61,677),fill=(3,5,7,120));shadow=shadow.filter(ImageFilter.GaussianBlur(14));bg=Image.alpha_composite(bg,shadow)
 bg.alpha_composite(fig,(px,py))
 fade=max(0,min(1,(t%6)/.45,(6-t%6)/.45))
 return ImageEnhance.Brightness(bg.convert('RGB')).enhance(.20+.80*fade)
ff=imageio_ffmpeg.get_ffmpeg_exe()
with tempfile.TemporaryDirectory() as td:
 raw=Path(td)/'v.mp4';p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)],stdin=subprocess.PIPE)
 for n in range(FPS*D):p.stdin.write(frame(n).tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError('encode failed')
 subprocess.run([ff,'-y','-loglevel','error','-i',str(raw),'-i',str(r/'docs/wojownik-10-ujec-film.mp4'),'-t',str(D),'-map','0:v','-map','1:a','-af','afade=t=out:st=11:d=1','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',str(r/'docs/wojownik-czyste-warstwy.mp4')],check=True)
