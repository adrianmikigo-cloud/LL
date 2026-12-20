#!/usr/bin/env python3
"""Generate between-poses with bidirectional OpenCV DIS flow (not a 3D or rig model)."""
from pathlib import Path
import cv2,numpy as np
from PIL import Image
R=Path(__file__).resolve().parent.parent;O=R/'docs/plynniejsze-miecze';S=R/'docs/bron-w-strone-widza/warstwy';D=O/'klatki'
W,H=768,432;STEPS=12;cv2.setNumThreads(2)
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def gray(a):
 # Composite over a neutral dark surface ONLY for motion estimation.
 alpha=a[:,:,3:4].astype(np.float32)/255;rgb=a[:,:,:3].astype(np.float32)*alpha+30*(1-alpha)
 return cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_RGB2GRAY)
def warp(a,flow,coef):
 return cv2.remap(a,X-coef*flow[:,:,0],Y-coef*flow[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def interpolate(a,b,fwd,bwd,t):
 # Warp premultiplied RGBA both directions so partly transparent edges don't darken.
 A=a.astype(np.float32)/255;B=b.astype(np.float32)/255
 A[:,:,:3]*=A[:,:,3:4];B[:,:,:3]*=B[:,:,3:4]
 wa=warp(A,fwd,t);wb=warp(B,bwd,1-t)
 # When only one warped source contains the figure, favor that source; retain
 # time-weighted alpha and use normalized premultiplied colors around boundaries.
 out=(1-t)*wa+t*wb;alpha=out[:,:,3:4]
 rgb=np.divide(out[:,:,:3],alpha,out=np.zeros_like(out[:,:,:3]),where=alpha>1e-5)
 return np.clip(np.concatenate([rgb,alpha],axis=2)*255,0,255).astype('uint8')
for who in ('wojownik','straznik'):
 dest=D/who;dest.mkdir(parents=True,exist_ok=True)
 src=[np.array(Image.open(S/f'{who}-{n:02}.png').convert('RGBA').resize((W,H),Image.Resampling.LANCZOS)) for n in range(1,6)]
 dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);counter=0
 for k in range(4):
  a,b=src[k],src[k+1];fwd=dis.calc(gray(a),gray(b),None);bwd=dis.calc(gray(b),gray(a),None)
  for s in range(STEPS):
   frame=a if s==0 else interpolate(a,b,fwd,bwd,s/STEPS)
   Image.fromarray(frame,'RGBA').save(dest/f'{counter:03}.png',optimize=True);counter+=1
  print(who,'para',k+1,'przygotowana',flush=True)
 Image.fromarray(src[-1],'RGBA').save(dest/f'{counter:03}.png',optimize=True)
 print(who,'klatek',counter+1,flush=True)
