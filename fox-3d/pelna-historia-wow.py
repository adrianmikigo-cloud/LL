#!/usr/bin/env python3
"""Montaż opublikowanych ujęć: ruch lisa, najazd boczny i mimika.
Wymaga imageio-ffmpeg oraz plików źródłowych w docs/.
"""
from pathlib import Path
import subprocess
import imageio_ffmpeg
r=Path(__file__).resolve().parent.parent
ff=imageio_ffmpeg.get_ffmpeg_exe()
# Wszystkie ujęcia mają 24 kl./s. Łączenia zachodzą na siebie przez pół sekundy.
f='''
[0:v]trim=start=0:duration=6.75,setpts=PTS-STARTPTS,setsar=1,fps=24,settb=AVTB[v0];
[1:v]trim=start=0:duration=4,setpts=PTS-STARTPTS,setsar=1,fps=24,settb=AVTB[v1];
[2:v]trim=duration=5.5,setpts=PTS-STARTPTS,scale=864:1536,crop=720:1280:x='144*(1-min(t/5.5,1))':y=128,setsar=1,fps=24,settb=AVTB[v2];
[0:v]trim=start=10.8:duration=10,setpts=PTS-STARTPTS,setsar=1,fps=24,settb=AVTB[v3];
[1:v]trim=start=5:duration=4,setpts=PTS-STARTPTS,setsar=1,fps=24,settb=AVTB[v4];
[0:v]trim=start=21:duration=12,setpts=PTS-STARTPTS,setsar=1,fps=24,settb=AVTB[v5];
[v0][v1]xfade=transition=fade:duration=0.5:offset=6.25[x1];
[x1][v2]xfade=transition=fade:duration=0.5:offset=9.75[x2];
[x2][v3]xfade=transition=fade:duration=0.5:offset=14.75[x3];
[x3][v4]xfade=transition=fade:duration=0.5:offset=24.25[x4];
[x4][v5]xfade=transition=fade:duration=0.5:offset=27.75,format=yuv420p[v];
[3:a]atrim=duration=39.75,asetpts=PTS-STARTPTS,afade=t=out:st=38.5:d=1.25[a]
'''
subprocess.run([ff,'-y','-loglevel','error','-i',str(r/'docs/lisek-historia-dluzsza.mp4'),'-i',str(r/'docs/lisek-rig-stale-tlo-v2.mp4'),'-i',str(r/'docs/lisek-twarz-mrugniecie-wow.mp4'),'-stream_loop','-1','-i',str(r/'docs/lisek-historia-dluzsza.mp4'),'-filter_complex',f,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(r/'docs/lisek-cala-historia-wow.mp4')],check=True)
