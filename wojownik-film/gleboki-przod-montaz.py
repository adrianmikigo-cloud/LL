#!/usr/bin/env python3
"""Title cards from a Pixabay photograph; compose ten rendered shots and six breakdown cards."""
from pathlib import Path
from PIL import Image,ImageOps,ImageEnhance,ImageDraw,ImageFont
import imageio_ffmpeg,subprocess
R=Path(__file__).resolve().parent.parent;O=R/'docs/gleboki-przod-zoom';ff=imageio_ffmpeg.get_ffmpeg_exe();tmp=Path('/tmp/ll-montaz-glebia');tmp.mkdir(exist_ok=True)
# Intro/outro use a still photo, not stock footage; subtle fade is applied in encoding.
im=Image.open(Path('/tmp/dym-pixabay-goranmx.jpg')).convert('RGB');im=ImageOps.fit(im,(854,480),method=Image.Resampling.LANCZOS);im=ImageEnhance.Brightness(im).enhance(.24)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for name,title,sub in [('intro','BRAMA WSPOMNIEŃ','OPOWIEŚĆ W CIENIU'),('outro','KONIEC','DZIĘKUJEMY ZA OGLĄDANIE')]:
 out=im.copy();d=ImageDraw.Draw(out);f=ImageFont.truetype(bold,37);g=ImageFont.truetype(font,16)
 d.text((427,201),title,font=f,fill=(225,229,229),anchor='mm',stroke_width=1,stroke_fill=(0,0,0));d.text((427,248),sub,font=g,fill=(165,183,188),anchor='mm');out.save(tmp/f'{name}.png')
 def run(args):subprocess.run(args,check=True)
 run([ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(tmp/f'{name}.png'),'-t','4','-vf','fade=t=in:st=0:d=0.7,fade=t=out:st=3.3:d=0.7,format=yuv420p','-an','-c:v','libx264','-preset','fast','-crf','20',str(tmp/f'{name}.mp4')])
for i in range(1,7):
 run([ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',str(O/'plansze'/f'{i:02}.png'),'-t','10','-vf','format=yuv420p','-an','-c:v','libx264','-preset','fast','-crf','20',str(tmp/f'card-{i:02}.mp4')])
files=[tmp/'intro.mp4']+[O/'filmy'/f'{i:02}.mp4' for i in range(1,11)]+[tmp/f'card-{i:02}.mp4' for i in range(1,7)]+[tmp/'outro.mp4']
(tmp/'concat.txt').write_text(''.join("file '"+str(p)+"'\n" for p in files))
run([ff,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(tmp/'concat.txt'),'-stream_loop','-1','-i','/tmp/muzyka-gothic-155650.mp3','-t','137','-map','0:v:0','-map','1:a:0','-c:v','copy','-af','volume=0.55,afade=t=in:st=0:d=2,afade=t=out:st=133:d=4','-c:a','aac','-b:a','160k','-movflags','+faststart',str(O/'film-gleboki-przod.mp4')])
print('Zapisano film')
