#!/usr/bin/env python3
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'docs/test-nowe-efekty';P=O/'plansze';P.mkdir(parents=True,exist_ok=True)
src=R/'wojownik-film/test-nowe-efekty.py';ns={'__file__':str(src),'__name__':'end_cards'}
exec(compile(src.read_text(encoding='utf8').rsplit("\nif '--preview' in sys.argv:",1)[0],str(src),'exec'),ns)
fontdir='/usr/share/fonts/truetype/dejavu/'
def f(n,b=False):return ImageFont.truetype(fontdir+('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'),n)
config=[
 ('ruiny','RUINY',('Tło','Ruiny','Postacie','Kamienie'),('01: Przeniesienie ostrości między planami.','02: Miękki cień przesuwający się po scenerii.')),
 ('zima','ZIMA',('Tło','Brak planu','Postacie','Śnieg i filar'),('03: Śnieg na dwóch głębokościach.','04: Drobne migotanie lodu na kamieniach.')),
 ('cmentarz','CMENTARZ',('Tło','Brak planu','Postacie','Nagrobki'),('05: Mgła przed postaciami oraz za nimi.','06: Błyskawica i delikatny błysk światła.')),
 ('las','LEŚNA BRAMA',('Tło','Brak planu','Postacie','Korzenie'),('07: Świetliki unoszące się w powietrzu.','08: Liście niesione przez podmuch wiatru.')),
 ('tunel','TUNEL',('Tło','Boczne ruiny','Postacie','Filar i kamienie'),('09: Promienie światła i unoszący się pył.','10: 15-sekundowy najazd i pulsująca poświata.'))]
for j,(scene,title,labels,lines) in enumerate(config,1):
 out=Image.new('RGB',(854,480),(12,21,29));d=ImageDraw.Draw(out)
 d.text((25,20),'UŻYTE WARSTWY I NOWE EFEKTY',font=f(14),fill=(135,208,222));d.text((25,48),title,font=f(25,True),fill=(232,241,244));d.text((795,24),f'{j}/5',font=f(14),fill=(135,208,222))
 for i,(im,label) in enumerate(zip(ns['sets'][scene],labels)):
  x=25+i*203;w,h=194,109;checker=Image.new('RGB',(w,h));draw=ImageDraw.Draw(checker)
  for yy in range(0,h,14):
   for xx in range(0,w,14):
    q=48 if (xx//14+yy//14)%2 else 73;draw.rectangle((xx,yy,xx+13,yy+13),fill=(q,q+5,q+8))
  im=im.resize((w,h),Image.Resampling.LANCZOS);checker.paste(im,(0,0),im);out.paste(checker,(x,132));d.rectangle((x,132,x+w,241),outline=(93,124,135),width=1);d.text((x,250),label,font=f(14,True),fill=(220,235,239))
 d.line((25,298,829,298),fill=(62,90,101),width=1);d.text((25,315),'EFEKTY W UJĘCIACH',font=f(16,True),fill=(135,208,222))
 for i,line in enumerate(lines):d.text((25,348+i*25),line,font=f(16),fill=(191,212,217))
 d.text((25,432),'Postacie są ilustracjami, bez animacji kończyn.',font=f(13),fill=(145,164,171));out.save(P/f'{j:02}.png',optimize=True)
 print('Zapisano',P/f'{j:02}.png')
