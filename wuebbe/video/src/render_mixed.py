#!/usr/bin/env python3
"""
Wuebbe mixed reels: background alternates real photo <-> coded graphic effect.
Timeline (10 s): Photo A -> ripple transition -> graphic effect -> ripple back ->
Photo B (final poster frame). Logo (white, from SVG split into icon/name/tagline)
stays in the safe centre throughout; tagline appears over the graphic beat.
Usage:
  python3 render_mixed.py --trial
  python3 render_mixed.py --reel mix-sloje|mix-swiatlo|mix-czasteczki|all
"""
import argparse, math, os, subprocess, sys
sys.path.insert(0, "/tmp/pylibs")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import imageio_ffmpeg
import render_advanced as RA

W, H, FPS, DUR = RA.W, RA.H, RA.FPS, RA.DUR
FRAMES = RA.FRAMES
ROOT = RA.ROOT; IMG = RA.IMG
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CX, CY = 540, 880

# ------------------------------------------------------------ photo prep
def photo_canvas(path, focal=(0.5, 0.5), brightness=0.65, blur=1.1):
    """Cover-crop to 1440x2560 around focal point, grade, centre-darken for logo."""
    TW, TH = 1440, 2560
    im = Image.open(path).convert("RGB")
    scale = max(TW / im.width, TH / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.BICUBIC)
    fx = min(max(focal[0] * nw - TW / 2, 0), nw - TW)
    fy = min(max(focal[1] * nh - TH / 2, 0), nh - TH)
    im = im.crop((int(fx), int(fy), int(fx) + TW, int(fy) + TH))
    im = ImageEnhance.Brightness(im).enhance(brightness)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.05)
    im = im.filter(ImageFilter.GaussianBlur(blur))
    arr = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32)
    d = (((xx - TW/2) / (TW*0.52)) ** 2 + ((yy - TH*0.46) / (TH*0.30)) ** 2)
    arr *= (1 - 0.50 * np.exp(-d * 1.6))[..., None]          # logo readability zone
    vb = np.clip((yy - TH*0.86) / (TH*0.14), 0, 1) * 0.30    # bottom gradient
    arr *= (1 - vb)[..., None]
    tb = np.clip((TH*0.12 - yy) / (TH*0.12), 0, 1) * 0.22    # top gradient
    arr *= (1 - tb)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

class PhotoSeg:
    def __init__(self, path, focal, brightness, pan=(0, 0)):
        self.canvas = photo_canvas(path, focal, brightness)
        self.pan = pan
    def frame(self, prog):
        cw, ch = self.canvas.size
        wz = cw * (1.0 - 0.14 * min(1.0, max(0.0, prog)))     # slow push-in
        wh = wz * H / W
        cx = cw / 2 + self.pan[0] * prog
        cy = ch / 2 + self.pan[1] * prog
        x0 = min(max(cx - wz/2, 0), cw - wz); y0 = min(max(cy - wh/2, 0), ch - wh)
        crop = self.canvas.crop((int(x0), int(y0), int(x0+wz), int(y0+wh)))
        return crop.resize((W, H), Image.BICUBIC)

# ------------------------------------------------------------ transitions
def ripple(base, top, radius, glow=(235, 200, 130)):
    """Reveal `top` inside a soft-edged circle of given radius over `base`."""
    if radius <= 1:
        return base
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([CX-radius, CY-radius, CX+radius, CY+radius], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(26))
    out = base.copy()
    out.paste(top, (0, 0), mask)
    if 40 < radius < 1350:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
        for k, (rr, ww, aa) in enumerate([(radius, 10, 95), (radius+16, 5, 60), (max(1.0, radius-14), 4, 45)]):
            dd.ellipse([CX-rr, CY-rr, CX+rr, CY+rr], outline=glow + (aa,), width=ww)
        out.paste(ov, (0, 0), ov)
    return out

def ease_io(x):
    x = min(1.0, max(0.0, x)); return x*x*(3-2*x)

# ------------------------------------------------------------ graphics
class RingsGraphic:
    def __init__(self):
        self.base = RA.wood_base()
        rng = np.random.default_rng(11); n = 650
        self.px = rng.random(n)*W; self.py = rng.random(n)*H
        self.ps = rng.uniform(42, 135, n); self.pp = rng.uniform(0, 6.28, n)
        self.pf = rng.uniform(0.5, 1.6, n); self.pa = rng.uniform(18, 70, n); self.sz = rng.uniform(1.5, 4.2, n)
    def frame(self, lt, gt):
        canvas = self.base.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for k in range(4):
            r = ((gt*215 + k*430) % 1250)
            if r > 30:
                a = int((1-r/1250)*105)
                d.ellipse([CX-r, CY-r*0.94, CX+r, CY+r*0.94], outline=(238,198,128,a), width=5)
                d.ellipse([CX-r*0.72, CY-r*0.68, CX+r*0.72, CY+r*0.68], outline=(238,198,128,max(0,a-35)), width=2)
        canvas.paste(ov, (0, 0), ov)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.px)):
            y = (self.py[i] + self.ps[i]*gt) % H
            x = self.px[i] + math.sin(gt*self.pf[i] + self.pp[i])*26
            a = int(self.pa[i]*(0.55 + 0.45*math.sin(gt*2.3 + self.pp[i]*3)))
            s = self.sz[i]
            d.ellipse([x-s, y-s, x+s, y+s], fill=(236,204,146,max(0,a)))
        canvas.paste(ov, (0, 0), ov)
        return canvas

class RaysGraphic:
    """Dark forest dawn graphic (white-logo friendly): pines, shafts, fog."""
    def __init__(self):
        base = RA.sky_base()
        arr = np.asarray(base.convert("RGB")).astype(np.float32) * 0.62
        self.base = Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).convert("RGBA")
        self.far = RA.pine_tile(1500, 560, 30, 240, 430, (30,64,44,255), 41, dip_center=750)
        self.mid = RA.pine_tile(1700, 680, 36, 320, 560, (18,48,32,255), 43, dip_center=850)
        near = Image.new("RGBA", (W+160, 980), (0,0,0,0)); d = ImageDraw.Draw(near)
        rng = np.random.default_rng(9)
        for x in list(range(10,250,58)) + list(range(930,1180,62)):
            RA.pine(d, x, 950, rng.uniform(420,640), (7,24,16,255))
        d.rectangle([0,950,W+160,980], fill=(7,24,16,255))
        self.near = near
        self.fogs = [(RA.fog_sprite(820,160,85), 1160, 0.5), (RA.fog_sprite(900,180,100), 1360, 0.32), (RA.fog_sprite(760,150,115), 1630, 0.65)]
        self.dark_centre = RA.radial_glow(540, 880, 540, 540, (0,0,0), 165)
        rng = np.random.default_rng(23); n = 240
        self.px = rng.random(n)*W; self.py = rng.random(n)*H
        self.ps = rng.uniform(6,26,n); self.pp = rng.uniform(0,6.28,n); self.sz = rng.uniform(1.6,3.4,n)
    def frame(self, lt, gt):
        canvas = self.base.copy()
        canvas.paste(self.far, (int(-210-lt*9), 1180), self.far)
        canvas.paste(self.mid, (int(-320-lt*18), 1340), self.mid)
        canvas.paste(self.dark_centre, (0,0), self.dark_centre)
        for spr, fy, sp in self.fogs[:2]:
            canvas.paste(spr, (int(140 + math.sin(gt*sp)*90 - spr.width/2 + 130), fy), spr)
        ov = Image.new("RGBA", (W,H), (0,0,0,0)); d = ImageDraw.Draw(ov)
        sx, sy = 235, 615
        for k in range(5):
            ang = math.radians(38 + k*13 + math.sin(gt*0.35+k)*3.5)
            L = 1500; wd = 46+k*14
            ex, ey = sx+math.cos(ang)*L, sy+math.sin(ang)*L
            pxv, pyv = -math.sin(ang)*wd, math.cos(ang)*wd
            a = int(30 + 18*math.sin(gt*0.8+k*1.7))
            d.polygon([(sx,sy),(ex-pxv,ey-pyv),(ex+pxv,ey+pyv)], fill=(255,222,155,max(0,a)))
        canvas.paste(ov,(0,0),ov)
        canvas.paste(self.near, (-80+int(math.sin(gt*0.5)*5), 1080), self.near)
        spr, fy, sp = self.fogs[2]
        canvas.paste(spr, (int(120+math.cos(gt*sp)*70), fy), spr)
        ov = Image.new("RGBA", (W,H), (0,0,0,0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.px)):
            x = (self.px[i] + gt*self.ps[i]*2.2) % W
            y = (self.py[i] + math.sin(gt*0.7+self.pp[i])*22 + gt*self.ps[i]*0.4) % H
            a = int(80*(0.4+0.6*abs(math.sin(gt*1.4+self.pp[i]*2))))
            s = self.sz[i]
            d.ellipse([x-s,y-s,x+s,y+s], fill=(255,226,160,a))
        canvas.paste(ov,(0,0),ov)
        return canvas

class ParticlesGraphic:
    """Dark vortex of thousands of coded particles swirling around the logo zone."""
    def __init__(self):
        yy = np.arange(H, dtype=np.float32)[:,None,None]
        top = np.array([5,16,11],np.float32); bot = np.array([12,34,20],np.float32)
        img = top + (bot-top)*(yy/H)
        img = np.repeat(img, W, axis=1)
        self.base = Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert("RGBA")
        glow = RA.radial_glow(CX, CY, 520, 520, (70,120,60), 70)
        self.base.paste(glow,(0,0),glow)
        rng = np.random.default_rng(71); n = 1500
        self.rb = 340 + (rng.random(n)**1.5)*760
        self.a0 = rng.random(n)*6.283
        self.sign = np.where(rng.random(n) < 0.82, 1.0, -1.0)
        self.ph = rng.random(n)*6.283
        self.sz = rng.uniform(1.4, 4.0, n)
        self.tw = rng.uniform(0.7, 2.6, n)
        pick = rng.random(n)
        self.col = np.where(pick[:,None] < 0.5, np.array([150,220,90]),
                    np.where(pick[:,None] < 0.8, np.array([230,200,140]), np.array([240,244,230])))
    def frame(self, lt, gt):
        canvas = self.base.copy()
        ov = Image.new("RGBA", (W,H), (0,0,0,0)); d = ImageDraw.Draw(ov)
        speed = self.sign * (26.0/np.maximum(self.rb,1.0) + 0.10)   # inner swirls faster
        ang = self.a0 + speed*lt
        rad = self.rb + np.sin(gt*0.6 + self.ph)*20
        xs = CX + np.cos(ang)*rad
        ys = CY + np.sin(ang)*rad*0.96
        tw = 0.45 + 0.55*np.abs(np.sin(gt*self.tw + self.ph*2))
        for i in range(len(xs)):
            x, y = float(xs[i]), float(ys[i])
            if not (-10 < x < W+10 and -10 < y < H+10): continue
            a = int(150*tw[i]); s = float(self.sz[i])
            c = self.col[i]
            d.ellipse([x-s,y-s,x+s,y+s], fill=(int(c[0]),int(c[1]),int(c[2]),a))
        canvas.paste(ov,(0,0),ov)
        return canvas

# ------------------------------------------------------------ mixed reel
class MixedReel:
    halo_color = (150,225,95)
    def __init__(self, photo_a, photo_b, graphic):
        self.pa = PhotoSeg(*photo_a)
        self.pb = PhotoSeg(*photo_b)
        self.gr = graphic
        self.logo = RA.load_logo(RA.WHITE_SVG, 860)
        self.layers = RA.split_layers(self.logo)
        self.halo = RA.make_halo(self.logo, self.halo_color, 28, 1.05)
        self.shines = [RA.shine_layer(self.logo, p) for p in np.linspace(0,1,25)]
    def background(self, t):
        if t < 3.0:
            return self.pa.frame(t/3.0)
        if t < 3.9:
            r = 1400 * ease_io((t-3.0)/0.9)
            return ripple(self.pa.frame(1.0), self.gr.frame(t-3.0, t), r)
        if t < 6.3:
            return self.gr.frame(t-3.9, t)
        if t < 7.2:
            r = 1400 * (1 - ease_io((t-6.3)/0.9))
            if r <= 1:
                return self.pb.frame(0.0)
            return ripple(self.pb.frame((t-6.3)/2.8), self.gr.frame(t-6.3, t), r)
        return self.pb.frame((t-7.2)/2.8)
    def frame(self, f):
        t = f / FPS
        canvas = self.background(t).copy()
        halo_p = (0.30 + 0.12*math.sin(t*1.6)) * RA.smooth(0.45, 1.3, t)
        RA.paste_scaled_alpha(canvas, self.halo, CX, CY, halo_p)
        starts = [0.45, 1.35, 4.3]      # icon, name on photo; tagline over graphic
        for i, (lay, st) in enumerate(zip(self.layers, starts)):
            p = RA.smooth(st, st+0.9, t)
            if p > 0:
                RA.paste_scaled_alpha(canvas, lay, CX, CY, p, dy=(1-p)*36, scale=0.97+0.03*p)
        if 8.0 <= t <= 9.5:
            idx = min(24, int((t-8.0)/1.5*25)); sh = self.shines[idx]
            canvas.paste(sh, (int(CX-sh.width/2), int(CY-sh.height/2)), sh)
        return RA.finish(canvas, f)

def make(name):
    if name == "mix-sloje":
        return MixedReel(
            (os.path.join(IMG,"IMG-20221103-WA0083-1-773x1030.jpg"), (0.62,0.42), 0.78, (-30,-20)),
            (os.path.join(IMG,"IMG-20221113-WA0003-1030x685.jpg"), (0.42,0.40), 0.62, (30,-10)),
            RingsGraphic()), "rolka-10s-mix-sloje.mp4", "poster-10s-mix-sloje.jpg"
    if name == "mix-swiatlo":
        return MixedReel(
            (os.path.join(IMG,"IMG-20211016-WA0011-1030x773.jpg"), (0.38,0.44), 0.88, (20,10)),
            (os.path.join(IMG,"IMG-20220204-WA0041-Kopie-1030x773.jpg"), (0.55,0.44), 0.60, (-25,0)),
            RaysGraphic()), "rolka-10s-mix-swiatlo.mp4", "poster-10s-mix-swiatlo.jpg"
    return MixedReel(
        (os.path.join(IMG,"Wuebbe-GmbH-1500x630.jpg"), (0.66,0.48), 0.70, (25,-15)),
        (os.path.join(IMG,"Titelbild-min.jpg"), (0.50,0.44), 0.66, (-20,0)),
        ParticlesGraphic()), "rolka-10s-mix-czasteczki.mp4", "poster-10s-mix-czasteczki.jpg"

REELS = ["mix-sloje","mix-swiatlo","mix-czasteczki"]

def trial(name):
    r,_,_ = make(name); os.makedirs("/tmp/qa_mixed", exist_ok=True)
    for fr in (30,105,150,200,270):
        r.frame(fr).save(f"/tmp/qa_mixed/{name}_f{fr}.jpg", quality=88)
    print("trial", name, "done")

def render(name):
    r, mp4, poster = make(name)
    out = os.path.join(ROOT, mp4)
    cmd = [FFMPEG,"-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
           "-i","-","-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","25",
           "-preset","medium","-movflags","+faststart",out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for f in range(FRAMES):
            if f == 270:
                r.frame(f).save(os.path.join(ROOT, poster), quality=88)
            p.stdin.write(r.frame(f).tobytes())
    finally:
        if p.stdin: p.stdin.close()
    p.wait(); print(name, "rc=", p.returncode, out, os.path.getsize(out))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reel", default="all", choices=["all",*REELS]); ap.add_argument("--trial", action="store_true")
    a = ap.parse_args()
    for n in (REELS if a.reel=="all" else [a.reel]):
        trial(n) if a.trial else render(n)
