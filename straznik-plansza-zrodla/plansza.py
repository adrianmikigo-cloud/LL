from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=3840,2160;out=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(out);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';head=ImageFont.truetype(bold,53);sub=ImageFont.truetype(font,25);lab=ImageFont.truetype(bold,24)
d.text((70,30),'STRAŻNIK  /  RUCH I TWARZ',font=head,fill='#222d34');d.text((72,102),'PLANSZA KONCEPCYJNA  •  7 PÓZ CIAŁA  •  3 UJĘCIA HEŁMU',font=sub,fill='#536671');d.line((70,151,3770,151),fill='#b3c1c2',width=2)
labels=['BIEG','SKOK','WŚLIZG','GARDA','ZAMACH','CIĘCIE','PRZÓD','HEŁM • PRZÓD','HEŁM • 3/4','HEŁM • PROFIL'];x0=70;y0=168;gap=15;cw=(3840-140-4*gap)//5;ch=(2160-y0-30-gap)//2
for idx,label in enumerate(labels):
 x=x0+(idx%5)*(cw+gap);y=y0+(idx//5)*(ch+gap);d.rounded_rectangle((x,y,x+cw,y+ch),radius=10,fill='white',outline='#d6dfdf',width=2);d.text((x+15,y+12),f'{idx+1:02}',font=lab,fill='#7e9598');im=Image.open(f'straznik-plansza-zrodla/{idx+1:02}.png').convert('RGB');a=np.array(im);a[(a[:,:,0]>235)&(a[:,:,1]>235)&(a[:,:,2]>235)]=255;ink=(a.min(axis=2)<220);ys,xs=np.nonzero(ink)
 if len(xs):im=Image.fromarray(a).crop((max(0,xs.min()-5),max(0,ys.min()-5),min(a.shape[1],xs.max()+6),min(a.shape[0],ys.max()+6)))
 im.thumbnail((cw-55,ch-85),Image.Resampling.LANCZOS);out.paste(im,(x+(cw-im.width)//2,y+35+(ch-85-im.height)//2));d.text((x+15,y+ch-40),label,font=lab,fill='#40545b')
out.save('docs/straznik-plansza-jasna-4k-czesc1.png',optimize=True)
