#!/usr/bin/env python3
"""Three 2-second stock intro parts, 150-second scene, boards, outro, all 1080p60."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/zoom-1080-czekanie';T=Path('/tmp/ll-zoom-1080-montaz');T.mkdir(exist_ok=True)
A=Path('/tmp/ll-intro-pixabay');ff=imageio_ffmpeg.get_ffmpeg_exe();W,H,FPS=1920,1080,60;F=R/'docs/oczy-w-swietle/czcionki';regular=str(F/'AtkinsonHyperlegible-Regular.ttf');bold=str(F/'AtkinsonHyperlegible-Bold.ttf')
def run(a):subprocess.run(a,check=True)
def panel(title,subtitle,path):
 im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((101,326,1819,756),radius=24,fill=(4,10,15,182));d.text((169,385),title,font=ImageFont.truetype(bold,96),fill=(241,245,244,255));d.text((173,560),subtitle,font=ImageFont.truetype(regular,50),fill=(200,219,222,255));im.save(path)
labels=[('Długa droga','Powolny ruch kamery'),('Cisza przed walką','Drobne ruchy postaci'),('Światło na niebie','Jeden nieprzerwany najazd')]
sources=[A/'01-87192.mp4',A/'02-22171.mp4',A/'03-67358-1080.mp4']
for i,(title,subtitle) in enumerate(labels):
 image=T/f'panel-{i}.png';panel(title,subtitle,image)
 filt='[0:v]scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1,fps=60,eq=saturation=0.15:brightness=-0.10:contrast=1.05[base];[base][1:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.35,fade=t=out:st=1.65:d=0.35,format=yuv420p[v]'
 run([ff,'-hide_banner','-loglevel','error','-y','-ss','1','-i',str(sources[i]),'-loop','1','-i',str(image),'-filter_complex',filt,'-map','[v]','-t','2','-an','-c:v','libx264','-preset','veryfast','-b:v','3200k','-maxrate','4200k','-bufsize','8400k','-pix_fmt','yuv420p',str(T/f'intro-{i}.mp4')])
# Move an existing still photograph smoothly; it remains an animated still, not stock footage.
im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle((430,370,1490,700),radius=24,fill=(4,10,15,185))
for text,y,f in [('Koniec',410,ImageFont.truetype(bold,104)),('Dziękujemy za oglądanie',570,ImageFont.truetype(regular,52))]:
 box=d.textbbox((0,0),text,font=f);d.text(((W-(box[2]-box[0]))/2,y),text,font=f,fill=(232,242,242,255))
im.save(T/'outro-text.png')
filt="[0:v]scale=2385:1342:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080:x='140+50*n/360':y='95+20*n/360',setsar=1,fps=60,eq=brightness=-0.22:saturation=0.4[base];[base][1:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.5,fade=t=out:st=5.4:d=0.6,format=yuv420p[v]"
run([ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','60','-i','/tmp/dym-pixabay-goranmx.jpg','-loop','1','-i',str(T/'outro-text.png'),'-filter_complex',filt,'-map','[v]','-t','6','-an','-c:v','libx264','-preset','veryfast','-b:v','3200k','-maxrate','4200k','-bufsize','8400k','-pix_fmt','yuv420p',str(T/'outro.mp4')])
for i in range(1,3):
 run([ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','60','-i',str(O/'plansze'/f'{i:02}.png'),'-t','9','-vf','format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-b:v','3200k','-maxrate','4200k','-bufsize','8400k',str(T/f'card-{i:02}.mp4')])
files=[T/f'intro-{i}.mp4' for i in range(3)]+[O/'filmy/najazd-150s-1080p60.mp4']+[T/f'card-{i:02}.mp4' for i in range(1,3)]+[T/'outro.mp4'];(T/'concat.txt').write_text(''.join("file '"+str(p)+"'\n" for p in files))
run([ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(T/'concat.txt'),'-i','/tmp/pixabay-akhet-176525.mp3','-filter_complex','[1:a]atrim=0:180,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=2,afade=t=out:st=176:d=4[music]','-t','180','-map','0:v:0','-map','[music]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(O/'film-1080p-60fps.mp4')])
print('Zapisano film',flush=True)
