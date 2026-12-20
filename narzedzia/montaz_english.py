#!/usr/bin/env python3
"""Montaz roboczy 2.5D z lokalnymi ujęciami i angielską narracją.
Wymaga: Python 3, Pillow, imageio-ffmpeg oraz plikow lektora w film-final/.
Materiały z Pixabay nie są zawarte w tej wersji.
"""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageFilter
import subprocess, imageio_ffmpeg

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'film-final'; OUT.mkdir(exist_ok=True)
W,H=1280,720
bg=ImageOps.fit(Image.open(ROOT/'kadr-latarnia.png').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS).convert('RGBA')
bg=bg.filter(ImageFilter.GaussianBlur(1.2))
font_dir=Path('/usr/share/fonts/truetype/dejavu')
serif=ImageFont.truetype(str(font_dir/'DejaVuSerif.ttf'),63)
small=ImageFont.truetype(str(font_dir/'DejaVuSans.ttf'),23)
tiny=ImageFont.truetype(str(font_dir/'DejaVuSans.ttf'),16)

def centered(draw,y,text,font,fill):
    box=draw.textbbox((0,0),text,font=font)
    draw.text(((W-(box[2]-box[0]))/2,y),text,font=font,fill=fill,stroke_width=0)

def card(outro=False):
    im=bg.copy(); im.alpha_composite(Image.new('RGBA',(W,H),(1,14,23,195)))
    d=ImageDraw.Draw(im)
    d.line((510,200,770,200),fill=(232,194,130,210),width=2)
    if not outro:
        centered(d,235,'ECHOES OF THE ABYSS',serif,(245,245,226,255))
        centered(d,335,'THE TIDAL BEACON',small,(235,198,141,255))
        centered(d,435,'A 2.5D PARALLAX STORY',tiny,(170,207,202,255))
    else:
        centered(d,235,'THE LIGHT RETURNS',serif,(245,245,226,255))
        centered(d,345,'BUT THE OCEAN HOLDS MORE SECRETS',small,(235,198,141,255))
        centered(d,435,'TO BE CONTINUED',tiny,(170,207,202,255))
    d.line((510,500,770,500),fill=(232,194,130,170),width=2)
    return im.convert('RGB')

intro=OUT/'intro-tymczasowe.png'; outro=OUT/'outro-tymczasowe.png'
card().save(intro); card(True).save(outro)
shots=[
 ('proba-25d-ujecie-01/najazd-za-koralowiec-45s.mp4',4.0,24.0),
 ('proba-25d-ujecie-02/ujecie-02-plynny-luk-wyzsze-wznoszenie-24s.mp4',.8,15.5),
 ('proba-25d-ujecie-03/ujecie-03-odkrycie-24s.mp4',.8,15.5),
 ('proba-25d-ujecie-04/ujecie-04-pojawienie-mroku-24s.mp4',.8,15.5),
 ('proba-25d-ujecie-05/ujecie-05-naprawa-rdzenia-24s.mp4',.8,15.5),
 ('proba-25d-ujecie-06/ujecie-06-przebudzenie-latarni-24s.mp4',.8,15.5),
 ('proba-25d-ujecie-07/ujecie-07-zwyciestwo-24s.mp4',.8,15.5),
]
texts=[
 "Far below the ocean, a forgotten city slept beneath a dome of glass. At its heart, an ancient beacon was fading.",
 "Nera, Sol, and their small companion Oto crossed the silent bridge, searching for a way to restore its light.",
 "Inside the tower, Nera discovered a fractured mechanism. Within it pulsed the last spark of the city's forgotten power.",
 "But the dying light had awakened something else. From the darkness came Mrok, a shadow hungry for the beacon's final breath.",
 "As Nera held the shadow back, Sol repaired the broken core. Oto guided their hands through the gathering dark.",
 "Then the beacon awakened. Golden light swept through the glass dome, and the city began to breathe again.",
 "For one precious moment, the guardians celebrated. Yet deep beneath the restored light, an older mystery was waiting to be found.",
]
# Teksty powyżej są przeznaczone do napisów; transkrypcja nagrania 1 ma "Far beneath".
texts[0]=texts[0].replace('Far below','Far beneath')
voice_duration=[9.52,7.96,9.44,10.08,8.40,8.12,9.72]
intro_d=4.5;outro_d=5.0;trans=.65
segments=[intro_d]+[x[2] for x in shots]+[outro_d]
starts=[0.0]
for prev in segments[:-1]: starts.append(starts[-1]+prev-trans)
total=starts[-1]+outro_d
ff=imageio_ffmpeg.get_ffmpeg_exe()
cmd=[ff,'-y','-filter_complex_threads','1','-loop','1','-framerate','30','-t',str(intro_d),'-i',str(intro)]
for p,start,dur in shots: cmd+=['-ss',str(start),'-t',str(dur),'-i',str(ROOT/p)]
cmd+=['-loop','1','-framerate','30','-t',str(outro_d),'-i',str(outro)]
for n in range(1,8):cmd+=['-i',str(OUT/f'lektora-{n:02}.mp3')]
filters=[]
for i in range(9):
    filters.append(f'[{i}:v]fps=30,settb=AVTB,setpts=PTS-STARTPTS,format=yuv444p[v{i}]')
last='v0'
for i in range(1,9):
    filters.append(f'[{last}][v{i}]xfade=transition=fade:duration={trans}:offset={starts[i]:.3f}[x{i}]')
    last=f'x{i}'
filters.append(f'[{last}]fade=t=in:st=0:d=.8,fade=t=out:st={total-1:.3f}:d=1,format=yuv420p[vout]'.replace('d=.8','d=0.8'))
voice_starts=[]
for i in range(7):
    delay=round((starts[i+1]+1.3)*1000);voice_starts.append(delay/1000)
    filters.append(f'[{9+i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.9,adelay={delay}:all=1[a{i}]')
filters.append(''.join(f'[a{i}]' for i in range(7))+f'amix=inputs=7:duration=longest:normalize=0,apad=whole_dur={total:.3f},atrim=duration={total:.3f}[aout]')
cmd+=['-filter_complex',';'.join(filters),'-map','[vout]','-map','[aout]',
      '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
      '-c:a','aac','-b:a','160k','-movflags','+faststart','-loglevel','error',str(OUT/'echoes-of-the-abyss-work-in-progress.mp4')]
subprocess.run(cmd,check=True)

def timestamp(t):
    ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
with (OUT/'narration-en.srt').open('w',encoding='utf-8') as f:
    for i,(start,duration,text) in enumerate(zip(voice_starts,voice_duration,texts),1):
        f.write(f'{i}\n{timestamp(start)} --> {timestamp(start+duration)}\n{text}\n\n')
with (OUT/'narration-en.txt').open('w',encoding='utf-8') as f:
    f.write('ECHOES OF THE ABYSS — THE TIDAL BEACON\n\n'+'\n\n'.join(texts)+'\n')
print(f'Gotowe: {total:.2f} s')
