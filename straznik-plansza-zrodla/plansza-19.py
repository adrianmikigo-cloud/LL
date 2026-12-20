from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=3840,2160;out=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(out);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';head=ImageFont.truetype(bold,53);sub=ImageFont.truetype(font,25);lab=ImageFont.truetype(bold,20)
d.text((70,30),'STRAŻNIK  /  RUCH I TWARZ',font=head,fill='#222d34');d.text((72,102),'PLANSZA KONCEPCYJNA  •  16 PÓZ CIAŁA  •  3 UJĘCIA HEŁMU',font=sub,fill='#536671');d.line((70,151,3770,151),fill='#b3c1c2',width=2)
items=[('01','BIEG'),('02','SKOK'),('03','WŚLIZG'),('04','GARDA'),('05-poprawka','MIECZ NA RAMIENIU'),('06','CIĘCIE'),('07','PRZÓD • MIECZ'),('11','POSTAWA PRZÓD'),('12','POSTAWA TYŁ'),('13','CHÓD'),('14','MIECZ NISKO'),('15','ATAK'),('16','OSŁONA'),('17','UNIK'),('18','KLĘCZENIE'),('19','SPRINT'),('08','HEŁM • PRZÓD'),('09','HEŁM • 3/4'),('10','HEŁM • PROFIL')]
x0=70;y0=168;gap=15;cw=(W-140-4*gap)//5;ch=(H-y0-30-3*gap)//4
for idx,(filename,label) in enumerate(items):
 x=x0+(idx%5)*(cw+gap);y=y0+(idx//5)*(ch+gap);d.rounded_rectangle((x,y,x+cw,y+ch),radius=10,fill='white',outline='#d6dfdf',width=2);d.text((x+13,y+10),f'{idx+1:02}',font=lab,fill='#7e9598');im=Image.open(f'straznik-plansza-zrodla/{filename}.png').convert('RGB');a=np.array(im);a[(a[:,:,0]>235)&(a[:,:,1]>235)&(a[:,:,2]>235)]=255;ink=(a.min(axis=2)<180);ys,xs=np.nonzero(ink)
 if len(xs):im=Image.fromarray(a).crop((max(0,xs.min()-5),max(0,ys.min()-5),min(a.shape[1],xs.max()+6),min(a.shape[0],ys.max()+6)))
 im.thumbnail((cw-45,ch-65),Image.Resampling.LANCZOS);out.paste(im,(x+(cw-im.width)//2,y+25+(ch-65-im.height)//2));d.text((x+13,y+ch-30),label,font=lab,fill='#40545b')
x=x0+4*(cw+gap);y=y0+3*(ch+gap);d.rounded_rectangle((x,y,x+cw,y+ch),radius=10,fill='white',outline='#d6dfdf',width=2)
for n,line in enumerate(['POZY KONCEPCYJNE','Osobne ilustracje —','szczegóły mogą się różnić.','To nie są gotowe klatki','płynnej animacji.']):d.text((x+24,y+50+n*42),line,font=lab,fill='#40545b')
out.save('docs/straznik-plansza-jasna-4k-19.png',optimize=True)
