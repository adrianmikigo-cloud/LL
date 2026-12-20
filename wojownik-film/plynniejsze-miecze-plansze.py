#!/usr/bin/env python3
"""End cards document the actual order, layers and limitations."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/plynniejsze-miecze';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
base=R/'docs/wojownicy-nowa-wyprawa/warstwy';F=str(R/'docs/oczy-w-swietle/czcionki')+'/'
def font(n,b=False):return ImageFont.truetype(F+('AtkinsonHyperlegible-Bold.ttf' if b else 'AtkinsonHyperlegible-Regular.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
wide=lambda scene,file:base/scene/file
face=lambda name:R/'docs/bron-w-strone-widza/warstwy'/f'{name}.png'
mid=lambda who,n:O/'klatki'/who/f'{n:03}.png'
scenes=[
 ('01–02 · PRZED UJĘCIEM',[wide('karawanseraj','01-tlo.png'),R/'docs/przed-bitwa/warstwy/wojownik-01.png',R/'docs/przed-bitwa/warstwy/straznik-01.png',face('wojownik-01')],[('01 · SZEROKO','Obie postacie stoją naprzeciw siebie, zanim dobywają broni.'),('02 · WOJOWNIK','Widok od przodu z dłonią na rękojeści i najazdem w stronę głowy.'),('TŁO','Powracają warstwy i ilustracje z poprzedniej wersji.')]),
 ('03 · KLATKI POŚREDNIE',[mid('wojownik',6),mid('wojownik',18),mid('wojownik',30),mid('wojownik',42)],[('WOJOWNIK','Między pięcioma istniejącymi pozami obliczono dodatkowe obrazy pośrednie.'),('METODA','OpenCV DIS szacuje ruch pikseli w obie strony i wygina oba obrazy.'),('OGRANICZENIE','Mogą powstawać rozmyte, podwójne lub zdeformowane miecze i dłonie.')]),
 ('04–06 · TWARZ I PRZEJAZD',[R/'docs/wojownicy-twarze/warstwy/wojownik-01.png',face('wojownik-05'),R/'docs/przed-bitwa/warstwy/wojownik-04.png',R/'docs/przed-bitwa/warstwy/straznik-04.png'],[('04 · TWARZ','Statyczny portret wojownika, powoli przybliżany ku oczom.'),('05 · MIECZ','Frontalna poza z mieczem w przybliżonym skrócie perspektywicznym.'),('06 · BOKIEM','Przejazd boczny bez zoomu z oboma przeciwnikami.')]),
 ('07 · KLATKI STRAŻNIKA',[mid('straznik',6),mid('straznik',18),mid('straznik',30),mid('straznik',42)],[('STRAŻNIK','Również dla strażnika wyliczono klatki między pięcioma pozami.'),('TEMPO','Sekwencja 49 klatek jest pokazana w około dwie sekundy, potem zatrzymuje się.'),('KONTROLA','To interpolacja 2D, a nie zrozumienie anatomii ani rzeczywisty model miecza.')]),
 ('08–10 · PRZED STARCIEM',[R/'docs/wojownicy-oczy/warstwy/oczy-straznik.png',face('straznik-05'),R/'docs/przed-bitwa/warstwy/wojownik-04.png',R/'docs/przed-bitwa/warstwy/straznik-04.png'],[('08 · WIZJER','Zbliżenie oczu za hełmem i powolny ruch kamery.'),('09 · WIDZ','Frontalna poza z mieczem narysowanym w umownym skrócie.'),('10 · FINAŁ','Powolny najazd między przeciwników. Film kończy się przed walką.')])]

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
 for i,path in enumerate(paths):tile(out,Image.open(path),f'Obraz {i+1}',18+(i%2)*204,83+(i//2)*153)
 d.line((425,82,425,421),fill=(61,89,101));y=80
 for head,body in sections:
  d.text((444,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(19),385):d.text((444,y),line,font=font(19),fill=muted);y+=25
  y+=9
 d.text((18,448),'Test interpolacji 2D • 49 klatek na postać • mogą występować artefakty',font=font(12),fill=dim)
 assert y<430,(n,y)
 out.save(P/f'{n:02}.png',optimize=True)
out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out);d.text((18,12),'SZCZEGÓŁY TECHNICZNE',font=font(14,True),fill=blue);d.text((18,35),'JAK ZBUDOWANO FILM',font=font(25,True),fill=white);d.text((798,18),'6/6',font=font(14),fill=blue)
cols=[(18,[('FORMAT','Film trwa trzy minuty i ma 10 ujęć. Interpolacja dotyczy ujęć 03 i 07.'),('DANE','Pięć póz każdej postaci; między każdą parą wygenerowano 11 dodatkowych klatek.'),('WYNIK','49 klatek na postać: pięć oryginalnych i 44 pośrednie.')]),(445,[('METODA','Dwukierunkowy przepływ optyczny OpenCV DIS, z przesuwaniem i mieszaniem pikseli.'),('OGRANICZENIA','Przy dużych zmianach miecz lub ręka mogą się rozdwajać albo deformować. To test, nie gotowa animacja 3D.'),('ŚWIATŁO','Zachowano wspólną stałą korekcję kolorów i czytelne napisy.')])]

for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(19),388):d.text((x,y),line,font=font(19),fill=muted);y+=25
  y+=12
 assert y<430,(x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka: ArizonaGuide / Pixabay • źródła i szczegóły w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
