#!/usr/bin/env python3
"""Six end cards describing actual assets and camera movement."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/nowe-scenerie-naturalne';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
F='/usr/share/fonts/truetype/dejavu/'
def font(n,b=False):return ImageFont.truetype(F+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
scenes=[
 ('klasztor','KLASZTOR NAD MORZEM · 01–02',[('TŁO','Nowa ilustracja opustoszałego dziedzińca nad przepaścią, z pełnym podłożem pod warstwą przodu.'),('PIERWSZY PLAN','Osobny wycinek płytek, kamieni i fragmentu kolumny. Zieleń usunięta maską koloru.'),('POSTACIE','Wojownik z mieczem lub dłonią przy ramieniu; strażnik tyłem albo z mieczem na ramieniu.')]),
 ('obserwatorium','ŚNIEŻNE OBSERWATORIUM · 03–04',[('TŁO','Nowa zimowa sceneria z górami i kopułą obserwatorium. Śnieg na ziemi jest częścią ilustracji.'),('PRZÓD','Osobny filar, śnieżne podłoże i kamienie przesuwają się przed tłem.'),('EFEKT','Drobny śnieg spada wyłącznie w tych dwóch ujęciach; bez dodatkowych nakładek.')]),
 ('swiatynia-wody','ZATOPIONA ŚWIĄTYNIA · 05–06',[('TŁO','Nowe wnętrze z płytką wodą i łukami. Odbicia architektury są namalowane w tle.'),('PRZÓD','Z pierwotnej maski zachowano jedynie grupę skał w rogu: większe elementy zasłaniały postacie.'),('POSTACIE','Strażnik stoi lub klęczy. Postacie nie mają osobnych odbić w wodzie.')]),
 ('biblioteka','RUINY BIBLIOTEKI · 07–08',[('TŁO','Nowe wnętrze z regałami i prześwitem w dachu. Tło pod pierwszym planem pozostaje pełne.'),('PRZÓD','Wycięta podłoga, filar oraz korzenie poruszają się szybciej niż wnętrze.'),('POSTACIE','W obu kadrach użyto innych zestawów statycznych póz wojownika i strażnika.')]),
 ('wawoz','WĄWÓZ I MOST · 09–10',[('TŁO','Nowa droga prowadzi przez wąwóz ku twierdzy. Osobny przód zawiera kamienie i małą kolumnę.'),('DŁUGI NAJAZD','Ujęcie 10 trwa 15 sekund; skala tła 0,83 → 2,40, pierwszego planu 0,83 → 3,10.'),('OGRANICZENIE','To płaskie obrazy, nie przestrzenna rekonstrukcja mostu.')])]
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
for n,(scene,title,sections) in enumerate(scenes,1):
 out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out)
 d.text((18,12),'SZCZEGÓŁY SCENY I WARSTW',font=font(14,True),fill=blue);d.text((18,35),title,font=font(23,True),fill=white);d.text((798,18),f'{n}/6',font=font(14),fill=blue)
 path=O/'warstwy'/scene
 imgs=[Image.open(path/'01-tlo.png'),Image.open(path/f'02-postacie-{2*n-1:02}.png'),Image.open(path/f'02-postacie-{2*n:02}.png'),Image.open(path/'03-przod.png')]
 for i,(im,label) in enumerate(zip(imgs,['Pełne tło','Postacie: ujęcie A','Postacie: ujęcie B','Osobny przód'])):tile(out,im,label,18+(i%2)*204,83+(i//2)*153)
 d.line((425,82,425,421),fill=(61,89,101));y=80
 for head,body in sections:
  d.text((444,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(17),385):d.text((444,y),line,font=font(17),fill=muted);y+=23
  y+=9
 d.text((18,448),'Obrazy 2.5D • pozy są statyczne • jedyny animowany efekt w scenach: śnieg',font=font(12),fill=dim)
 out.save(P/f'{n:02}.png',optimize=True);print('Plansza',n,y)
out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out)
d.text((18,12),'SZCZEGÓŁY TECHNICZNE',font=font(14,True),fill=blue);d.text((18,35),'JAK ZBUDOWANO FILM',font=font(25,True),fill=white);d.text((798,18),'6/6',font=font(14),fill=blue)
cols=[(18,[('FORMAT','10 ujęć w pięciu nowych sceneriach, 30 kl./s. Płótno warstw 1536 × 864; film 854 × 480.'),('WARSTWY','Osobno pełne tło, postacie i wykluczowany pierwszy plan. Nie ma osobnego planu środkowego.'),('POSTACIE','Wybrane istniejące pozy są nieruchome. Nie jest to animacja kończyn ani chodu.')]),(445,[('KAMERA','Szeroki początek i najazd od pierwszej klatki. Przejazd: tło 0,14; postacie 0,60; przód 1,52.'),('EFEKTY','Drobny śnieg tylko na obserwatorium. Nowe scenerie nie mają innych animowanych nakładek.'),('OGRANICZENIA','Wycinki mogą częściowo zasłaniać postacie; perspektywa i cienie są przybliżone.')])]
for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(17),388):d.text((x,y),line,font=font(17),fill=muted);y+=23
  y+=12
 print('Kolumna',x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka i obraz intra: Pixabay • źródła i szczegóły opisane w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
