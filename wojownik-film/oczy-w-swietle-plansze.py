#!/usr/bin/env python3
"""End cards document the actual order, layers and limitations."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/oczy-w-swietle';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
base=R/'docs/wojownicy-nowa-wyprawa/warstwy';F=str(O/'czcionki')+'/'
def font(n,b=False):return ImageFont.truetype(F+('AtkinsonHyperlegible-Bold.ttf' if b else 'AtkinsonHyperlegible-Regular.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
wide=lambda scene,file:base/scene/file
face=lambda name:R/'docs/wojownicy-oczy/warstwy'/f'{name}.png'
scenes=[
 ('01–02 · NAJAZD NA WOJOWNIKA',[wide('karawanseraj','01-tlo.png'),wide('karawanseraj','02-postacie-02.png'),wide('karawanseraj','03-przod.png'),face('wojownik-polpostac')],[('01 · SZEROKO','Powolny najazd w karawanseraju, na osobnych planach.'),('02 · POSTAĆ','Kamera przybliża wojownika, kierując się w górę ku jego twarzy.'),('ŚWIATŁO','Wspólna stała korekcja koloru dla całego kadru, bez gradientu na postaci.')]),
 ('03–04 · OCZY I HEŁM',[face('oczy-wojownik'),face('wojownik-polpostac'),wide('karawanseraj','01-tlo.png'),face('straznik-polpostac')],[('03 · OCZY','Zbliżenie oczu wojownika z delikatnym refleksem; to pojedyncza ilustracja.'),('04 · STRAŻNIK','Najazd na postać strażnika kieruje kadr ku głowie i wizjerowi.'),('EFEKT','Lekka mgła przy dolnej krawędzi; bez animowania mimiki.')]),
 ('05–06 · SPOJRZENIE I ŚNIEG',[face('oczy-straznik'),face('straznik-polpostac'),wide('sniezny-klasztor','01-tlo.png'),wide('sniezny-klasztor','03-przod.png')],[('05 · WIZJER','Detal hełmu, powolne zbliżenie i łagodny czerwony puls.'),('06 · SZEROKO','Boczny przejazd bez zoomu przy klasztorze i bardzo drobny śnieg.'),('WARSTWY','W scenie klasztoru tło, postacie i przód poruszają się oddzielnie.')]),
 ('07–08 · TWARZ I POSTAĆ',[wide('akwedukt','01-tlo.png'),R/'docs/wojownicy-twarze/warstwy/wojownik-01.png',face('straznik-polpostac'),wide('akwedukt','03-przod.png')],[('07 · TWARZ','Kamera powoli zbliża się w stronę twarzy wojownika.'),('08 · STRAŻNIK','Najazd z postaci w górę, ku hełmowi. Drobne przygaszone iskry.'),('GŁĘBIA','Portret i architektura to oddzielne, nieruchome ilustracje.')]),
 ('09–10 · OSTATNIA DROGA',[wide('akwedukt','01-tlo.png'),wide('akwedukt','02-postacie-09.png'),wide('akwedukt','02-postacie-10.png'),wide('akwedukt','03-przod.png')],[('09 · PRZEJAZD','Szeroki przejazd boczny bez zoomu, z różną prędkością warstw.'),('10 · NAJAZD','Dwunastosekundowy najazd w głąb akweduktu, na zakończenie historii.'),('OGRANICZENIA','Postacie i ich cienie to płaskie ilustracje, nie pełne modele 3D.')])]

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
 for i,path in enumerate(paths):tile(out,Image.open(path),['Tło / detal','Postać / detal','Plan / tło','Osobny plan'][i],18+(i%2)*204,83+(i//2)*153)
 d.line((425,82,425,421),fill=(61,89,101));y=80
 for head,body in sections:
  d.text((444,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(19),385):d.text((444,y),line,font=font(19),fill=muted);y+=25
  y+=9
 d.text((18,448),'Motion comic 2.5D • postacie statyczne • korekcja światła w 2D',font=font(12),fill=dim)
 assert y<430,(n,y)
 out.save(P/f'{n:02}.png',optimize=True)
out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out);d.text((18,12),'SZCZEGÓŁY TECHNICZNE',font=font(14,True),fill=blue);d.text((18,35),'JAK ZBUDOWANO FILM',font=font(25,True),fill=white);d.text((798,18),'6/6',font=font(14),fill=blue)
cols=[(18,[('FORMAT','Film trwa 3 minuty: 10 ujęć, intro z 3 klipów, sześć plansz i outro.'),('KAMERA','Zbliżenia postaci kierują się w stronę głowy i oczu. Dwa szerokie kadry jadą w bok bez zoomu.'),('POSTACIE','Osobne płaskie wycięcia. Oczy i mimika pozostają nieruchome.')]),(445,[('ŚWIATŁO','Jednolita korekcja RGB całej klatki, bez gradientu przechodzącego przez postać.'),('EFEKTY','Bardzo subtelne: refleks, pył, mgła, śnieg, iskry oraz puls wizjera.'),('NAPISY','Czytelna czcionka Atkinson Hyperlegible, na początku, końcu i wszystkich planszach.')])]

for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(19),388):d.text((x,y),line,font=font(19),fill=muted);y+=25
  y+=12
 assert y<430,(x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka: ArizonaGuide / Pixabay • źródła i szczegóły w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
