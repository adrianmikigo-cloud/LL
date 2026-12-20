#!/usr/bin/env python3
"""End cards document the actual order, layers and limitations."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/bron-w-strone-widza';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
base=R/'docs/wojownicy-nowa-wyprawa/warstwy';F=str(R/'docs/oczy-w-swietle/czcionki')+'/'
def font(n,b=False):return ImageFont.truetype(F+('AtkinsonHyperlegible-Bold.ttf' if b else 'AtkinsonHyperlegible-Regular.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
wide=lambda scene,file:base/scene/file
face=lambda name:O/'warstwy'/f'{name}.png'
scenes=[
 ('01–02 · WIDOK OD PRZODU',[wide('karawanseraj','01-tlo.png'),R/'docs/przed-bitwa/warstwy/wojownik-01.png',R/'docs/przed-bitwa/warstwy/straznik-01.png',face('wojownik-01')],[('01 · NAPRZECIW','Obie postacie w szerokim ujęciu przed rozpoczęciem pojedynku.'),('02 · OD PRZODU','Przejście na wojownika widzianego z przodu, z dłonią na rękojeści.'),('WARSTWY','Oddzielne tło i wycięta postać; wspólna korekcja koloru.')]),
 ('03 · WOJOWNIK DOBYWA MIECZA',[face('wojownik-01'),face('wojownik-02'),face('wojownik-03'),face('wojownik-04')],[('RUCH','Pięć wygenerowanych nieruchomych póz pokazuje dobycie i skierowanie miecza do przodu.'),('MONTAŻ','Kolejne ilustracje łączą krótkie przenikania. Między nimi mogą pojawić się przeskoki.'),('PERSPEKTYWA','Ostrze w ostatniej pozie jest narysowane w przybliżonym skrócie perspektywicznym.')]),
 ('04–06 · SPOJRZENIE I OSTRZE',[R/'docs/wojownicy-twarze/warstwy/wojownik-01.png',face('wojownik-05'),R/'docs/przed-bitwa/warstwy/wojownik-04.png',R/'docs/przed-bitwa/warstwy/straznik-04.png'],[('04 · OCZY','Zbliżenie twarzy wojownika przed podniesieniem broni.'),('05 · DO WIDZA','Frontalna pozycja z mieczem pokazanym w skrócie; łagodny najazd ku twarzy.'),('06 · PRZEJAZD','Powrót do szerokiego kadru obu postaci i przejazd boczny bez zoomu.')]),
 ('07–08 · STRAŻNIK',[face('straznik-01'),face('straznik-02'),face('straznik-03'),R/'docs/wojownicy-oczy/warstwy/oczy-straznik.png'],[('07 · DOBYWANIE','Pięć frontalnych póz strażnika pokazuje przygotowanie i podniesienie miecza.'),('08 · WIZJER','Nieruchomy detal oczu za hełmem, z powolnym przybliżeniem.'),('OGRANICZENIA','To osobne ilustracje z przenikaniami, nie ciągła animacja kończyn.')]),
 ('09–10 · TUŻ PRZED STARCIEM',[face('straznik-04'),face('straznik-05'),R/'docs/przed-bitwa/warstwy/wojownik-04.png',R/'docs/przed-bitwa/warstwy/straznik-04.png'],[('09 · DO WIDZA','Zbliżenie frontalnej pozy strażnika, miecz narysowany w skrócie.'),('10 · NAPIĘCIE','Powolny najazd między przeciwników. Ujęcie kończy się przed walką.'),('EFEKTY','Delikatne drobinki pyłu w wybranych ujęciach, bez uderzeń broni.')])]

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
 d.text((18,448),'Motion comic 2.5D • zmiana nieruchomych póz • krótkie przenikania',font=font(12),fill=dim)
 assert y<430,(n,y)
 out.save(P/f'{n:02}.png',optimize=True)
out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out);d.text((18,12),'SZCZEGÓŁY TECHNICZNE',font=font(14,True),fill=blue);d.text((18,35),'JAK ZBUDOWANO FILM',font=font(25,True),fill=white);d.text((798,18),'6/6',font=font(14),fill=blue)
cols=[(18,[('FORMAT','Trzy minuty: 10 ujęć, trzy fragmenty intra, sześć plansz i outro.'),('KLATKI','Pięć nowych frontalnych ilustracji każdego bohatera pokazuje kolejne pozycje miecza.'),('ANIMACJA','Krótkie przenikania łączą pozy. Nie jest to płynna animacja szkieletowa.')]),(445,[('PERSPEKTYWA','Miecze narysowano w przybliżonym skrócie; jest to efekt 2D, nie obiekt 3D.'),('KAMERA','Zbliżenia pojedynczych postaci kierują się ku głowie i oczom.'),('ŚWIATŁO','Jednakowa stała korekcja koloru na całej klatce; czytelna czcionka Atkinson.')])]

for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(19),388):d.text((x,y),line,font=font(19),fill=muted);y+=25
  y+=12
 assert y<430,(x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka: ArizonaGuide / Pixabay • źródła i szczegóły w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
