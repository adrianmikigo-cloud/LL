#!/usr/bin/env python3
"""Assemble three independently credited Pixabay clips and a 180-second film."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance
import subprocess,math
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent;O=R/'docs/plynniejsze-miecze';T=Path('/tmp/ll-plynniejsze-miecze-montaz');T.mkdir(exist_ok=True)
assets=Path('/tmp/ll-intro-pixabay');ff=imageio_ffmpeg.get_ffmpeg_exe();W,H,FPS=854,480,30
regular=str(R/'docs/oczy-w-swietle/czcionki/AtkinsonHyperlegible-Regular.ttf');bold=str(R/'docs/oczy-w-swietle/czcionki/AtkinsonHyperlegible-Bold.ttf')
def run(a):subprocess.run(a,check=True)
def transparent_title(title,subtitle,path):
 im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
 d.rounded_rectangle((45,145,809,336),radius=12,fill=(4,10,15,180))
 d.text((75,171),title,font=ImageFont.truetype(bold,43),fill=(241,245,244,255))
 d.text((77,249),subtitle,font=ImageFont.truetype(regular,22),fill=(200,219,222,255))
 im.save(path)
labels=[('W ciszy','Dwie postacie naprzeciw siebie'),('Dobycie miecza','Próba klatek pośrednich'),('Pomiędzy klatkami','Próba płynniejszego ruchu')]
# Extract the 20fps webp derivative to numbered frames because FFmpeg's WebP
# animation support varies between builds. It remains the same moving stock footage.
fog=Image.open(assets/'02-247797.webp');folder=T/'fog';folder.mkdir(exist_ok=True)
for i in range(80):fog.seek(i);fog.convert('RGB').save(folder/f'{i:03}.png')
for i,(title,subtitle) in enumerate(labels):
 panel=T/f'intro-text-{i}.png';transparent_title(title,subtitle,panel)
 if i==0:source=['-ss','3','-i',str(assets/'01-87192.mp4')]
 elif i==1:source=['-framerate','20','-i',str(folder/'%03d.png')]
 else:source=['-ss','3','-i',str(assets/'03-67358.mp4')]
 filt='[0:v]scale=854:480:force_original_aspect_ratio=increase,crop=854:480,setsar=1,fps=30,eq=saturation=0.15:brightness=-0.10:contrast=1.05[base];[base][1:v]overlay=0:0:format=auto,fade=t=in:st=0:d=0.35,fade=t=out:st=3.65:d=0.35,format=yuv420p[v]'
 run([ff,'-hide_banner','-loglevel','error','-y',*source,'-loop','1','-i',str(panel),'-filter_complex',filt,'-map','[v]','-t','4','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',str(T/f'intro-{i}.mp4')])
# Outro is a moving composition of one still image, not stock footage.
smoke=Image.open('/tmp/dym-pixabay-goranmx.jpg').convert('RGB');smoke=ImageEnhance.Brightness(ImageOps.fit(smoke,(1030,580),method=Image.Resampling.LANCZOS)).enhance(.30)
p=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',str(T/'outro.mp4')],stdin=subprocess.PIPE)
try:
 for n in range(6*FPS):
  t=n/FPS;u=t/6;x=int(60+26*u);y=int(42+9*u);im=smoke.crop((x,y,x+W,y+H)).convert('RGBA');shade=Image.new('RGBA',(W,H),(2,7,11,90));im=Image.alpha_composite(im,shade)
  layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer);d.rounded_rectangle((190,165,664,312),radius=12,fill=(4,10,15,180))
  for text,y,font in [('Koniec',183,ImageFont.truetype(bold,46)),('Dziękujemy za oglądanie',254,ImageFont.truetype(regular,23))]:
   bbox=d.textbbox((0,0),text,font=font);d.text(((W-(bbox[2]-bbox[0]))/2,y),text,font=font,fill=(230,241,241,255))
  im=Image.alpha_composite(im,layer).convert('RGB');fade=max(0,min(1,t/.5,(6-t)/.6));im=Image.blend(Image.new('RGB',(W,H),(2,6,9)),im,fade);p.stdin.write(im.tobytes())
 p.stdin.close();code=p.wait()
 if code:raise RuntimeError('Outro render failed')
except BaseException:p.kill();p.wait();raise
for i in range(1,7):
 run([ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(O/'plansze'/f'{i:02}.png'),'-t','10','-vf','format=yuv420p','-an','-c:v','libx264','-preset','fast','-crf','20',str(T/f'card-{i:02}.mp4')])
files=[T/f'intro-{i}.mp4' for i in range(3)]+[O/'filmy'/f'{i:02}.mp4' for i in range(1,11)]+[T/f'card-{i:02}.mp4' for i in range(1,7)]+[T/'outro.mp4']
(T/'concat.txt').write_text(''.join("file '"+str(p)+"'\n" for p in files))
run([ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(T/'concat.txt'),'-i','/tmp/pixabay-akhet-176525.mp3','-filter_complex','[1:a]atrim=0:180,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:st=0:d=2,afade=t=out:st=176:d=4[music]','-t','180','-map','0:v:0','-map','[music]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(O/'film-interpolacja.mp4')])
print('Zapisano film')
