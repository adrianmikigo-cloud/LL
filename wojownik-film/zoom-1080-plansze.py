#!/usr/bin/env python3
"""Readable 1080p boards: camera, layers, motion interpolation and sky light."""
from pathlib import Path
import subprocess,io
import imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont,ImageOps
R=Path(__file__).resolve().parent.parent;O=R/'docs/zoom-1080-czekanie';P=O/'plansze';P.mkdir(parents=True,exist_ok=True);F=R/'docs/oczy-w-swietle/czcionki'
def font(n,b=False):return ImageFont.truetype(str(F/('AtkinsonHyperlegible-Bold.ttf' if b else 'AtkinsonHyperlegible-Regular.ttf')),n)
blue=(145,215,227);white=(235,245,244);muted=(206,222,224);dim=(157,181,186)
def wrap(d,text,f,width):
 lines=[];line=''
 for word in text.split():
  new=(line+' '+word).strip()
  if line and d.textlength(new,font=f)>width:lines.append(line);line=word
  else:line=new
 if line:lines.append(line)
 return lines
def tile(out,im,label,x,y):
 w,h=438,248;base=Image.new('RGB',(w,h));d=ImageDraw.Draw(base)
 for yy in range(0,h,32):
  for xx in range(0,w,32):
   q=48 if (xx//32+yy//32)%2 else 73;d.rectangle((xx,yy,xx+31,yy+31),fill=(q,q+5,q+8))
 im=im.convert('RGBA');im.thumbnail((w,h),Image.Resampling.LANCZOS);xoff=(w-im.width)//2;yoff=(h-im.height)//2;base.paste(im,(xoff,yoff),im);out.paste(base,(x,y));d=ImageDraw.Draw(out);d.rectangle((x,y,x+w,y+h),outline=(110,145,155),width=2);d.text((x,y+h+10),label,font=font(33,True),fill=white)
def frame(t):
 raw=subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-ss',str(t),'-i',str(O/'filmy/najazd-150s-1080p60.mp4'),'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
 return Image.open(io.BytesIO(raw)).convert('RGB')
start,end=frame(0),frame(149)
scenes=[
 ('DŁUGI NAJAZD W 1080p',[start,end,Image.open(O/'warstwy/01-przedni-plan.png'),Image.open(O/'warstwy/02-dalszy-plan.png')],['Początek','Koniec','Przedni plan','Dalszy plan'],[('KAMERA','Jedno nieprzerwane ujęcie trwa 150 sekund. Początek jest szeroki; kamera dociera do bramy.'),('WARSTWY','Przód przesuwa się szybciej. Postacie są osadzone na drugim planie i poruszają się razem z nim.'),('JAKOŚĆ','Film 1920 × 1080, 60 kl./s. Tła powiększono ze starszych ilustracji.')]),
 ('CZEKANIE I ŚWIATŁO',[Image.open(O/'warstwy/03-wojownik-kadr-01.png'),Image.open(O/'warstwy/04-straznik-kadr-01.png'),Image.open(O/'warstwy/05-maska-nieba.png'),end],['Wojownik','Strażnik','Maska nieba','Koniec najazdu'],[('POSTACIE','Wygenerowane pozy i klatki pośrednie tworzą subtelne ruchy czekania. Peleryny swobodnie zwisają.'),('NIEBO','Co pewien czas niebo łagodnie się rozjaśnia, dopóki znajduje się w kadrze.'),('OGRANICZENIA','To animacja 2.5D i interpolacja obrazów; mogą pojawić się drobne deformacje krawędzi.')])]
for n,(title,images,labels,sections) in enumerate(scenes,1):
 out=Image.new('RGB',(1920,1080),(12,21,29));d=ImageDraw.Draw(out);d.text((40,28),'TEST DŁUGIEGO NAJAZDU',font=font(34,True),fill=blue);d.text((40,78),title,font=font(58,True),fill=white);d.text((1785,36),f'{n}/2',font=font(34),fill=blue)
 for i,(im,label) in enumerate(zip(images,labels)):tile(out,im,label,40+i%2*458,187+i//2*344)
 d.line((956,185,956,950),fill=(61,89,101),width=2);y=180
 for head,body in sections:
  d.text((998,y),head,font=font(36,True),fill=blue);y+=54
  for line in wrap(d,body,font(43),866):d.text((998,y),line,font=font(43),fill=muted);y+=57
  y+=22
 assert y<965,(n,y)
 d.text((40,1006),'Ruch na oddzielnych warstwach • łagodne światło tylko na niebie • 1080p / 60 kl./s',font=font(29),fill=dim)
 out.save(P/f'{n:02}.png',optimize=True)
