#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import runpy,sys
R=Path(__file__).resolve().parent.parent;O=R/'docs/dlugi-film-warstwy';D=O/'plansze';D.mkdir(parents=True,exist_ok=True)
sys.argv=[str(R/'wojownik-film/dlugi-film-warstwy.py'),'--preview']
mod=runpy.run_path(str(R/'wojownik-film/dlugi-film-warstwy.py'))
fonts='/usr/share/fonts/truetype/dejavu/'
def font(n,bold=False):return ImageFont.truetype(fonts+('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),n)
f_title=font(25,True);f_label=font(17,True);f_body=font(16);f_small=font(14)
sets=[
 ('RUINY · TŁO I ŚRODKOWY PLAN',mod['outdoor'][0],mod['outdoor'][1],'Tło: niebo i góry','Środek: mur i łuk',['Efekt: przejazd boczny w obu kierunkach.','Mur przesuwa się szybciej niż dalsze góry.']),
 ('RUINY · POSTACIE I KAMIENIE',mod['outdoor'][2],mod['outdoor'][3],'Wojownik i strażnik','Przód: skały i podłoże',['Efekt: pierwszy plan przesuwa się najszybciej.','W wybranych ujęciach: najazd, odjazd i mgła.']),
 ('TUNEL · TŁO I BOCZNE RUINY',mod['indoor'][0],mod['indoor'][1],'Tło: tunel z bramą','Środek: boczne ruiny',['Efekt: różna prędkość ruchu planów.','Tło jest pełnym obrazem za ruinami.']),
 ('TUNEL · POSTACIE I PRZÓD',mod['indoor'][2],mod['indoor'][3],'Wojownik i strażnik','Przód: filar i kamienie',['Efekty: przejazd, mgła i 20-sekundowy najazd.','Postacie to ilustracje bez animacji kończyn.'])]
for idx,(title,left,right,ll,rr,lines) in enumerate(sets,1):
 out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out)
 d.text((28,18),'NA KONIEC · UŻYTE WARSTWY',font=f_small,fill=(136,208,222));d.text((28,42),title,font=f_title,fill=(232,241,244))
 for x,layer,label in ((28,left,ll),(436,right,rr)):
  w,h=390,219; checker=Image.new('RGB',(w,h));c=ImageDraw.Draw(checker)
  for yy in range(0,h,20):
   for xx in range(0,w,20):
    q=52 if (xx//20+yy//20)%2 else 76;c.rectangle((xx,yy,xx+19,yy+19),fill=(q,q+5,q+8))
  thumb=layer.resize((w,h),Image.Resampling.LANCZOS);checker.paste(thumb,(0,0),thumb);out.paste(checker,(x,105));d.rectangle((x,105,x+w,324),outline=(90,121,132),width=1);d.text((x,333),label,font=f_label,fill=(218,231,235))
 d.line((28,366,826,366),fill=(62,90,101),width=1)
 for j,line in enumerate(lines):d.text((28,379+25*j),line,font=f_body,fill=(178,202,209))
 d.text((792,20),f'{idx}/4',font=f_small,fill=(136,208,222));out.save(D/f'{idx:02}.png',optimize=True)
 print('Zapisano',D/f'{idx:02}.png')
