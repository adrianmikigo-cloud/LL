#!/usr/bin/env python3
"""Restore the point missing at the upper edge of the guard sprite."""
from pathlib import Path
from PIL import Image
import numpy as np
R=Path(__file__).resolve().parent.parent
src=Image.open(R/'docs/pozy-wojownika/straznik.png').convert('RGBA');arr=np.asarray(src);w,h=src.size
margin=200;out=Image.new('RGBA',(w,h+margin));out.alpha_composite(src,(0,margin))
# Extrapolate the existing blade into the new transparent top margin. Its visible tip
# was cropped by the source canvas. Keep original pixels and cross-sectional colours.
line=arr[0,338:367].astype(np.float32);blade=np.zeros((margin,w,4),np.uint8)
for y in range(16,margin):
 u=(y-16)/(margin-16);center=344.5+7.5*u
 # Mostly straight edges; taper smoothly toward a single point in the last 60 pixels.
 factor=min(1.0,max(0,(y-16)/62));half=14*factor
 if half<.5:continue
 for x in range(max(0,int(center-half-1)),min(w,int(center+half+2))):
  pos=(x-(center-half))/(2*half)
  if pos<0 or pos>1:continue
  sx=pos*(len(line)-1);i=int(sx);frac=sx-i;col=line[i]*(1-frac)+line[min(i+1,len(line)-1)]*frac
  blade[y,x]=np.clip(col,0,255).astype('uint8')
out.alpha_composite(Image.fromarray(blade,'RGBA'))
target=R/'docs/poprawiony-miecz-snieg/warstwy/straznik-poprawiony.png';target.parent.mkdir(parents=True,exist_ok=True);out.save(target,optimize=True)
print('Zapisano',target)
