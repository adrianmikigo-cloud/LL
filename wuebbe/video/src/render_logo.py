#!/usr/bin/env python3
"""
Wuebbe SIMPLE reels: just the animated logo on a calm photo background.
Variants:
  klasyczne  - parts fade/rise in sequence, gentle breathing, shine sweeps, dust motes
  dynamiczne - parts drop in with bounce + shock rings + particle bursts on landing
  swietlne   - parts light up one by one (glow + turn-on flash), sparkles, light sweep
Logo always from the SVG split into icon / name / tagline. 1080x1920, 10 s, silent.
Usage:
  python3 render_logo.py --trial
  python3 render_logo.py --reel logo-klasyczne|logo-dynamiczne|logo-swietlne|all
"""
import argparse, math, os, subprocess, sys
sys.path.insert(0, "/tmp/pylibs")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import imageio_ffmpeg
import render_advanced as RA
from render_mixed import PhotoSeg

W, H, FPS = RA.W, RA.H, RA.FPS
FRAMES = RA.FRAMES
ROOT, IMG = RA.ROOT, RA.IMG
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CX, CY = 540, 890

def ease_out_bounce(x):
    x = min(1.0, max(0.0, x))
    n1, d1 = 7.5625, 2.75
    if x < 1/d1: return n1*x*x
    if x < 2/d1: x -= 1.5/d1;  return n1*x*x + 0.75
    if x < 2.5/d1: x -= 2.25/d1; return n1*x*x + 0.9375
    x -= 2.625/d1; return n1*x*x + 0.984375

class LogoBase:
    def __init__(self, photo):
        self.photo = PhotoSeg(*photo)
        self.logo = RA.load_logo(RA.WHITE_SVG, 880)
        self.layers = RA.split_layers(self.logo)
        self.halo = RA.make_halo(self.logo, (150, 225, 95), 28, 1.05)
        self.shines = [RA.shine_layer(self.logo, p) for p in np.linspace(0, 1, 25)]
    def shine(self, canvas, t, windows):
        for st, dur in windows:
            if st <= t <= st + dur:
                idx = min(24, int((t-st)/dur*25)); sh = self.shines[idx]
                canvas.paste(sh, (int(CX-sh.width/2), int(CY-sh.height/2)), sh)
    def part_centres(self):
        out = []
        for lay in self.layers:
            bb = lay.split()[3].getbbox()
            out.append((CX + (bb[0]+bb[2])/2 - self.logo.width/2,
                        CY + (bb[1]+bb[3])/2 - self.logo.height/2,
                        CY + bb[3] - self.logo.height/2))
        return out

class Klasyczne(LogoBase):
    def __init__(self):
        super().__init__((os.path.join(IMG, "IMG-20221113-WA0003-1030x685.jpg"), (0.42, 0.40), 0.62, (20, -8)))
        rng = np.random.default_rng(41); n = 120
        self.px = rng.random(n)*W; self.py = rng.random(n)*H
        self.ps = rng.uniform(8, 26, n); self.pp = rng.uniform(0, 6.28, n); self.sz = rng.uniform(1.6, 3.6, n)
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR if hasattr(self, "DUR") else t / 10.0)
        RA.paste_scaled_alpha(canvas, self.halo, CX, CY,
                              (0.16 + 0.05*math.sin(t*1.3)) * RA.smooth(0.3, 1.4, t))
        breath = 1.0 + (0.012*math.sin((t-3.0)*1.4) if t > 3.0 else 0.0)
        for lay, st, dy0 in zip(self.layers, [0.3, 1.1, 1.9], [20, 34, 24]):
            p = RA.smooth(st, st+1.0, t)
            if p > 0:
                RA.paste_scaled_alpha(canvas, lay, CX, CY, p, dy=(1-p)*dy0,
                                      scale=((0.97+0.03*p) * breath))
        self.shine(canvas, t, [(4.0, 1.4), (7.4, 1.4)])
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.px)):
            x = (self.px[i] + math.sin(t*0.5 + self.pp[i])*30) % W
            y = (self.py[i] - t*self.ps[i]) % H
            a = int(70*(0.4 + 0.6*abs(math.sin(t*1.1 + self.pp[i]*2))))
            s = self.sz[i]
            d.ellipse([x-s, y-s, x+s, y+s], fill=(236, 214, 160, a))
        canvas.paste(ov, (0, 0), ov)
        return RA.finish(canvas, f)

class Dynamiczne(LogoBase):
    def __init__(self):
        super().__init__((os.path.join(IMG, "IMG-20221103-WA0083-1-773x1030.jpg"), (0.62, 0.42), 0.78, (-20, -12)))
        self.starts = [0.25, 0.95, 1.65]; self.dur = 0.9; self.drops = [280, 360, 220]
        self.centres = self.part_centres()
        rng = np.random.default_rng(53)
        self.bursts = []
        cols = [(232, 200, 140), (160, 225, 100), (245, 248, 235)]
        for _ in range(3):
            b = []
            for _i in range(90):
                ang = rng.uniform(0, 6.28); sp = rng.uniform(120, 430)
                b.append((math.cos(ang)*sp, math.sin(ang)*sp - 190, rng.uniform(0.65, 0.95),
                          rng.uniform(1.8, 4.4), cols[rng.integers(0, 3)]))
            self.bursts.append(b)
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(min(1.0, t/6.0))
        # shock rings + bursts at landings
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i, st in enumerate(self.starts):
            land = st + self.dur; age = t - land
            ox, oy, oyb = self.centres[i]
            if 0 <= age < 0.9:
                for (delay, rmax, wd, amax) in [(0.0, 300, 7, 190), (0.16, 200, 5, 130)]:
                    a2 = age - delay
                    if a2 >= 0:
                        r = rmax * (1 - math.exp(-a2*3.2)); al = int(amax*math.exp(-a2*3.0))
                        d.ellipse([ox-r*1.25, oy-r*0.62, ox+r*1.25, oy+r*0.62], outline=(230,205,150,al), width=wd)
            if 0 <= age < 1.0:
                for (vx, vy, life, s, col) in self.bursts[i]:
                    if age > life: continue
                    x = ox + vx*age; y = oyb + vy*age + 260*age*age
                    al = int(220*(1-age/life))
                    d.ellipse([x-s, y-s, x+s, y+s], fill=col+(al,))
        canvas.paste(ov, (0, 0), ov)
        RA.paste_scaled_alpha(canvas, self.halo, CX, CY, 0.20 * RA.smooth(1.8, 2.8, t))
        for i, (lay, st) in enumerate(zip(self.layers, self.starts)):
            raw = (t - st) / self.dur
            if raw <= 0: continue
            e = ease_out_bounce(raw)
            dy = -(1-e) * self.drops[i]
            op = RA.smooth(st, st+0.3, t)
            settle = 1.0 + (0.03*math.exp(-(t-(st+self.dur))*4)*math.sin((t-(st+self.dur))*14) if t > st+self.dur else 0.0)
            RA.paste_scaled_alpha(canvas, lay, CX, CY, op, dy=dy, scale=settle)
        self.shine(canvas, t, [(5.2, 1.4), (7.7, 1.2)])
        return RA.finish(canvas, f)

class Swietlne(LogoBase):
    def __init__(self):
        super().__init__((os.path.join(IMG, "IMG-20211016-WA0011-1030x773.jpg"), (0.38, 0.44), 0.88, (16, 8)))
        self.part_halos = [RA.make_halo(lay, (150, 230, 95), 22, 1.06) for lay in self.layers]
        rng = np.random.default_rng(67); n = 150
        ang = rng.random(n)*6.28; rad = (rng.random(n)**0.7)
        self.sx = CX + np.cos(ang)*rad*540; self.sy = CY + np.sin(ang)*rad*560
        self.sp = rng.uniform(0, 6.28, n); self.sf = rng.uniform(1.6, 4.2, n); self.sz = rng.uniform(1.4, 3.4, n)
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / 10.0)
        starts = [0.5, 1.6, 2.7]
        for i, (lay, halo, st) in enumerate(zip(self.layers, self.part_halos, starts)):
            on = RA.smooth(st, st+0.5, t)
            if on <= 0: continue
            flash = math.exp(-(t-st)*2.0) if t >= st else 0.0
            ga = on * (0.24 + 0.42*min(1.0, flash) + 0.05*math.sin(t*3.0 + i*1.7))
            dy = (1-on)*16
            RA.paste_scaled_alpha(canvas, halo, CX, CY, ga, dy=dy)
            RA.paste_scaled_alpha(canvas, lay, CX, CY, on, dy=dy)
        if t > 3.4:
            RA.paste_scaled_alpha(canvas, self.halo, CX, CY, 0.12 + 0.04*math.sin(t*2.2))
        self.shine(canvas, t, [(5.4, 1.4), (7.8, 1.2)])
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.sx)):
            a = int(170 * (max(0.0, math.sin(t*self.sf[i] + self.sp[i])) ** 3))
            if a < 12: continue
            s = self.sz[i]; x, y = float(self.sx[i]), float(self.sy[i])
            d.ellipse([x-s, y-s, x+s, y+s], fill=(255, 240, 190, a))
        canvas.paste(ov, (0, 0), ov)
        return RA.finish(canvas, f)

REELS = {
    "logo-klasyczne": (Klasyczne, "rolka-10s-logo-klasyczne.mp4", "poster-10s-logo-klasyczne.jpg"),
    "logo-dynamiczne": (Dynamiczne, "rolka-10s-logo-dynamiczne.mp4", "poster-10s-logo-dynamiczne.jpg"),
    "logo-swietlne": (Swietlne, "rolka-10s-logo-swietlne.mp4", "poster-10s-logo-swietlne.jpg"),
}

def trial(name):
    cls, _, _ = REELS[name]; r = cls(); os.makedirs("/tmp/qa_logo", exist_ok=True)
    for fr in (20, 60, 105, 180, 270):
        r.frame(fr).save(f"/tmp/qa_logo/{name}_f{fr}.jpg", quality=88)
    print("trial", name, "done")

def render(name):
    cls, mp4, poster = REELS[name]; r = cls()
    out = os.path.join(ROOT, mp4)
    cmd = [FFMPEG, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "25",
           "-preset", "medium", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for f in range(FRAMES):
            if f == 270:
                r.frame(f).save(os.path.join(ROOT, poster), quality=88)
            p.stdin.write(r.frame(f).tobytes())
    finally:
        if p.stdin: p.stdin.close()
    p.wait(); print(name, "rc=", p.returncode, out, os.path.getsize(out))

DUR = 10.0
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reel", default="all", choices=["all", *REELS]); ap.add_argument("--trial", action="store_true")
    a = ap.parse_args()
    for n in (list(REELS) if a.reel == "all" else [a.reel]):
        trial(n) if a.trial else render(n)
