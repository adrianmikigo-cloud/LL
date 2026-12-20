#!/usr/bin/env python3
"""End cards document the actual order, layers and limitations."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/wojownicy-oczy';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
base=R/'docs/wojownicy-nowa-wyprawa/warstwy';F='/usr/share/fonts/truetype/dejavu/'
def font(n,b=False):return ImageFont.truetype(F+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
wide=lambda scene,file:base/scene/file
face=lambda name:O/'warstwy'/f'{name}.png'
scenes=[
 ('01–02 · PRZESTRZEŃ I POSTAĆ',[wide('karawanseraj','01-tlo.png'),wide('karawanseraj','02-postacie-02.png'),wide('karawanseraj','03-przod.png'),face('wojownik-polpostac')],[('01 · SZEROKO','Najazd w karawanseraju; subtelny poruszający się promień światła.'),('02 · PÓŁPOSTAĆ','Oddzielna ilustracja wojownika, zoom na tułów i lekko unoszący się pył.'),('WARSTWY','Postać i tło poruszają się osobno, ze wspólną korekcją koloru.')]),
 ('03–04 · WZROK I STRAŻNIK',[face('oczy-wojownik'),face('wojownik-polpostac'),wide('karawanseraj','01-tlo.png'),face('straznik-polpostac')],[('03 · OCZY','Statyczny detal oczu wojownika z powolnym przybliżeniem i przemykającym refleksem.'),('04 · ZBROJA','Osobna półpostać strażnika, zoom na sylwetkę i bardzo delikatna mgła.'),('UWAGA','Detal oczu jest pojedynczą płaską ilustracją, bez animacji źrenic.')]),
 ('05–06 · HEŁM I ŚNIEG',[face('oczy-straznik'),face('straznik-polpostac'),wide('sniezny-klasztor','01-tlo.png'),wide('sniezny-klasztor','03-przod.png')],[('05 · SPOJRZENIE','Detal wizjera z łagodnie pulsującym czerwonym światłem.'),('06 · SZEROKO','Przejazd boczny bez zoomu przy śnieżnym klasztorze; drobno padający śnieg.'),('WARSTWY','W ujęciu 06 są osobne tło, statyczne postacie i pierwszy plan.')]),
 ('07–08 · TWARZ I PANCERZ',[wide('akwedukt','01-tlo.png'),R/'docs/wojownicy-twarze/warstwy/wojownik-01.png',face('straznik-polpostac'),wide('akwedukt','03-przod.png')],[('07 · TWARZ','Powolny najazd na twarz wojownika; subtelna, zmienna winieta.'),('08 · POSTAĆ','Zbliżenie na pancerz strażnika i pojedyncze drobne, przygaszone iskry.'),('GŁĘBIA','Portret i architektura przesuwają się osobno; mimika pozostaje statyczna.')]),
 ('09–10 · POWRÓT DO DROGI',[wide('akwedukt','01-tlo.png'),wide('akwedukt','02-postacie-09.png'),wide('akwedukt','02-postacie-10.png'),wide('akwedukt','03-przod.png')],[('09 · PRZEJAZD','Szeroki boczny przejazd bez zoomu. Oddzielne plany mają różne prędkości.'),('10 · W GŁĄB','Długi, piętnastosekundowy najazd w kierunku końca korytarza.'),('OGRANICZENIA','Ilustracje i cienie są płaskimi warstwami; nie jest to pełna scena 3D.')])]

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
 d.text((18,448),'Motion comic 2.5D • statyczne ilustracje • efekty i ruch kamery w 2D',font=font(12),fill=dim)
 assert y<430,(n,y)
 out.save(P/f'{n:02}.png',optimize=True)
out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out);d.text((18,12),'SZCZEGÓŁY TECHNICZNE',font=font(14,True),fill=blue);d.text((18,35),'JAK ZBUDOWANO FILM',font=font(25,True),fill=white);d.text((798,18),'6/6',font=font(14),fill=blue)
cols=[(18,[('FORMAT','10 ujęć; 854 × 480 px, 30 kl./s. Intro, plansze i outro.'),('MONTAŻ','Szerokie sceny, półpostacie oraz detale oczu są przeplatane powolnymi najazdami.'),('POSTACIE','Półpostacie wycięto na osobne warstwy. Detale oczu to płaskie ilustracje.')]),(445,[('ŚWIATŁO','Wspólna chłodna korekcja i gradient. Wybrane ujęcia mają delikatne nakładki światła.'),('EFEKTY','Pył, refleks, mgła, puls wizjera, śnieg, winieta i drobne iskry. Efekty są animacją 2D.'),('OGRANICZENIA','Bez animacji oczu, mimiki i kończyn. Paralaksa nie jest pełnym modelem 3D.')])]

for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(17),388):d.text((x,y),line,font=font(17),fill=muted);y+=23
  y+=12
 assert y<430,(x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka: ArizonaGuide / Pixabay • źródła i szczegóły w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
