#!/usr/bin/env python3
"""Small idle poses and DIS in-between frames with a fixed canvas and alpha."""
from pathlib import Path
import cv2,numpy as np
from PIL import Image
R=Path(__file__).resolve().parent.parent;O=R/'docs/zoom-1080-czekanie';S=O/'zrodla';D=O/'klatki';W,H=768,432;STEPS=12;cv2.setNumThreads(2)
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def key(p):
 a=np.asarray(Image.open(p).convert('RGB').resize((W,H),Image.Resampling.LANCZOS)).astype(np.float32);r,g,b=a[:,:,0],a[:,:,1],a[:,:,2];diff=g-np.maximum(r,b);alpha=np.clip((75-diff)/55,0,1);a[:,:,1]=np.where(alpha<.99,np.minimum(g,np.maximum(r,b)+8),g)
 rgba=np.dstack((a.astype('uint8'),(alpha*255).astype('uint8')));rgba[:,:,3]=cv2.GaussianBlur(cv2.erode(rgba[:,:,3],np.ones((3,3),np.uint8)),(3,3),.45);return rgba
def gray(a):
 alpha=a[:,:,3:4].astype(np.float32)/255;rgb=a[:,:,:3].astype(np.float32)*alpha+30*(1-alpha);return cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_RGB2GRAY)
def warp(a,flow,k):return cv2.remap(a,X-k*flow[:,:,0],Y-k*flow[:,:,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def interpolate(a,b,forward,back,t):
 A=a.astype(np.float32)/255;B=b.astype(np.float32)/255;A[:,:,:3]*=A[:,:,3:4];B[:,:,:3]*=B[:,:,3:4];wa=warp(A,forward,t);wb=warp(B,back,1-t);out=(1-t)*wa+t*wb;alpha=out[:,:,3:4];rgb=np.divide(out[:,:,:3],alpha,out=np.zeros_like(out[:,:,:3]),where=alpha>1e-5);return np.clip(np.concatenate([rgb,alpha],axis=2)*255,0,255).astype('uint8')
for who in ('wojownik','straznik'):
 source=[key(S/f'{who}-{n:02}.png') for n in range(1,5)];dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
 for mode,index in (('oddech',1),('spojrzenie',2),('ciezar',3)):
  dest=D/who/mode;dest.mkdir(parents=True,exist_ok=True);a,b=source[0],source[index];forward=dis.calc(gray(a),gray(b),None);back=dis.calc(gray(b),gray(a),None)
  for i in range(STEPS+1):Image.fromarray(a if i==0 else b if i==STEPS else interpolate(a,b,forward,back,i/STEPS),'RGBA').save(dest/f'{i:02}.png',optimize=True)
  print(who,mode,STEPS+1,'klatek',flush=True)
