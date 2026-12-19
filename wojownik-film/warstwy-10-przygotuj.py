#!/usr/bin/env python3
"""Tworzy przybliżone wycinki pierwszego planu i wypełnia okolice krawędzi.
Wycinki są ręcznie określone wielokątami na ilustracjach 1600x900.
"""
from pathlib import Path
import cv2,numpy as np
root=Path(__file__).resolve().parent.parent
out=root/'wojownik-film/warstwy-10';out.mkdir(exist_ok=True)
polys={
1:[[(0,280),(130,370),(230,520),(380,720),(565,900),(0,900)]],
2:[[(0,490),(80,500),(175,760),(355,900),(0,900)],[(1600,310),(1510,330),(1440,780),(1270,900),(1600,900)]],
3:[[(1600,465),(1450,477),(1280,520),(1150,483),(1140,420),(1060,365),(1020,340),(1070,275),(1040,168),(960,105),(895,90),(820,105),(765,95),(710,150),(710,240),(745,300),(765,350),(800,420),(770,490),(750,560),(775,900),(1600,900)]],
4:[[(1600,0),(1320,0),(1240,30),(1210,100),(1230,200),(1270,240),(1190,300),(1160,390),(1170,490),(1120,600),(1060,900),(1600,900)]],
5:[[(440,90),(510,90),(550,120),(710,230),(710,0),(1600,0),(1600,900),(690,900),(650,800),(710,470),(640,360),(560,290),(450,180)]],
6:[[(0,0),(460,0),(430,150),(350,410),(300,620),(450,700),(600,900),(0,900)]],
7:[[(1010,90),(1100,90),(1170,120),(1210,250),(1290,275),(1350,350),(1390,470),(1430,650),(1410,900),(965,900),(975,760),(1030,650),(1030,520),(1040,410),(1030,320),(1000,245)]],
8:[[(0,0),(200,0),(215,520),(365,660),(640,900),(0,900)]],
9:[[(575,515),(655,510),(950,500),(1040,545),(1060,630),(1040,900),(585,900)],[(810,285),(842,320),(850,390),(818,475),(786,425),(781,340)]],
10:[[(150,0),(445,0),(500,120),(500,230),(470,390),(435,550),(390,900),(0,900),(0,640)],[(1600,0),(1375,0),(1330,150),(1340,400),(1380,650),(1600,900)]]
}
for i in range(1,11):
 im=cv2.imread(str(root/f'docs/wojownik-10-ujec/{i:02}.jpg')); mask=np.zeros(im.shape[:2],np.uint8)
 for pts in polys[i]:cv2.fillPoly(mask,[np.array(pts,np.int32)],255)
 mask=cv2.GaussianBlur(mask,(7,7),1.5)
 layer=np.dstack((im,mask));cv2.imwrite(str(out/f'{i:02}-front.png'),layer)
 # Przy małych przesunięciach odsłaniają się tylko okolice krawędzi maski.
 binary=np.where(mask>127,255,0).astype('uint8');dil=cv2.dilate(binary,np.ones((19,19),np.uint8));ero=cv2.erode(binary,np.ones((19,19),np.uint8));ring=cv2.subtract(dil,ero)
 bg=cv2.inpaint(im,ring,8,cv2.INPAINT_TELEA)
 cv2.imwrite(str(out/f'{i:02}-tlo.jpg'),bg,[cv2.IMWRITE_JPEG_QUALITY,94])
 print(i, int((binary>0).sum()))
