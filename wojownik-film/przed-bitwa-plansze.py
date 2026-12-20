#!/usr/bin/env python3
"""End cards document the actual order, layers and limitations."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/przed-bitwa';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
base=R/'docs/wojownicy-nowa-wyprawa/warstwy';F=str(R/'docs/oczy-w-swietle/czcionki')+'/'
def font(n,b=False):return ImageFont.truetype(F+('AtkinsonHyperlegible-Bold.ttf' if b else 'AtkinsonHyperlegible-Regular.ttf'),n)
white=(229,240,241);muted=(191,209,214);blue=(132,209,223);dim=(140,162,170)
wide=lambda scene,file:base/scene/file
face=lambda name:O/'warstwy'/f'{name}.png'
scenes=[
 ('01–02 · CISZA PRZED WALKĄ',[wide('karawanseraj','01-tlo.png'),face('wojownik-01'),face('straznik-01'),wide('karawanseraj','03-przod.png')],[('01 · SPOTKANIE','W szerokim kadrze obie postacie stoją naprzeciw siebie z bronią przy pasie.'),('02 · SPOJRZENIE','Powolne zbliżenie w stronę twarzy wojownika.'),('WARSTWY','Tło, każda postać i pierwszy plan są oddzielne.')]),
 ('03–04 · MIECZ WOJOWNIKA',[face('wojownik-01'),face('wojownik-02'),face('wojownik-03'),R/'docs/wojownicy-twarze/warstwy/straznik-01.png'],[('03 · DOBYCIE','Trzy ilustracje pokazują dłoń na rękojeści, częściowe i pełne wyjęcie miecza.'),('04 · HEŁM','Zbliżenie ku głowie strażnika rozdziela kolejne działania.'),('PRZEJŚCIA','Pozy łączą krótkie przenikania; nie jest to płynna animacja szkieletowa.')]),
 ('05–06 · ODPOWIEDŹ',[face('straznik-01'),face('straznik-02'),face('straznik-03'),face('wojownik-04')],[('05 · STRAŻNIK','Trzy ilustracje pokazują jego sięgnięcie po miecz i dobycie broni.'),('06 · OSTRZE','Wojownik unosi i kieruje miecz w stronę przeciwnika.'),('SZCZEGÓŁY','Klatki rysowano oddzielnie; mogą się delikatnie różnić między pozami.')]),
 ('07–08 · WYZWANIE',[R/'docs/wojownicy-oczy/warstwy/oczy-straznik.png',face('straznik-03'),face('straznik-035'),face('straznik-04')],[('07 · WIZJER','Zbliżenie oczu za hełmem wzmacnia napięcie przed starciem.'),('08 · CEL','Strażnik podnosi i kieruje ostrze w stronę wojownika.'),('RUCH','Trzy kolejne pozycje miecza są połączone krótkimi przenikaniami.')]),
 ('09–10 · TUŻ PRZED BITWĄ',[face('wojownik-04'),face('straznik-04'),wide('karawanseraj','01-tlo.png'),wide('karawanseraj','03-przod.png')],[('09 · PRZEJAZD','Obie postacie celują w siebie; kamera jedzie w bok bez zoomu.'),('10 · NAPIĘCIE','Powolny najazd w przestrzeń między przeciwnikami. Film kończy się przed walką.'),('EFEKT','W wybranych ujęciach bardzo drobny pył; brak uderzeń broni.')])]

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
cols=[(18,[('FORMAT','Film trwa 3 minuty: 10 ujęć, trzy krótkie fragmenty intra, plansze i outro.'),('KLATKI','Dla każdej postaci przygotowano pięć nieruchomych póz dobywania i kierowania miecza.'),('ANIMACJA','Krótkie przenikania i przeskoki łączą pozy; nie ma płynnej animacji kończyn.')]),(445,[('KAMERA','Boczny przejazd oraz najazdy w stronę głów i oczu w ujęciach postaci.'),('ŚWIATŁO','Jednakowa stała korekcja koloru dla każdej złożonej klatki.'),('NAPISY','Atkinson Hyperlegible: prosta, czytelna czcionka w intrze, na planszach i w outrze.')])]

for x,sections in cols:
 y=90
 for head,body in sections:
  d.text((x,y),head,font=font(15,True),fill=blue);y+=23
  for line in wrap(d,body,font(19),388):d.text((x,y),line,font=font(19),fill=muted);y+=25
  y+=12
 assert y<430,(x,y)
d.line((426,85,426,428),fill=(61,89,101));d.text((18,448),'Muzyka: ArizonaGuide / Pixabay • źródła i szczegóły w README',font=font(13),fill=dim);out.save(P/'06.png',optimize=True)
