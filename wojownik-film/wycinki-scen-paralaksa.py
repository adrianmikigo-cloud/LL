#!/usr/bin/env python3
"""Przybliżone maski pierwszych planów; współrzędne w ułamkach oryginalnej sceny."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import zipfile

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'docs/10-animacji-warstwy/tla'
OUT=ROOT/'docs/wycinki-paralaksa'
# Nieregularne granice pasów podłoża. Celowo nie są przedstawiane jako kontury pojedynczych kamieni.
tops={1:[.84,.84,.83,.85,.84,.82,.84,.83,.85,.84,.83],2:[.83,.82,.84,.81,.82,.84,.83,.84,.82,.84,.85],3:[.84,.83,.85,.84,.82,.83,.85,.84,.83,.85,.84],4:[.85,.84,.83,.84,.85,.83,.84,.85,.84,.83,.84],5:[.84,.83,.84,.82,.83,.84,.83,.85,.84,.83,.84],6:[.83,.82,.83,.84,.83,.82,.84,.83,.82,.83,.84],7:[.84,.83,.84,.83,.82,.83,.84,.83,.84,.83,.84],8:[.86,.85,.84,.85,.84,.83,.84,.85,.84,.85,.86],9:[.85,.84,.85,.84,.83,.84,.85,.84,.83,.84,.85],10:[.85,.84,.85,.84,.83,.84,.83,.84,.85,.84,.85]}
# Boczne bryły skał i ścian; maski uproszczone, wymagają dopracowania przed intensywną paralaksą.
sides={3:([(.0,0),(.10,0),(.11,.17),(.13,.30),(.14,.43),(.16,.58),(.13,.69),(.11,.76),(0,.82)],[(1,0),(.91,0),(.90,.18),(.88,.34),(.86,.52),(.85,.67),(.88,.76),(1,.82)]),8:([(0,0),(.12,0),(.10,.18),(.12,.32),(.10,.48),(.12,.64),(.16,.76),(.12,.82),(0,.86)],[(1,0),(.90,0),(.91,.20),(.89,.38),(.90,.55),(.88,.70),(.85,.80),(1,.86)])}

def mask_poly(size, polys):
 w,h=size; mask=Image.new('L',size,0); d=ImageDraw.Draw(mask)
 for poly in polys: d.polygon([(round(x*w),round(y*h)) for x,y in poly],fill=255)
 return mask.filter(ImageFilter.GaussianBlur(1))

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 for n in range(1,11):
  im=Image.open(SRC/f'{n:02}.jpg').convert('RGBA');w,h=im.size; d=OUT/f'{n:02}'; d.mkdir(exist_ok=True)
  line=[(j/10,y) for j,y in enumerate(tops[n])]; poly=line+[(1,1),(0,1)]
  layers=[('01-podloze.png',mask_poly(im.size,[poly]))]
  if n in sides: layers.append(('02-boczne-skaly.png',mask_poly(im.size,sides[n])))
  for name,mask in layers:
   layer=im.copy();layer.putalpha(mask);layer.save(d/name,optimize=True)
  im.convert('RGB').save(d/'00-tlo-bez-uzupelnienia.jpg',quality=94)
  note=(f'Scena {n:02}: oryginalne wymiary {w} × {h} px. PNG mają przezroczystość i tę samą pozycję co tło. '
        'Podłoże jest pasem, nie osobno wyciętymi kamieniami; granice są przybliżone. '
        'Tło zachowuje obiekty pod wycinkami — NIE zostało uzupełnione po ich usunięciu. '
        'Duże przesunięcia spowodują duplikaty. Uzupełnij tło i oczyść maski przed docelową paralaksą.\n')
  (d/'CZYTAJ.txt').write_text(note,encoding='utf8')
  with zipfile.ZipFile(OUT/f'scena-{n:02}.zip','w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(d.iterdir()):z.write(p,p.name)
  # checkerboard visualization of cut-outs
  checker=Image.new('RGB',im.size); pix=checker.load()
  for y in range(0,h,32):
   for x in range(0,w,32):
    ImageDraw.Draw(checker).rectangle((x,y,x+31,y+31),fill=(68,76,80) if (x//32+y//32)%2 else (113,121,125))
  for _,mask in layers:
   cut=im.copy();cut.putalpha(mask);checker.paste(cut,(0,0),cut)
  checker.thumbnail((896,500),Image.Resampling.LANCZOS);checker.save(OUT/f'podglad-{n:02}.jpg',quality=88)
  print(n,im.size)
if __name__=='__main__':main()
