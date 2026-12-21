#!/usr/bin/env python3
"""3D camera test: projected stone meshes with 2D character and background planes."""
from pathlib import Path
import math, subprocess, sys
import numpy as np, cv2
from PIL import Image
import imageio_ffmpeg
R=Path(__file__).resolve().parent.parent; O=R/'docs/test-obrot-3d'; O.mkdir(parents=True,exist_ok=True)
W,H=960,540; FPS=30; DURATION=14; F=810.; cv2.setNumThreads(2)
background=cv2.imread(str(R/'docs/zoom-od-przodu/zrodla/02-dalszy-plan.png'))
# The distant illustration is slightly softer than the character planes.
background=cv2.GaussianBlur(background,(0,0),2.2)
rng=np.random.default_rng(3021)
noise=rng.normal(0,1.2,(12,H,W)).astype(np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2
vignette=(1-.14*np.clip(r,0,1))[:,:,None]
fogbase=cv2.GaussianBlur(rng.random((H//3,W//3),dtype=np.float32),(0,0),9)
fogbase=cv2.normalize(fogbase,None,0,1,cv2.NORM_MINMAX)
fogbase=cv2.resize(fogbase,(W,H),interpolation=cv2.INTER_CUBIC)
def atmosphere(out,t,cam):
 # Rendered behind figures: a soft drifting veil and a dim glow near the gate.
 pos=project([(0,1.9,13.0)],cam)[0]; gx,gy=pos
 glow=np.exp(-(((xx-gx)/210)**2+((yy-gy)/125)**2)*1.8)*.055
 band=np.exp(-((yy-(H*.61))/(H*.19))**2)*.075
 mist=np.roll(fogbase,int(t*2),axis=1)*band
 a=np.clip(glow+mist,0,.11)[:,:,None]
 return np.uint8(out.astype(np.float32)*(1-a)+np.array([150,153,143],np.float32)*a)
def actor(name):
 a=cv2.imread(str(O/name),cv2.IMREAD_UNCHANGED); alpha=a[:,:,3]; y,x=np.where(alpha>4); a=a[y.min():y.max()+1,x.min():x.max()+1];return a
hero=actor('04-straznik-kadr-01.png'); other=actor('03-wojownik-kadr-01.png')

def ease(t): t=max(0,min(1,t));return t*t*(3-2*t)
def camera(t):
 p=ease(t/8); q=ease((t-7)/7)
 pos=np.array([q*1.15,1.55,-6+11.0*p+1.7*q]); target=np.array([0.,1.58,10.]); v=target-pos;v=v/np.linalg.norm(v); right=np.cross([0.,1.,0.],v);right=right/np.linalg.norm(right);up=np.cross(v,right)
 return pos,right,up,v

def project(p,cam):
 pos,right,up,v=cam;pts=np.asarray(p,dtype=float)-pos;z=pts@v
 return np.stack([W/2+F*(pts@right)/z,H/2-F*(pts@up)/z],axis=1).astype('float32')
def clipped(pts,cam):
 pos,_,_,forward=cam; points=[np.asarray(p,dtype=float) for p in pts]; result=[]; near=.22
 for a,b in zip(points,points[1:]+points[:1]):
  da=float((a-pos)@forward)-near;db=float((b-pos)@forward)-near
  if da>=0: result.append(a)
  if (da>=0)!=(db>=0):result.append(a+(b-a)*(da/(da-db)))
 return result
def polygon(out,pts,col,cam):
 pts=clipped(pts,cam)
 if len(pts)<3:return
 p=project(pts,cam);cv2.fillConvexPoly(out,np.int32(p),col,cv2.LINE_AA)
def line(out,pts,col,width,cam):
 pos,_,_,forward=cam;a,b=(np.asarray(p,dtype=float) for p in pts);da=(a-pos)@forward-.22;db=(b-pos)@forward-.22
 if da<0 and db<0:return
 if da<0:a=a+(b-a)*(da/(da-db))
 elif db<0:b=b+(a-b)*(db/(db-da))
 p=project([a,b],cam);cv2.polylines(out,[np.int32(p)],False,col,width,cv2.LINE_AA)
def box(out,x0,x1,y0,y1,z0,z1,cam):
 # front, side and top are true world-space surfaces; subdued light from above
 polygon(out,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(69,64,51),cam)
 side=x1 if x0<0 else x0
 polygon(out,[(side,y0,z0),(side,y0,z1),(side,y1,z1),(side,y1,z0)],(55,49,37),cam)
 polygon(out,[(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],(95,91,76),cam)
 for y in np.arange(y0+.38,y1,.38):
  line(out,[(x0,y,z0-.002),(x1,y,z0-.002)],(32,42,47),1,cam)
  k=int((y-y0)/.38); x=(x0+x1)/2+(.12 if k%2 else -.12)
  line(out,[(x,y,z0-.003),(x,min(y+.38,y1),z0-.003)],(36,46,50),1,cam)

def plane(out,img,verts,cam,alpha=False):
 h,w=img.shape[:2];dst=project(verts,cam);src=np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]);M=cv2.getPerspectiveTransform(src,dst)
 if not alpha:
  warped=cv2.warpPerspective(img,M,(W,H));mask=cv2.warpPerspective(np.full((h,w),255,np.uint8),M,(W,H));out[mask>0]=warped[mask>0]
 else:
  # Crop projected work to screen, preserve alpha and avoid seams.
  warp=cv2.warpPerspective(img,M,(W,H)); a=warp[:,:,3:4].astype(np.float32)/255.;out[:]=np.uint8(warp[:,:,:3]*a+out*(1-a))
def draw(t):
 cam=camera(t);out=np.zeros((H,W,3),np.uint8);out[:]=(28,37,42)
 # The painted backdrop is a vertical world-space plane, not a complete 3D environment.
 plane(out,background,[(-24,15,24),(24,15,24),(24,-12,24),(-24,-12,24)],cam)
 # A physical tessellated floor: real perspective changes during the camera move.
 polygon(out,[(-14,0,-5.8),(14,0,-5.8),(14,0,23),(-14,0,23)],(71,65,52),cam)
 for zi in np.arange(22,-5.8,-.8):
  iz=int(zi*10); offset=.45 if iz%2 else 0
  for xi in np.arange(-12,12,1.0):
   x=xi+offset; shade=int((math.sin(x*13+zi*24)*.5+.5)*8)
   polygon(out,[(x+.018,.006,zi),(x+.98,.006,zi),(x+.98,.006,zi-.78),(x+.018,.006,zi-.78)],(65+shade,60+shade,48+shade),cam)
 # Far architecture and gate, drawn from back to front.
 for x0,x1 in [(-3.25,-2.62),(2.62,3.25)]:box(out,x0,x1,0,4.5,13.0,13.8,cam)
 box(out,-3.25,3.25,4.0,4.55,13.0,13.8,cam)
 out=atmosphere(out,t,cam)
 # Flat illustrated characters, deliberately disclosed in the description.
 for img,x,z in [(other,-1.75,10.6),(hero,0.,10.)]:
  height=1.95;width=height*img.shape[1]/img.shape[0];plane(out,img,[(x-width/2,height,z),(x+width/2,height,z),(x+width/2,0,z),(x-width/2,0,z)],cam,True)
 # Near stone supports provide an unmistakable foreground parallax cue.
 for x0,x1 in [(-4.0,-3.25),(3.25,4.0)]:box(out,x0,x1,0,5.0,7.2,7.8,cam)
 # Gentle cool grade, restrained vignette and fine temporal grain.
 graded=out.astype(np.float32)*np.array([1.035,1.00,.965],np.float32)
 graded=graded*vignette+noise[int(t*FPS)%len(noise)][:,:,None]
 return np.clip(graded,0,255).astype(np.uint8)
if '--preview' in sys.argv:
 sheet=np.zeros((H*2,W*2,3),np.uint8)
 for i,t in enumerate([0,5,9,13.9]):
  im=draw(t);cv2.putText(im,f'{t:.1f} s',(20,35),cv2.FONT_HERSHEY_SIMPLEX,.8,(240,240,240),2,cv2.LINE_AA);sheet[(i//2)*H:(i//2+1)*H,(i%2)*W:(i%2+1)*W]=im
 cv2.imwrite('/tmp/test-obrot-3d-filmowy.jpg',sheet)
else:
 ff=imageio_ffmpeg.get_ffmpeg_exe();tmp=O/'obraz-filmowy-bez-dzwieku.mp4'
 p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(tmp)],stdin=subprocess.PIPE)
 for i in range(FPS*DURATION):
  p.stdin.write(draw(i/FPS).tobytes())
  if i%90==0:print(f'{i}/{FPS*DURATION}',flush=True)
 p.stdin.close();assert p.wait()==0
 subprocess.run([ff,'-y','-loglevel','error','-i',str(tmp),'-i','/tmp/pixabay-akhet-176525.mp3','-t',str(DURATION),'-map','0:v','-map','1:a','-af','volume=0.55,afade=t=in:st=0:d=1,afade=t=out:st=12:d=2','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',str(O/'test-obrot-3d-filmowy.mp4')],check=True);tmp.unlink()
