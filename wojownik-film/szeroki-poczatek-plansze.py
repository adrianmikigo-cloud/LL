#!/usr/bin/env python3
"""Large in-film technical breakdown, one card per scene plus method."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/szeroki-poczatek-zoom';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
src=R/'wojownik-film/szeroki-poczatek-zoom.py';ns={'__file__':str(src),'__name__':'end_cards'}
exec(compile(src.read_text(encoding='utf8').rsplit("\nif '--preview' in sys.argv:",1)[0],str(src),'exec'),ns)
fontdir='/usr/share/fonts/truetype/dejavu/'
def f(n,b=False):return ImageFont.truetype(fontdir+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
white=(231,241,243);muted=(192,210,216);blue=(132,209,223);dim=(140,162,170)
configs=[
 ('ruiny','RUINY · UJĘCIA 01–02',('Tło: góry','Środek: mur','Wojownik i strażnik','Przód: kamienie'),[('WARSTWY','Góry i niebo tworzą pełne tło. Mur z łukiem jest osobny; postacie oraz skalna podłoga tworzą kolejne plany.'),('RUCH','Początek pokazuje całe płótno warstw, potem najazd i przejazd. Skały poruszają się szybciej.'),('EFEKTY','Brak dodatkowych nakładek.')]),
 ('zima','ZIMA · UJĘCIA 03–04',('Tło: dziedziniec','Kadr złożony','Wojownik i strażnik','Przód: filar'),[('WARSTWY','Osobne tło, postacie oraz śnieżny filar i podłoga. Brak osobnej warstwy środkowej.'),('ŚNIEG','90 bardzo drobnych płatków opada z różną prędkością przed obrazem.'),('RUCH','Szeroki początek, następnie najazd i boczny przejazd.')]),
 ('cmentarz','CMENTARZ · UJĘCIA 05–06',('Nowe pełne tło','Kadr złożony','Wojownik i strażnik','Przód: nagrobek'),[('POPRAWIONE TŁO','Dalsze nagrobki i ziemia są jednym obrazem. Na ziemi pod przednim planem nie ma powielonych płyt.'),('PIERWSZY PLAN','Jeden duży nagrobek i fragment podłogi: osobny przezroczysty PNG, przesuwany przed tłem.'),('RUCH','Szeroki początek, najazd i przejazd; bez dodatkowych efektów.')]),
 ('las','LAS · UJĘCIA 07–08',('Tło: leśna brama','Kadr złożony','Wojownik i strażnik','Przód: korzenie'),[('WARSTWY','Tło z leśną bramą oraz osobne postacie i korzenie z kamieniami. Brak odrębnego planu środkowego.'),('RUCH','Korzenie przesuwają się szybciej niż dalsze drzewa. Najpierw szeroki widok planów, potem najazd.'),('EFEKTY','Brak nowych nakładek.')]),
 ('tunel','TUNEL · UJĘCIA 09–10',('Tło: tunel','Środek: ruiny','Wojownik i strażnik','Przód: filar'),[('WARSTWY','Pełny tunel, boczne ruiny, postacie oraz podłoga z filarem są osobnymi planami. Przód pokazano w oryginalnych proporcjach.'),('DŁUGI NAJAZD','Ujęcie 10 trwa 15 s. Tło rośnie od 0,83× do 2,40×; pierwszy plan od 0,83× do 3,10×.'),('UWAGA','To skalowanie ilustracji, nie model 3D.')])]

def wrap(draw,text,font,width):
 words=text.split();lines=[];line=''
 for word in words:
  q=(line+' '+word).strip()
  if line and draw.textbbox((0,0),q,font=font)[2]>width:lines.append(line);line=word
  else:line=q
 if line:lines.append(line)
 return lines

def tile(out,im,label,x,y):
 w,h=195,110;checker=Image.new('RGB',(w,h));d=ImageDraw.Draw(checker)
 for yy in range(0,h,14):
  for xx in range(0,w,14):
   q=48 if (xx//14+yy//14)%2 else 73;d.rectangle((xx,yy,xx+13,yy+13),fill=(q,q+5,q+8))
 im=im.convert('RGBA').resize((w,h),Image.Resampling.LANCZOS);checker.paste(im,(0,0),im);out.paste(checker,(x,y));draw=ImageDraw.Draw(out);draw.rectangle((x,y,x+w,y+h),outline=(93,124,135),width=1);draw.text((x,y+h+5),label,font=f(14,True),fill=white)
for n,(scene,title,labels,sections) in enumerate(configs,1):
 out=Image.new('RGB',(W:=854,H:=480),(12,21,29));d=ImageDraw.Draw(out)
 d.text((18,12),'SZCZEGÓŁY SCENY I WARSTW',font=f(14,True),fill=blue);d.text((18,35),title,font=f(25,True),fill=white);d.text((798,18),f'{n}/6',font=f(14),fill=blue)
 layers=ns['sets'][scene];idx={'ruiny':0,'zima':2,'cmentarz':4,'las':6,'tunel':8}[scene]
 thumbnails=[layers[0], layers[1] if scene in ('ruiny','tunel') else ns['frame'](idx,3), layers[2], layers[3]]
 for idx2,(im,label) in enumerate(zip(thumbnails,labels)):tile(out,im,label,18+(idx2%2)*204,83+(idx2//2)*153)
 d.line((425,82,425,421),fill=(61,89,101),width=1);y=80
 for header,body in sections:
  d.text((444,y),header,font=f(15,True),fill=blue);y+=23
  for line in wrap(d,body,f(17),385):d.text((444,y),line,font=f(17),fill=muted);y+=23
  y+=9
 d.text((18,448),'Ilustracje 2.5D • postacie są statyczne • jedyny animowany efekt: śnieg',font=f(13),fill=dim)
 out.save(P/f'{n:02}.png',optimize=True); print('Karta',n,'text_bottom',y)
# Sixth card explains exact workflow and camera data, using the full screen.
out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out)
d.text((18,12),'SZCZEGÓŁY TECHNICZNE',font=f(14,True),fill=blue);d.text((18,35),'JAK ZBUDOWANO FILM',font=f(25,True),fill=white);d.text((798,18),'6/6',font=f(14),fill=blue)
cols=[(18,[('FORMAT','10 ujęć, 30 kl./s. Warstwy mają 1536 × 864 px; film testowy 854 × 480 px.'),('MASKA','Zielone tło przedniego nagrobka usunięto maską koloru. Został przezroczysty PNG.'),('SKŁADANIE','Kolejność: tło, ewentualny środek, postacie, pierwszy plan. Osobny ruch warstw.')]),
 (445,[('RUCH','Na początku pokazano pełne płótno 1536 × 864; potem najazd i przejazd warstw.'),('EFEKTY','Śnieg tylko w ujęciach 03–04. Między ujęciami zastosowano bezpośrednie cięcia.'),('OGRANICZENIA','To płaskie ilustracje, nie rekonstrukcja 3D. Kończyny nie są animowane.')])]
for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=f(15,True),fill=blue);y+=23
  for line in wrap(d,body,f(17),388):d.text((x,y),line,font=f(17),fill=muted);y+=23
  y+=12
 print('Karta techniczna koniec',x,y)
d.line((426,85,426,428),fill=(61,89,101),width=1);d.text((18,448),'Muzyka: WELC0MEИ0, Pixabay • szczegółowe źródło w pliku README',font=f(13),fill=dim);out.save(P/'06.png',optimize=True)
