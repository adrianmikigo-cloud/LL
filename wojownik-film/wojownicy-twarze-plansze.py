#!/usr/bin/env python3
"""End cards document the actual order, layers and limitations."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/wojownicy-twarze';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
base=R/'docs/wojownicy-nowa-wyprawa/warstwy';F='/usr/share/fonts/truetype/dejavu/'
def font(n,b=False):return ImageFont.truetype(F+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
wide=lambda scene,file:base/scene/file
face=lambda name:O/'warstwy'/f'{name}.png'
scenes=[
 ('01–02 · NAJAZD I PRZEJAZD',[wide('karawanseraj','01-tlo.png'),wide('karawanseraj','02-postacie-02.png'),wide('karawanseraj','02-postacie-01.png'),wide('karawanseraj','03-przod.png')],[('01 · NAJAZD','Szerokie ujęcie karawanseraju rozpoczyna się powolnym przybliżeniem.'),('02 · BOKIEM','W tym samym miejscu kamera jedzie w bok bez zoomu.'),('WARSTWY','Osobne tło, statyczne postacie i kamienny pierwszy plan.')]),
 ('03–04 · SPOJRZENIA',[wide('karawanseraj','01-tlo.png'),face('wojownik-01'),face('straznik-01'),wide('karawanseraj','03-przod.png')],[('03 · WOJOWNIK','Zbliżenie na twarz wojownika, łagodny najazd i osobno przesuwane tło.'),('04 · STRAŻNIK','Odpowiadające spojrzenie na hełm strażnika, skierowane w drugą stronę.'),('ILUSTRACJE','Twarze i hełmy są nieruchomymi rysunkami, bez animacji mimiki.')]),
 ('05–06 · PRZESTRZEŃ',[wide('sniezny-klasztor','01-tlo.png'),wide('sniezny-klasztor','03-przod.png'),wide('skalna-brama','01-tlo.png'),wide('skalna-brama','03-przod.png')],[('05 · KLASZTOR','Powolny przejazd boczny bez zoomu przez śnieżną przestrzeń.'),('06 · BRAMA','Powolny najazd i lekki ruch boczny w skalnym przejściu.'),('EFEKT','Drobny animowany śnieg występuje jedynie przy klasztorze.')]),
 ('07–08 · BLIŻEJ TWARZY',[wide('akwedukt','01-tlo.png'),face('wojownik-02'),face('straznik-02'),wide('akwedukt','03-przod.png')],[('07 · WOJOWNIK','Ciaśniejszy portret wojownika w akwedukcie, z powolnym zbliżeniem.'),('08 · STRAŻNIK','Kontrujęcie na hełm strażnika w tym samym otoczeniu.'),('GŁĘBIA','Portret i architektura poruszają się oddzielnie. Postacie są statyczne.')]),
 ('09–10 · W GŁĄB KORYTARZA',[wide('akwedukt','01-tlo.png'),wide('akwedukt','02-postacie-09.png'),wide('akwedukt','02-postacie-10.png'),wide('akwedukt','03-przod.png')],[('09 · BOKIEM','Kamera wraca do szerokiego ujęcia i przejeżdża w bok bez zoomu.'),('10 · NAJAZD','Długi piętnastosekundowy najazd w głąb akweduktu.'),('OGRANICZENIA','Ilustracje i ich cienie są płaskimi warstwami; to nie pełna scena 3D.')])]
def wrap(d,text,f,width):
 lines=[];line=''
 for word in text.split():
  new=(line+' '+word).strip()
  if line and d.textlength(new,font=f)>width:lines.append(line);line=word
  else:line=new
 if line:lines.append(line)
 return lines
def tile(out,im,label,x,y):
 w,h=195,110;checker=Image.new('RGB',(w,h));d=ImageDraw.Draw(checker)
 for yy in range(0,h,14):
  for xx in range(0,w,14):
   q=48 if (xx//14+yy//14)%2 else 73;d.rectangle((xx,yy,xx+13,yy+13),fill=(q,q+5,q+8))
 im=im.convert('RGBA').resize((w,h),Image.Resampling.LANCZOS);checker.paste(im,(0,0),im);out.paste(checker,(x,y));d=ImageDraw.Draw(out);d.rectangle((x,y,x+w,y+h),outline=(93,124,135));d.text((x,y+h+5),label,font=font(14,True),fill=white)
for n,(title,paths,sections) in enumerate(scenes,1):
 out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out)
 d.text((18,12),'KOLEJNOŚĆ UJĘĆ I WARSTWY',font=font(14,True),fill=blue);d.text((18,35),title,font=font(22,True),fill=white);d.text((798,18),f'{n}/6',font=font(14),fill=blue)
 for i,path in enumerate(paths):tile(out,Image.open(path),f'Warstwa {i+1}',18+(i%2)*204,83+(i//2)*153)
 d.line((425,82,425,421),fill=(61,89,101));y=80
 for head,body in sections:
  d.text((444,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(17),385):d.text((444,y),line,font=font(17),fill=muted);y+=23
  y+=9
 d.text((18,448),'Motion comic 2.5D • portrety są statyczne • w scenach tylko drobny śnieg',font=font(12),fill=dim)
 assert y<430,(n,y)
 out.save(P/f'{n:02}.png',optimize=True)
out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out);d.text((18,12),'SZCZEGÓŁY TECHNICZNE',font=font(14,True),fill=blue);d.text((18,35),'JAK ZBUDOWANO FILM',font=font(25,True),fill=white);d.text((798,18),'6/6',font=font(14),fill=blue)
cols=[(18,[('FORMAT','10 ujęć; 854 × 480 px, 30 kl./s. Intro, plansze i outro.'),('MONTAŻ','Najpierw najazd i przejazd boczny. Następnie szerokie ujęcia przeplatają się z portretami.'),('ZBLIŻENIA','Nowe statyczne ilustracje twarzy i hełmu wycięto na osobne warstwy.')]),(445,[('ŚWIATŁO','Po złożeniu całą klatkę objęto wspólną chłodną korekcją i gradientem jasności.'),('RÓŻNE PLANY','Tło i portret przesuwają się w różnym tempie. Śnieg występuje tylko w ujęciu 05.'),('OGRANICZENIA','Brak animacji oczu, mimiki i kończyn. Efekt głębi jest dwuwymiarową paralaksą.')])]
for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(17),388):d.text((x,y),line,font=font(17),fill=muted);y+=23
  y+=12
 assert y<430,(x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka: ArizonaGuide / Pixabay • źródła i szczegóły w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
