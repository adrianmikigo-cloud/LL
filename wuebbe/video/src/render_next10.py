#!/usr/bin/env python3
"""
Wuebbe next-10 reels (v2 series, on real photos) - coded frame by frame.
Correction list applied everywhere: rain/drops/sparks/particles SMALL and
natural (1-3 px, depth layers, low alpha), refined cutouts, more advanced
light/camera, calm timing curve (action from 1st second, poster hold at end).

103 Deszcz v2: night wheel loader, two depth layers of fine rain streaks,
tiny lens drops that grow and occasionally slide, small ground ripples,
drifting mist; logo assembles gently, rain eases off for the poster hold.

Usage:
  python3 render_next10.py --reel deszcz103 --trial
  python3 render_next10.py --reel deszcz103
"""
import argparse, math, os, subprocess, sys
sys.path.insert(0, "/tmp/pylibs")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import imageio_ffmpeg
import render_advanced as RA

W, H, FPS = RA.W, RA.H, RA.FPS
DUR = 9
FRAMES = FPS * DUR
ROOT = RA.ROOT; IMG = RA.IMG
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CX, CY = 540, 880

# ------------------------------------------------------------ photo prep
def photo_canvas(path, focal=(0.5, 0.5), brightness=0.9, blur=0.8, centre_dark=0.46):
    """Cover-crop to 1440x2560 around focal, cool cinematic grade,
    soft centre-darken so the white logo stays readable."""
    TW, TH = 1440, 2560
    im = Image.open(path).convert("RGB")
    scale = max(TW / im.width, TH / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.BICUBIC)
    fx = min(max(focal[0] * nw - TW / 2, 0), nw - TW)
    fy = min(max(focal[1] * nh - TH / 2, 0), nh - TH)
    im = im.crop((int(fx), int(fy), int(fx) + TW, int(fy) + TH))
    im = ImageEnhance.Brightness(im).enhance(brightness)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(0.96)          # slightly cool/desaturated
    im = im.filter(ImageFilter.GaussianBlur(blur))
    arr = np.asarray(im).astype(np.float32)
    # cool blue-grey wash in shadows
    lum = (arr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255.0
    arr *= (np.array([0.92, 1.0, 1.10], np.float32) * (1 - lum[..., None])
            + np.array([1.02, 1.0, 0.96], np.float32) * lum[..., None])
    yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32)
    d = (((xx - TW/2) / (TW*0.54)) ** 2 + ((yy - TH*0.45) / (TH*0.31)) ** 2)
    arr *= (1 - centre_dark * np.exp(-d * 1.7))[..., None]
    vb = np.clip((yy - TH*0.85) / (TH*0.15), 0, 1) * 0.34
    arr *= (1 - vb)[..., None]
    tb = np.clip((TH*0.12 - yy) / (TH*0.12), 0, 1) * 0.26
    arr *= (1 - tb)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

def push_crop(canvas, prog, push=0.07):
    cw, ch = canvas.size
    wz = cw * (1.0 - push * prog)
    wh = wz * H / W
    x0 = (cw - wz) / 2
    y0 = (ch - wh) / 2
    crop = canvas.crop((int(x0), int(y0), int(x0 + wz), int(y0 + wh)))
    return crop.resize((W, H), Image.BICUBIC)

class PhotoPush:
    """Slow, calm push-in over the whole reel (7% total)."""
    def __init__(self, path, focal, brightness, centre_dark=0.46, blur=0.8, push=0.07):
        self.canvas = photo_canvas(path, focal, brightness, blur=blur, centre_dark=centre_dark)
        self.push = push
    def frame(self, prog):
        return push_crop(self.canvas, prog, self.push)

def ease_io(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

# ------------------------------------------------------------ 103 rain v2
class Rain103:
    def __init__(self):
        self.photo = PhotoPush(
            os.path.join(IMG, "IMG-20211016-WA0011-1030x773.jpg"),
            focal=(0.50, 0.47), brightness=0.92)
        self.logo = RA.load_logo(RA.WHITE_SVG, 860)
        self.layers = RA.split_layers(self.logo)
        self.halo = RA.make_halo(self.logo, (150, 225, 95), 28, 1.05)
        self.shines = [RA.shine_layer(self.logo, p) for p in np.linspace(0, 1, 25)]
        rng = np.random.default_rng(103)
        # far rain: thin 1px streaks, soft alpha
        self.far = []
        for _ in range(260):
            self.far.append((rng.random() * (W + 300) - 150, rng.random() * (H + 200),
                             rng.uniform(750, 1050), rng.uniform(16, 38),
                             rng.uniform(-120, -70), int(rng.uniform(42, 95))))
        # near rain: slightly longer, still only 1-2px wide
        self.near = []
        for _ in range(85):
            self.near.append((rng.random() * (W + 300) - 150, rng.random() * (H + 200),
                              rng.uniform(1150, 1500), rng.uniform(42, 82),
                              rng.uniform(-230, -150), int(rng.uniform(70, 125)),
                              rng.choice([1, 1, 2])))
        # tiny lens drops: grow slowly, some slide down a wet trail
        self.drops = []
        for _ in range(46):
            self.drops.append(dict(
                x=rng.uniform(40, W - 40), y=rng.uniform(60, H - 260),
                r0=rng.uniform(1.2, 2.6), grow=rng.uniform(0.10, 0.38),
                slide_t=rng.uniform(2.5, 8.0) if rng.random() < 0.45 else 99.0,
                sv=rng.uniform(0.5, 1.3)))
        # small ground ripples in the lower part of frame
        self.ripples = []
        for _ in range(44):
            self.ripples.append((rng.uniform(30, W - 30), rng.uniform(1330, 1840),
                                 rng.uniform(7, 15), rng.uniform(0.85, 1.7),
                                 rng.uniform(0, 2.0)))
        # drifting mist sprites low in frame
        self.mists = [(RA.fog_sprite(760, 140, 62), rng.uniform(1180, 1500), rng.uniform(0.25, 0.5), rng.uniform(0, 6.28)),
                      (RA.fog_sprite(900, 170, 52), rng.uniform(1420, 1680), rng.uniform(0.18, 0.4), rng.uniform(0, 6.28))]
        # tiny airborne wet dust (1-2.5 px only)
        n = 120
        self.mx = rng.random(n) * W; self.my = rng.random(n) * H
        self.msp = rng.uniform(12, 55, n); self.mph = rng.random(n) * 6.28
        self.msz = rng.uniform(0.8, 2.2, n); self.mal = rng.uniform(22, 70, n)

    @staticmethod
    def intensity(t):
        """Rain present from frame 1, full until ~6s, eases to a calm poster hold."""
        up = 0.38 + 0.62 * RA.smooth(0.0, 1.4, t)
        down = 1.0 - 0.82 * RA.smooth(5.9, 7.6, t)
        return up * down

    def _rain(self, d, layer, inten, t, warm=False):
        n = int(len(layer) * inten)
        for (x0, y0, v, ln, wind, a, *rest) in layer[:n]:
            wd = int(rest[0]) if rest else 1
            y = (y0 + v * t) % (H + ln + 40) - 20
            x = (x0 + wind * t) % (W + 320) - 160
            mag = math.hypot(wind, v)
            ex, ey = x - wind / mag * ln, y - ln * v / mag
            aa = int(a * (0.75 + 0.25 * math.sin(t * 3.1 + x0 * 0.013)))
            col = (210, 224, 238, aa)
            d.line([(x, y), (ex, ey)], fill=col, width=wd)

    def frame(self, f):
        t = f / FPS
        inten = self.intensity(t)
        canvas = self.photo.frame(t / DUR)
        # low mist behind the logo zone
        for spr, my, sp, ph in self.mists:
            mx = int(W / 2 - spr.width / 2 + math.sin(t * sp + ph) * 110)
            canvas.paste(spr, (mx, int(my)), spr)
        # far rain + ground ripples
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        self._rain(d, self.far, inten, t)
        for (rx, ry, rmax, dur, off) in self.ripples:
            age = ((t + off) % dur) / dur
            r = 2 + age * rmax
            a = int((1 - age) * 95 * inten)
            if a > 4:
                d.ellipse([rx - r, ry - r * 0.36, rx + r, ry + r * 0.36],
                          outline=(205, 222, 236, a), width=1)
        canvas.paste(ov, (0, 0), ov)
        # near rain (in front of photo, behind logo)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        self._rain(d, self.near, inten, t)
        canvas.paste(ov, (0, 0), ov)
        # halo + logo assembly (icon -> name -> tagline)
        halo_p = (0.30 + 0.10 * math.sin(t * 1.5)) * RA.smooth(0.4, 1.4, t)
        RA.paste_scaled_alpha(canvas, self.halo, CX, CY, halo_p)
        for lay, st in zip(self.layers, [0.55, 1.35, 2.15]):
            p = RA.smooth(st, st + 0.9, t)
            if p > 0:
                RA.paste_scaled_alpha(canvas, lay, CX, CY, p,
                                      dy=(1 - p) * 30, scale=0.97 + 0.03 * p)
        # one gentle shine once the logo is complete
        if 5.6 <= t <= 7.0:
            idx = min(24, int((t - 5.6) / 1.4 * 25)); sh = self.shines[idx]
            canvas.paste(sh, (int(CX - sh.width / 2), int(CY - sh.height / 2)), sh)
        # lens drops in front (tiny, subtle) with occasional slides
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for dr in self.drops:
            x, y = dr["x"], dr["y"]
            r = dr["r0"] + dr["grow"] * t
            slid = 0.0
            if t > dr["slide_t"]:
                dt = t - dr["slide_t"]
                slid = 26 * dt * dt * dr["sv"]
                r = max(1.4, r - slid * 0.006)
                trail_a = int(max(0, 70 - slid * 0.35))
                if trail_a > 3 and slid > 4:
                    d.line([(x, y), (x + math.sin(x) * 3, y + min(slid, 120))],
                           fill=(200, 220, 236, trail_a), width=max(1, int(r * 0.7)))
            if r > 6.5:   # drops never grow big
                r = 6.5
            y2 = y + slid
            d.ellipse([x - r, y2 - r, x + r, y2 + r], fill=(205, 224, 240, 42),
                      outline=(225, 238, 248, 95), width=1)
            hr = max(0.7, r * 0.34)
            d.ellipse([x - r * 0.42 - hr, y2 - r * 0.42 - hr, x - r * 0.42 + hr, y2 - r * 0.42 + hr],
                      fill=(255, 255, 255, 150))
        canvas.paste(ov, (0, 0), ov)
        # tiny drifting wet dust
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.mx)):
            x = (self.mx[i] - t * self.msp[i] * 0.6) % W
            y = (self.my[i] + math.sin(t * 0.8 + self.mph[i]) * 18 + t * self.msp[i] * 0.18) % H
            s = float(self.msz[i])
            d.ellipse([x - s, y - s, x + s, y + s],
                      fill=(215, 230, 242, int(self.mal[i] * (0.4 + 0.6 * inten))))
        canvas.paste(ov, (0, 0), ov)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ shared base (104-112)
def effect_env(t, floor=0.15):
    up = floor + (1 - floor) * RA.smooth(0.0, 1.2, t)
    down = 1.0 - (1 - floor) * RA.smooth(5.9, 7.6, t)
    return up * down

def sstep(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)

class PhotoReelBase:
    def __init__(self, imgfile, focal, brightness=0.9, centre_dark=0.46, blur=0.8, push=0.07):
        self.photo = PhotoPush(os.path.join(IMG, imgfile), focal=focal, brightness=brightness,
                               centre_dark=centre_dark, blur=blur, push=push)
        self.logo = RA.load_logo(RA.WHITE_SVG, 860)
        self.layers = RA.split_layers(self.logo)
        self.halo = RA.make_halo(self.logo, (150, 225, 95), 28, 1.05)
        self.shines = [RA.shine_layer(self.logo, p) for p in np.linspace(0, 1, 25)]
    def draw_logo(self, canvas, t, starts=(0.55, 1.35, 2.15), shine=(5.6, 7.0)):
        halo_p = (0.30 + 0.10 * math.sin(t * 1.5)) * RA.smooth(0.4, 1.4, t)
        RA.paste_scaled_alpha(canvas, self.halo, CX, CY, halo_p)
        for lay, st in zip(self.layers, starts):
            p = RA.smooth(st, st + 0.9, t)
            if p > 0:
                RA.paste_scaled_alpha(canvas, lay, CX, CY, p, dy=(1 - p) * 30, scale=0.97 + 0.03 * p)
        if shine[0] <= t <= shine[1]:
            idx = min(24, int((t - shine[0]) / (shine[1] - shine[0]) * 25)); sh = self.shines[idx]
            canvas.paste(sh, (int(CX - sh.width / 2), int(CY - sh.height / 2)), sh)

# ------------------------------------------------------------ 104 glebia v2
class Glebia104(PhotoReelBase):
    """Depth of field instead of a hard cutout: focus band pulls from the far
    trees onto the excavator; everything else softens with a feathered blend."""
    def __init__(self):
        super().__init__("IMG-20221103-WA0083-1-773x1030.jpg", focal=(0.50, 0.46),
                         brightness=0.95, blur=0.7)
        self.photo_blur = PhotoPush(os.path.join(IMG, "IMG-20221103-WA0083-1-773x1030.jpg"),
                                    focal=(0.50, 0.46), brightness=0.95, blur=16.0, centre_dark=0.46)
        self.yy = (np.arange(H, dtype=np.float32) / H)[:, None, None]
        rng = np.random.default_rng(104); n = 90
        self.dx_ = rng.random(n) * W; self.dy_ = rng.random(n) * H
        self.dsz = rng.uniform(0.8, 2.0, n); self.dph = rng.random(n) * 6.28
    def frame(self, f):
        t = f / FPS; prog = t / DUR
        sharp = np.asarray(self.photo.frame(prog)).astype(np.float32)
        blurred = np.asarray(self.photo_blur.frame(prog)).astype(np.float32)
        fy = 0.30 + 0.18 * ease_io(RA.smooth(0.4, 3.2, t)) + 0.012 * math.sin(t * 0.9) * RA.smooth(3.2, 4.0, t)
        dist = np.abs(self.yy - fy)
        w = sstep((dist - 0.15) / 0.32) * 0.92 * (0.45 + 0.55 * RA.smooth(0.2, 1.6, t))
        arr = sharp * (1 - w) + blurred * w
        canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.dx_)):
            x = self.dx_[i] + math.sin(t * 0.7 + self.dph[i]) * 14
            y = self.dy_[i] + math.cos(t * 0.5 + self.dph[i] * 2) * 10
            if abs(y / H - fy) < 0.14:
                s = float(self.dsz[i])
                d.ellipse([x - s, y - s, x + s, y + s], fill=(240, 244, 230, 70))
        canvas.paste(ov, (0, 0), ov)
        self.draw_logo(canvas, t)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 105 kondensacja v2
class Kondensacja105(PhotoReelBase):
    """Fogged cab glass: fine noise fog + micro-droplets; an elliptical wipe
    clears from the centre and reveals the assembled logo."""
    def __init__(self):
        super().__init__("IMG-20211016-WA0011-1030x773.jpg", focal=(0.52, 0.44),
                         brightness=0.98, blur=1.3, centre_dark=0.30)
        rng = np.random.default_rng(105)
        small = Image.fromarray((rng.random((480, 270)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(9))
        noise = np.asarray(small).astype(np.float32) / 255.0
        yy = (np.arange(H, dtype=np.float32) / H)[:, None]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        edge = np.clip(np.sqrt(((xx - CX) / 620.0) ** 2 + ((yy - CY) / 1050.0) ** 2), 0, 1.4)
        self.fog_alpha = (82 + 72 * noise) * (0.72 + 0.42 * edge) * (1.18 - 0.62 * (yy / H))
        self.fog_alpha = np.clip(self.fog_alpha, 0, 178).astype(np.float32)
        n = 800
        self.px = rng.random(n) * W; self.py = rng.random(n) * H
        self.pr = rng.uniform(0.8, 2.0, n); self.pg = rng.uniform(0.10, 0.30, n)
        self.pa = rng.uniform(60, 145, n); self.pph = rng.random(n) * 6.28
        self.sliders = [(rng.uniform(80, W - 80), rng.uniform(120, 700), rng.uniform(3.0, 7.0), rng.uniform(0.5, 1.2))
                        for _ in range(9)]
    def _wipe(self, t):
        p = ease_io(RA.smooth(0.9, 4.2, t))
        rx = 170 + 570 * p; ry = rx * 1.22
        return rx, ry, CY + 30 * p
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR)
        self.draw_logo(canvas, t, starts=(0.5, 1.1, 1.7))
        rx, ry, wcy = self._wipe(t)
        mask = Image.new("L", (W, H), 0); md = ImageDraw.Draw(mask)
        md.ellipse([CX - rx, wcy - ry, CX + rx, wcy + ry], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(42))
        m = np.asarray(mask).astype(np.float32) / 255.0
        alpha = (self.fog_alpha * (1 - 0.90 * m[..., None][:, :, 0])).astype(np.uint8)
        fog = np.zeros((H, W, 4), np.uint8)
        fog[:, :, 0], fog[:, :, 1], fog[:, :, 2] = 205, 221, 233
        fog[:, :, 3] = alpha
        fogim = Image.fromarray(fog, "RGBA")
        canvas.paste(fogim, (0, 0), fogim)
        # micro-droplets living in the remaining fog
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.px)):
            x, y = float(self.px[i]), float(self.py[i])
            q = ((x - CX) / rx) ** 2 + ((y - wcy) / ry) ** 2
            if q < 1.15:
                continue
            r = min(2.6, self.pr[i] + self.pg[i] * t)
            a = int(self.pa[i] * (0.6 + 0.4 * math.sin(t * 1.7 + self.pph[i])))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(232, 242, 250, max(0, a)))
            hr = max(0.6, r * 0.35)
            d.ellipse([x - r * 0.4 - hr, y - r * 0.4 - hr, x - r * 0.4 + hr, y - r * 0.4 + hr],
                      fill=(255, 255, 255, 130))
        for (sx, sy, st0, sv) in self.sliders:
            if t > st0:
                dt = t - st0; slid = 30 * dt * dt * sv
                y = sy + slid; r = 2.4
                if y < H - 40:
                    d.line([(sx, sy), (sx + math.sin(sx) * 3, y)], fill=(215, 232, 244, 60), width=2)
                    d.ellipse([sx - r, y - r, sx + r, y + r], fill=(230, 242, 250, 150),
                              outline=(245, 250, 255, 130), width=1)
        canvas.paste(ov, (0, 0), ov)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 106 kontur v2
class Kontur106(PhotoReelBase):
    """Glowing contour traced from the photo's own strong edges: hidden-card
    style reveal sweeps the machine, then settles to a calm outline."""
    def __init__(self):
        super().__init__("Titelbild-2-1500x430.jpg", focal=(0.63, 0.50), brightness=0.92, blur=1.1)
        small = self.photo.canvas.convert("L").resize((720, 1280), Image.BICUBIC)
        small = small.filter(ImageFilter.GaussianBlur(1.6))
        a = np.asarray(small).astype(np.float32)
        gx = np.gradient(a, axis=1); gy = np.gradient(a, axis=0)
        mag = np.hypot(gx, gy)
        magim = Image.fromarray(np.clip(mag * 3.0, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
        mag = np.asarray(magim).astype(np.float32)
        hi = np.percentile(mag, 98.5); lo = np.percentile(mag, 92.0)
        alpha = np.clip((mag - lo) / max(1.0, hi - lo), 0, 1) * 215
        eim = Image.fromarray(alpha.astype(np.uint8), "L").resize((W, H), Image.BICUBIC)
        self.edge_alpha = np.asarray(eim).astype(np.float32)
        self.xx = np.arange(W, dtype=np.float32)[None, :]
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR)
        sweep = -120 + (W + 360) * ease_io(RA.smooth(0.8, 4.1, t))
        revealed = sstep((sweep - self.xx) / 170.0)
        band = np.exp(-(((self.xx - sweep) / 95.0) ** 2))
        alpha = self.edge_alpha * (0.22 + 0.78 * revealed + 0.55 * band)
        alpha *= RA.smooth(0.3, 1.2, t) * (1 - 0.42 * RA.smooth(6.0, 7.6, t))
        arr = np.zeros((H, W, 4), np.uint8)
        arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = 175, 242, 150
        arr[:, :, 3] = np.clip(alpha, 0, 240).astype(np.uint8)
        ov = Image.fromarray(arr, "RGBA")
        glow = ov.filter(ImageFilter.GaussianBlur(7))
        canvas.paste(glow, (0, 0), glow)
        canvas.paste(ov, (0, 0), ov)
        self.draw_logo(canvas, t)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 107 iskry v2
class Iskry107(PhotoReelBase):
    """Fine sparks (1-2 px cores) from the cutting head: analytic ballistic
    paths with one soft bounce, colour cooling orange -> red, faint smoke."""
    OX, OY = 410, 1535
    GY = OY + 150
    def __init__(self):
        super().__init__("Titelbild-min.jpg", focal=(0.46, 0.54), brightness=0.88, blur=0.9)
        rng = np.random.default_rng(107); n = 115
        self.life = rng.uniform(0.5, 1.05, n); self.off = rng.random(n) * 2.0
        self.vx = rng.uniform(-300, 300, n); self.vy = rng.uniform(110, 430, n)
        self.sz = rng.uniform(0.9, 1.9, n)
        self.smoke = [(rng.uniform(-70, 110), rng.uniform(0, 3.0), rng.uniform(2.6, 4.4)) for _ in range(13)]
        self.smoke_spr = RA.fog_sprite(210, 110, 90)
    def _pos(self, i, age):
        vx, vy = float(self.vx[i]), float(self.vy[i]); g = 950.0
        thit = (-vy + math.sqrt(vy * vy + 4 * 475 * (self.GY - self.OY))) / 950.0
        if age <= thit:
            return (self.OX + vx * age, self.OY + vy * age + 475 * age * age)
        a2 = age - thit; vh = vy + g * thit
        y = self.GY - (vh * a2 - 475 * a2 * a2) * 0.46
        return (self.OX + vx * age, max(self.OY, y))
    @staticmethod
    def _cool(frac):
        if frac < 0.5:
            k = frac * 2; return (255, int(226 - 106 * k), int(160 - 120 * k))
        k = (frac - 0.5) * 2; return (int(255 - 95 * k), int(120 - 80 * k), int(40 - 20 * k))
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR)
        env = effect_env(t, floor=0.30)
        for (dx, off, life) in self.smoke:
            age = (t + off) % life; fr = age / life
            spr = self.smoke_spr
            RA.paste_scaled_alpha(canvas, spr, self.OX + dx + math.sin(t * 0.8 + off) * 24,
                                  self.OY - 30 - age * 52, (1 - fr) * 0.16 * env, scale=0.7 + fr * 0.9)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        # hot core glow at the cut point
        d.ellipse([self.OX - 7, self.OY - 7, self.OX + 7, self.OY + 7], fill=(255, 196, 110, int(150 * env)))
        for i in range(len(self.life)):
            life = float(self.life[i]); age = (t + float(self.off[i])) % life; fr = age / life
            x, y = self._pos(i, age)
            if not (0 < x < W and 0 < y < H):
                continue
            px, py = self._pos(i, max(0.0, age - 0.035)) if age > 0.035 else (x, y)
            c = self._cool(fr)
            a = int((215 * (1 - fr) + 35) * env)
            d.line([(px, py), (x, y)], fill=c + (max(0, a - 70),), width=1)
            s = float(self.sz[i]) * (1 - 0.4 * fr)
            d.ellipse([x - s, y - s, x + s, y + s], fill=c + (a,))
        canvas.paste(ov, (0, 0), ov)
        self.draw_logo(canvas, t)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 108 reflektor v2
class Reflektor108(PhotoReelBase):
    """Volumetric headlight cone from the loader lamp: soft cone, dust motes
    (1-2 px) drifting inside the beam, beam slowly settles onto the logo."""
    OX, OY = 705, 410
    def __init__(self):
        super().__init__("IMG-20211016-WA0011-1030x773.jpg", focal=(0.47, 0.45),
                         brightness=0.86, blur=0.9, centre_dark=0.40)
        self.base_ang = math.atan2(CY - self.OY, CX - self.OX)
        rng = np.random.default_rng(108); n = 170
        self.ms = rng.random(n) * 1500; self.mv = rng.uniform(25, 85, n)
        self.ml = (rng.random(n) * 2 - 1); self.msz = rng.uniform(0.8, 2.3, n)
        self.mtw = rng.random(n) * 6.28
    def _beam(self, t):
        damp = 1 - RA.smooth(4.8, 7.2, t)
        ang = self.base_ang + math.sin(t * 0.5) * 0.17 * damp
        return ang
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR)
        ang = self._beam(t)
        L = 1500; hw = math.tan(math.radians(13.5)) * L
        ex, ey = self.OX + math.cos(ang) * L, self.OY + math.sin(ang) * L
        pxv, pyv = -math.sin(ang), math.cos(ang)
        env = 0.35 + 0.65 * RA.smooth(0.0, 1.0, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.polygon([(self.OX, self.OY), (ex - pxv * hw, ey - pyv * hw), (ex + pxv * hw, ey + pyv * hw)],
                  fill=(255, 238, 195, int(58 * env)))
        d.polygon([(self.OX, self.OY),
                   (ex - pxv * hw * 0.52, ey - pyv * hw * 0.52), (ex + pxv * hw * 0.52, ey + pyv * hw * 0.52)],
                  fill=(255, 246, 214, int(68 * env)))
        d.ellipse([ex - 210, ey - 90, ex + 210, ey + 90], fill=(255, 240, 200, int(34 * env)))
        ovb = ov.filter(ImageFilter.GaussianBlur(16))
        canvas.paste(ovb, (0, 0), ovb)
        # dust motes inside the beam
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        ca, sa = math.cos(ang), math.sin(ang)
        for i in range(len(self.ms)):
            s = (float(self.ms[i]) + float(self.mv[i]) * t) % 1500
            lat = float(self.ml[i]) * math.tan(math.radians(13.5)) * s
            x = self.OX + ca * s - sa * lat; y = self.OY + sa * s + ca * lat
            if not (0 < x < W and 0 < y < H):
                continue
            a = int((105 * (1 - abs(float(self.ml[i])) * 0.55) * (0.5 + 0.5 * math.sin(t * 2.2 + float(self.mtw[i])) + 0.4)) * env)
            sz = float(self.msz[i])
            d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(255, 242, 205, max(0, min(150, a))))
        canvas.paste(ov, (0, 0), ov)
        self.draw_logo(canvas, t)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 109 kompas v2
class Kompas109(PhotoReelBase):
    """Glass compass over the log stack: damped needle swings and settles
    pointing up at the logo; fine 1-2 px ticks, soft glass highlight."""
    CCX, CCY, RR = 540, 1435, 168
    def __init__(self):
        super().__init__("Wuebbe-GmbH-1500x630.jpg", focal=(0.44, 0.50), brightness=0.88, blur=0.9)
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR)
        self.draw_logo(canvas, t)
        p = ease_io(RA.smooth(0.3, 1.2, t))
        R = self.RR * (0.82 + 0.18 * p)
        cx, cy = self.CCX, self.CCY
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        aa = int(205 * p)
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(9, 16, 12, aa))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(225, 238, 222, int(235 * p)), width=5)
        d.ellipse([cx - R + 9, cy - R + 9, cx + R - 9, cy + R - 9], outline=(140, 165, 135, int(110 * p)), width=2)
        for k in range(24):
            a = math.radians(k * 15)
            major = (k % 6 == 0)
            r0 = R - (24 if major else 15); r1 = R - 9
            col = (160, 225, 105, int(220 * p)) if k == 0 else (235, 245, 230, int(150 * p))
            d.line([(cx + math.sin(a) * r0, cy - math.cos(a) * r0),
                    (cx + math.sin(a) * r1, cy - math.cos(a) * r1)], fill=col, width=3 if major else 2)
        theta = 2.55 * math.exp(-0.42 * t) * math.cos(2.5 * t) + 0.035 * math.sin(t * 1.3) * RA.smooth(4.5, 6.0, t)
        dxv, dyv = math.sin(theta), -math.cos(theta)
        pxv, pyv = math.cos(theta), math.sin(theta)
        Ln, Lt = R * 0.80, R * 0.30
        tip = (cx + dxv * Ln, cy + dyv * Ln); tail = (cx - dxv * Lt, cy - dyv * Lt)
        wdt = 11
        d.polygon([tip, (cx + pxv * wdt, cy + pyv * wdt), (cx - pxv * wdt, cy - pyv * wdt)],
                  fill=(150, 225, 95, int(240 * p)))
        d.polygon([tail, (cx - pxv * wdt, cy - pyv * wdt), (cx + pxv * wdt, cy + pyv * wdt)],
                  fill=(248, 242, 222, int(240 * p)))
        d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(205, 220, 200, int(245 * p)))
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(30, 48, 34, int(245 * p)))
        d.arc([cx - R + 26, cy - R + 26, cx + R - 26, cy + R - 26], start=185, end=295,
              fill=(255, 255, 255, int(105 * p)), width=5)
        canvas.paste(ov, (0, 0), ov)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 110 zlota godzina v2
class Zlota110(PhotoReelBase):
    """Golden hour over the field: warm sun glow, faint rotating rays and
    tiny pollen (1-3 px) at mixed depths; calm poster hold."""
    SX, SY = 828, 305
    def __init__(self):
        super().__init__("IMG-20220621-WA0121-1030x685.jpg", focal=(0.46, 0.50),
                         brightness=0.97, blur=0.8, centre_dark=0.42)
        self.sun = RA.radial_glow(self.SX, self.SY, 430, 430, (255, 214, 140), 185)
        rng = np.random.default_rng(110); n = 240
        self.px = rng.random(n) * W; self.py = rng.random(n) * H
        self.psp = rng.uniform(14, 62, n); self.pph = rng.random(n) * 6.28
        self.psz = rng.uniform(0.8, 2.6, n); self.pal = rng.uniform(35, 125, n)
        pick = rng.random(n)
        self.pcol = np.where(pick[:, None] < 0.7, np.array([255, 228, 170]),
                             np.where(pick[:, None] < 0.9, np.array([245, 248, 235]), np.array([214, 238, 170])))
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR)
        warm = Image.new("RGBA", (W, H), (255, 206, 142, 26))
        canvas.paste(warm, (0, 0), warm)
        RA.paste_scaled_alpha(canvas, self.sun, CX, CY,
                              0.72 + 0.10 * math.sin(t * 0.8) * RA.smooth(0.5, 2.0, t))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for k in range(4):
            ang = math.radians(128 + k * 17 + math.sin(t * 0.3 + k * 1.4) * 3.0)
            L = 1450; wd = 34 + k * 12
            ex, ey = self.SX + math.cos(ang) * L, self.SY + math.sin(ang) * L
            pxv, pyv = -math.sin(ang) * wd, math.cos(ang) * wd
            a = int(30 + 11 * math.sin(t * 0.7 + k * 1.9))
            d.polygon([(self.SX, self.SY), (ex - pxv, ey - pyv), (ex + pxv, ey + pyv)],
                      fill=(255, 226, 165, max(0, a)))
        ovb = ov.filter(ImageFilter.GaussianBlur(14))
        canvas.paste(ovb, (0, 0), ovb)
        self.draw_logo(canvas, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        env = effect_env(t, floor=0.45)
        for i in range(len(self.px)):
            x = (float(self.px[i]) + float(self.psp[i]) * t * 0.8) % W
            y = (float(self.py[i]) + math.sin(t * 0.8 + float(self.pph[i])) * 16 + float(self.psp[i]) * t * 0.30) % H
            s = float(self.psz[i])
            a = int(float(self.pal[i]) * (0.45 + 0.55 * abs(math.sin(t * 1.5 + float(self.pph[i]) * 2))) * env)
            c = self.pcol[i]
            d.ellipse([x - s, y - s, x + s, y + s], fill=(int(c[0]), int(c[1]), int(c[2]), max(0, a)))
        canvas.paste(ov, (0, 0), ov)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 111 pryzmat v2
class Pryzmat111(PhotoReelBase):
    """Subtle prism instead of a strong rainbow: faint spectral bands in the
    mist behind the logo + tiny glints (1-2 px) sparkling on the water."""
    def __init__(self):
        super().__init__("Titelbild-5-1500x430.jpg", focal=(0.50, 0.48), brightness=0.90, blur=0.9)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        cols = [(255, 90, 90), (255, 165, 70), (255, 225, 120), (150, 230, 120), (90, 180, 255), (130, 120, 255), (200, 120, 255)]
        cyy = 2440
        for i, c in enumerate(cols):
            r = 1168 + i * 17
            d.ellipse([540 - r, cyy - r, 540 + r, cyy + r], outline=c + (54,), width=14)
        self.arcs = ov.filter(ImageFilter.GaussianBlur(22))
        rng = np.random.default_rng(111); n = 150
        self.gx = rng.random(n) * W; self.gy = rng.uniform(1140, 1870, n)
        self.gl = rng.uniform(4, 15, n); self.gp = rng.random(n) * 6.28; self.gf = rng.uniform(0.8, 2.2, n)
        pick = rng.random(n)
        self.gcol = np.where(pick[:, None] < 0.6, np.array([235, 246, 255]),
                             np.where(pick[:, None] < 0.8, np.array([255, 242, 205]), np.array([220, 250, 220])))
        self.mist = RA.fog_sprite(900, 170, 58)
    def frame(self, f):
        t = f / FPS
        canvas = self.photo.frame(t / DUR)
        arc_p = RA.smooth(2.2, 4.6, t) * (1 - 0.74 * RA.smooth(6.0, 7.8, t))
        if arc_p > 0.01:
            RA.paste_scaled_alpha(canvas, self.arcs, CX, CY, arc_p)
        mx = int(W / 2 - self.mist.width / 2 + math.sin(t * 0.4) * 90)
        canvas.paste(self.mist, (mx, 1200), self.mist)
        self.draw_logo(canvas, t)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        env = effect_env(t, floor=0.5)
        for i in range(len(self.gx)):
            x, ln = float(self.gx[i]), float(self.gl[i])
            a = int(125 * abs(math.sin(t * float(self.gf[i]) + float(self.gp[i]))) * env)
            if a < 12:
                continue
            c = self.gcol[i]
            d.line([(x - ln / 2, float(self.gy[i])), (x + ln / 2, float(self.gy[i]))],
                   fill=(int(c[0]), int(c[1]), int(c[2]), a), width=1)
        canvas.paste(ov, (0, 0), ov)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ 112 predkosc v2
class Predkosc112(PhotoReelBase):
    """Speed: radial motion blur at the frame edges only (centre and logo
    stay sharp), smooth accel/decel envelope, fine horizontal streaks."""
    def __init__(self):
        super().__init__("IMG-20210416-WA0107-1030x773.jpg", focal=(0.50, 0.50),
                         brightness=0.90, blur=0.8)
        arr = np.asarray(self.photo.canvas).astype(np.float32)
        acc = np.zeros_like(arr)
        for dx in (-36, -24, -12, 0, 12, 24, 36):
            acc += np.roll(arr, dx, axis=1)
        self.blur_canvas = Image.fromarray(np.clip(acc / 7.0, 0, 255).astype(np.uint8), "RGBA")
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - CX) / 650.0) ** 2 + ((yy - CY) / 780.0) ** 2)
        self.wgt = sstep((r - 0.36) / 0.58)
        rng = np.random.default_rng(112); n = 100
        self.sx = rng.random(n) * (W + 300) - 150; self.sy = rng.random(n) * H
        self.sv = rng.uniform(650, 1350, n); self.sl = rng.uniform(38, 105, n)
        self.sa = rng.uniform(30, 85, n)
    def frame(self, f):
        t = f / FPS; prog = t / DUR
        s = RA.smooth(0.7, 2.4, t) * (1 - RA.smooth(4.8, 6.9, t))
        sharp = np.asarray(self.photo.frame(prog)).astype(np.float32)
        if s > 0.01:
            blurred = np.asarray(push_crop(self.blur_canvas, prog, self.photo.push)).astype(np.float32)
            w = (self.wgt * s)[..., None]
            arr = sharp * (1 - w) + blurred * w
            canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
        else:
            canvas = Image.fromarray(sharp.astype(np.uint8), "RGBA")
        if s > 0.02:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            for i in range(len(self.sx)):
                x = (float(self.sx[i]) + float(self.sv[i]) * t) % (W + 320) - 160
                if abs(x - CX) < 320:
                    continue
                ln = float(self.sl[i]); y = float(self.sy[i])
                a = int(float(self.sa[i]) * s)
                d.line([(x, y), (x + ln, y + ln * 0.02)], fill=(235, 242, 250, a), width=1)
            canvas.paste(ov, (0, 0), ov)
        self.draw_logo(canvas, t)
        return RA.finish(canvas, f)

# ------------------------------------------------------------ driver
REELS = {
    "deszcz103": (Rain103, "rolka-103-deszcz-v2.mp4", "poster-103-deszcz-v2.jpg", 23),
    "glebia104": (Glebia104, "rolka-104-glebia-v2.mp4", "poster-104-glebia-v2.jpg", 25),
    "kondensacja105": (Kondensacja105, "rolka-105-kondensacja-v2.mp4", "poster-105-kondensacja-v2.jpg", 25),
    "kontur106": (Kontur106, "rolka-106-kontur-v2.mp4", "poster-106-kontur-v2.jpg", 25),
    "iskry107": (Iskry107, "rolka-107-iskry-v2.mp4", "poster-107-iskry-v2.jpg", 25),
    "reflektor108": (Reflektor108, "rolka-108-reflektor-v2.mp4", "poster-108-reflektor-v2.jpg", 25),
    "kompas109": (Kompas109, "rolka-109-kompas-v2.mp4", "poster-109-kompas-v2.jpg", 25),
    "zlota110": (Zlota110, "rolka-110-zlota-godzina-v2.mp4", "poster-110-zlota-godzina-v2.jpg", 25),
    "pryzmat111": (Pryzmat111, "rolka-111-pryzmat-v2.mp4", "poster-111-pryzmat-v2.jpg", 25),
    "predkosc112": (Predkosc112, "rolka-112-predkosc-v2.mp4", "poster-112-predkosc-v2.jpg", 25),
}

def trial(name):
    cls = REELS[name][0]
    r = cls(); os.makedirs("/tmp/qa_next10", exist_ok=True)
    for fr in (15, 60, 120, 200, 269):
        r.frame(fr).save(f"/tmp/qa_next10/{name}_f{fr}.jpg", quality=90)
    sheet = Image.new("RGB", (5 * 300, 540), "white")
    for i, fr in enumerate((15, 60, 120, 200, 269)):
        im = Image.open(f"/tmp/qa_next10/{name}_f{fr}.jpg").resize((300, 533))
        sheet.paste(im, (i * 300, 0))
    sheet.save(f"/tmp/qa_next10/{name}_sheet.jpg", quality=90)
    print("trial", name, "done")

def render(name):
    cls, mp4, poster, crf = REELS[name]
    r = cls()
    out = os.path.join(ROOT, mp4)
    cmd = [FFMPEG, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(crf),
           "-preset", "medium", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for f in range(FRAMES):
            if f == 260:
                r.frame(f).save(os.path.join(ROOT, poster), quality=90)
            p.stdin.write(r.frame(f).tobytes())
    finally:
        if p.stdin: p.stdin.close()
    p.wait(); print(name, "rc=", p.returncode, out, os.path.getsize(out))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reel", default="deszcz103", choices=["all", *REELS])
    ap.add_argument("--trial", action="store_true")
    a = ap.parse_args()
    for n in (list(REELS) if a.reel == "all" else [a.reel]):
        trial(n) if a.trial else render(n)
