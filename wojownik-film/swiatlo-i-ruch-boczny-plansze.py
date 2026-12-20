#!/usr/bin/env python3
"""Six end cards describing actual assets and camera movement."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/swiatlo-i-ruch-boczny';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
F='/usr/share/fonts/truetype/dejavu/'
def font(n,b=False):return ImageFont.truetype(F+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
scenes=[
 ('kaplica','ZATOPIONA KAPLICA · 01–02',[('TŁO','Wcześniej przygotowana kaplica z wodą. Odbicia architektury są namalowane w tle.'),('WARSTWY','Osobne tło, postacie oraz dolny pas i skały na pierwszym planie.'),('RUCH','01: powolny przejazd bez zoomu. 02: przejazd i najazd. Pozy postaci są statyczne.')]),
 ('zimowa-wieza','ZIMOWA WIEŻA · 03–04',[('TŁO','Osobne tło przełęczy oraz przód z filarem, kamieniami i śniegiem na ziemi.'),('RUCH','03: przejazd bez zoomu. 04: przejazd połączony z powolnym najazdem.'),('EFEKT','90 bardzo drobnych płatków spada tylko w obu zimowych ujęciach.')]),
 ('kuznia','OPUSZCZONA KUŹNIA · 05–06',[('TŁO','Tło z dawnym paleniskiem i warsztatem. Na osobnym przodzie są posadzka, narzędzia oraz filar.'),('RUCH','05: powolny przejazd bez zoomu. 06: najazd i przejazd.'),('POSTACIE','Wojownik stoi, strażnik stoi lub klęczy. Ilustracje nie mają animacji kończyn.')]),
 ('most-w-chmurach','MOST W CHMURACH · 07–08',[('TŁO','Kamienny trakt ponad chmurami z odległymi górami. Osobno filar i kamienie.'),('RUCH','07: powolny przejazd bez zoomu. 08: przejazd i najazd od początku ujęcia.'),('GŁĘBIA','Podczas przejazdu pierwszy plan porusza się szybciej niż tło.')]),
 ('sala-posagow','SALA POSĄGÓW · 09–10',[('WARSTWY','Tło z posągami i drzwiami oraz osobny kamienny pierwszy plan i postacie.'),('RUCH','09: przejazd bez zoomu. 10: długi, 15-sekundowy najazd w stronę drzwi.'),('OGRANICZENIA','Płaskie wycinki i przybliżone styki planów nie są pełnym modelem 3D.')])]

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
 path=R/'docs/kaplica-kuznia-most/warstwy'/scene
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
cols=[(18,[('FORMAT','10 ujęć w pięciu wcześniejszych sceneriach. Warstwy 1536 × 864; film 854 × 480, 30 kl./s.'),('PRZEJAZD','Ujęcia 01, 03, 05, 07 i 09: stała skala 0,85×. Boczny przejazd, bez zoomu.'),('NAJAZD','Ujęcia 02, 04, 06 i 08: najazd i ruch boczny; ujęcie 10 ma długi najazd.')]),(445,[('ŚWIATŁO','Po złożeniu warstw całą klatkę objęto tym samym chłodnym kolorem i łagodnym gradientem jasności.'),('EFEKTY','Drobny śnieg tylko przy zimowej wieży. Nie dodano innych animowanych nakładek.'),('OGRANICZENIA','To korekcja 2D, nie fizyczne światło 3D. Pozy i cienie pozostają statyczne.')])]

for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(17),388):d.text((x,y),line,font=font(17),fill=muted);y+=23
  y+=12
 print('Kolumna',x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka: DeusLower / Pixabay • źródła i szczegóły w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
