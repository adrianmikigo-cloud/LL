#!/usr/bin/env python3
"""
Wuebbe advanced reels - coded frame by frame (30 fps), logo only from SVG.
Reels: sloje (wood rings + sawdust), domino (logs), swit (forest dawn).
No sound. Last frames work as posters. Logo stays in the safe central zone.
Usage:
  python3 render_advanced.py --reel sloje --trial
  python3 render_advanced.py --reel all
"""
import argparse, io, math, os, subprocess, sys
sys.path.insert(0, "/tmp/pylibs")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import resvg_py
import imageio_ffmpeg

W, H, FPS, DUR = 1080, 1920, 30, 10
FRAMES = FPS * DUR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # wuebbe/video
IMG = os.path.join(os.path.dirname(ROOT), "img")
WHITE_SVG = os.path.join(IMG, "Logo_Wuebbe_weiss.svg")
DARK_SVG = os.path.join(IMG, "Logo_Wuebbe.svg")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

# ---------------------------------------------------------------- helpers
def load_logo(path, width):
    png = resvg_py.svg_to_bytes(svg_path=path, width=width)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    bbox = im.split()[3].getbbox()
    if bbox:
        pad = 12
        x0 = max(0, bbox[0]-pad); y0 = max(0, bbox[1]-pad)
        x1 = min(im.width, bbox[2]+pad); y1 = min(im.height, bbox[3]+pad)
        im = im.crop((x0, y0, x1, y1))
    return im

def split_layers(img):
    """Split logo into 3 horizontal parts at real whitespace gaps:
    icon (incl. umlaut dots) | WUEBBE name | tagline strip."""
    h, w = img.height, img.width
    alpha = np.asarray(img)[:, :, 3].astype(np.float32)
    rowsum = alpha.sum(axis=1)
    sm = np.convolve(rowsum, np.ones(7), mode="same")
    def find_split(lo_f, hi_f):
        lo, hi = max(2, int(h*lo_f)), min(h-2, int(h*hi_f))
        return lo + int(np.argmin(sm[lo:hi]))
    s1 = find_split(0.35, 0.65)   # gap below icon, above name
    s2 = find_split(0.72, 0.97)   # gap below name, above tagline
    if s2 <= s1 + 8:
        s1, s2 = int(h*0.55), int(h*0.87)
    yy = np.arange(h, dtype=np.float32)[:, None]
    def ss(a, b):
        return np.clip((yy - a) / max(1.0, b - a), 0, 1)
    m1 = 1 - ss(s1 - 7, s1 + 7)
    m2 = ss(s1 - 7, s1 + 7) * (1 - ss(s2 - 7, s2 + 7))
    m3 = ss(s2 - 7, s2 + 7)
    arr = np.asarray(img).astype(np.float32)
    layers = []
    for m in (m1, m2, m3):
        a = arr.copy()
        a[:, :, 3] = np.clip(a[:, :, 3] * m, 0, 255)
        layers.append(Image.fromarray(a.astype(np.uint8), "RGBA"))
    return layers

def ease_out(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3

def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / max(1e-6, b - a)))
    return t * t * (3 - 2 * t)

def paste_scaled_alpha(canvas, layer, cx, cy, opacity, dy=0.0, scale=1.0):
    if opacity <= 0.01:
        return
    im = layer
    if scale != 1.0:
        im = layer.resize((max(1, int(layer.width*scale)), max(1, int(layer.height*scale))), Image.BICUBIC)
    if opacity < 0.999:
        alpha = im.split()[3].point(lambda v: int(v * opacity))
        im = im.copy(); im.putalpha(alpha)
    canvas.paste(im, (int(cx - im.width/2), int(cy + dy - im.height/2)), im)

def make_halo(img, color=(140, 230, 90), blur=26, grow=1.05):
    pad = 110
    a0 = img.split()[3].resize((int(img.width*grow), int(img.height*grow)), Image.BICUBIC)
    a = Image.new("L", (a0.width + 2*pad, a0.height + 2*pad), 0)
    a.paste(a0, (pad, pad))
    a = a.filter(ImageFilter.GaussianBlur(blur))
    halo = Image.new("RGBA", a.size, color + (0,))
    halo.putalpha(a)
    return halo

def shine_layer(img, prog, color=(220, 255, 190), width=150):
    """Diagonal shine band clipped to logo alpha. prog 0..1 across logo."""
    h, w = img.height, img.width
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx + yy * 0.32
    center = prog * (w + h * 0.32) - w * 0.15
    band = np.clip(1 - np.abs(u - center) / width, 0, 1) ** 1.6
    alpha = np.asarray(img)[:, :, 3].astype(np.float32) / 255.0
    a = np.clip(band * alpha * 235, 0, 255).astype(np.uint8)
    out = np.zeros((h, w, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = color
    out[:, :, 3] = a
    return Image.fromarray(out, "RGBA")

def vignette(strength=120):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W/2) / (W*0.72)) ** 2 + ((yy - H/2) / (H*0.62)) ** 2)
    a = np.clip((d - 0.72) / 0.85, 0, 1) * strength
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, 3] = a.astype(np.uint8)
    return Image.fromarray(out, "RGBA")

def grain_overlay(seed=5, alpha=13):
    rng = np.random.default_rng(seed)
    n = rng.integers(0, 256, (H, W), dtype=np.uint8)
    g = Image.fromarray(n, "L").convert("RGBA")
    g.putalpha(Image.new("L", (W, H), alpha))
    # tint neutral gray
    arr = np.asarray(g).astype(np.uint8)
    arr[:, :, 0] = arr[:, :, 1] = arr[:, :, 2] = n
    return Image.fromarray(arr, "RGBA")

VIG = vignette(115)
GRAIN = grain_overlay()

def finish(canvas, f):
    canvas.paste(VIG, (0, 0), VIG)
    dx, dy = (f * 37) % W, (f * 91) % H
    g = ImageChops.offset(GRAIN, dx, dy)
    canvas.paste(g, (0, 0), g)
    return canvas.convert("RGB")

def radial_glow(cx, cy, rx, ry, color, peak):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    a = np.clip(np.exp(-d * 2.2) * peak, 0, 255).astype(np.uint8)
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = color
    out[:, :, 3] = a
    return Image.fromarray(out, "RGBA")

# ---------------------------------------------------------------- SLOJE
def wood_base():
    rng = np.random.default_rng(21)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = 540.0, 905.0
    dx, dy = xx - cx, (yy - cy) * 0.94
    dist = np.sqrt(dx*dx + dy*dy)
    ang = np.arctan2(dy, dx)
    noise_small = Image.fromarray((rng.random((64, 36)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    noise = np.asarray(noise_small).astype(np.float32) / 255.0
    warp = 30*np.sin(ang*3 + dist*0.004) + 16*np.sin(ang*7 - dist*0.002) + (noise-0.5)*42
    ring = np.sin((dist + warp) * 0.052)
    ring2 = np.sin((dist + warp) * 0.013 + 1.3)
    grain = np.sin(xx*0.10 + warp*0.35 + yy*0.004) * 0.5 + 0.5
    t = ring * 0.5 + 0.5
    dark = np.array([46, 28, 15], np.float32); light = np.array([178, 128, 74], np.float32)
    img = dark + (light - dark) * (t ** 1.25)[..., None]
    img *= (0.86 + 0.14 * ring2)[..., None]
    img *= (0.92 + 0.13 * grain)[..., None]
    # knots
    for (kx, ky, kr) in [(285, 1420, 95), (815, 430, 75)]:
        kd = np.sqrt((xx-kx)**2 + (yy-ky)**2)
        img *= (1 - 0.45*np.exp(-(kd/kr)**2))[..., None]
    # darken centre behind logo + overall
    centre = np.exp(-((dist/640.0) ** 2))
    img *= (1 - 0.38*centre)[..., None]
    img *= 0.82
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

class Sloje:
    def __init__(self):
        self.base = wood_base()
        self.logo = load_logo(WHITE_SVG, 860)
        self.layers = split_layers(self.logo)
        self.halo = make_halo(self.logo, (255, 205, 120), 30, 1.05)
        self.shines = [shine_layer(self.logo, p) for p in np.linspace(0, 1, 25)]
        rng = np.random.default_rng(11)
        n = 650
        self.px = rng.random(n) * W; self.py = rng.random(n) * H
        self.ps = rng.uniform(42, 135, n); self.pp = rng.uniform(0, 6.28, n)
        self.pf = rng.uniform(0.5, 1.6, n); self.pa = rng.uniform(18, 70, n)
        self.psz = rng.uniform(1.5, 4.2, n)
        self.CX, self.CY = 540, 900
    def frame(self, f):
        t = f / FPS
        canvas = self.base.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        # expanding pulse rings
        for k in range(4):
            r = ((t * 215 + k * 430) % 1250)
            if r > 30:
                a = int((1 - r/1250) * 105)
                d.ellipse([self.CX-r, self.CY-r*0.94, self.CX+r, self.CY+r*0.94], outline=(238, 198, 128, a), width=5)
                d.ellipse([self.CX-r*0.72, self.CY-r*0.68, self.CX+r*0.72, self.CY+r*0.68], outline=(238, 198, 128, max(0, a-35)), width=2)
        canvas.paste(ov, (0, 0), ov)
        # halo pulse synced to part appearances
        pulse = (0.32 + 0.22 * math.sin(t * 1.7)) * smooth(0.6, 1.5, t)
        paste_scaled_alpha(canvas, self.halo, self.CX, self.CY, pulse, scale=1.0)
        # logo parts
        starts = [0.45, 1.4, 2.2]
        for i, (lay, st) in enumerate(zip(self.layers, starts)):
            p = smooth(st, st + 0.9, t)
            if p <= 0: continue
            paste_scaled_alpha(canvas, lay, self.CX, self.CY, p, dy=(1-p)*38, scale=0.965 + 0.035*p)
        # shine sweeps after assembly
        for (st, dur) in [(5.1, 1.5), (7.9, 1.5)]:
            if st <= t <= st + dur:
                pr = (t - st) / dur
                idx = min(24, int(pr * 25)); sh = self.shines[idx]
                canvas.paste(sh, (int(self.CX - sh.width/2), int(self.CY - sh.height/2)), sh)
        # sawdust
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.px)):
            y = (self.py[i] + self.ps[i] * t) % H
            x = self.px[i] + math.sin(t * self.pf[i] + self.pp[i]) * 26
            a = int(self.pa[i] * (0.55 + 0.45 * math.sin(t * 2.3 + self.pp[i] * 3)))
            s = self.psz[i]
            d.ellipse([x-s, y-s, x+s, y+s], fill=(236, 204, 146, max(0, a)))
        canvas.paste(ov, (0, 0), ov)
        return finish(canvas, f)

# ---------------------------------------------------------------- DOMINO
def pine(d, x, base_y, hgt, color):
    wdt = hgt * 0.42
    d.rectangle([x-3, base_y-hgt*0.16, x+3, base_y], fill=color)
    for k in range(3):
        ly = base_y - hgt*0.12 - k*hgt*0.30
        lw = wdt * (1 - k*0.24)
        d.polygon([(x-lw/2, ly), (x+lw/2, ly), (x, ly-hgt*0.42)], fill=color)

def domino_background():
    yy = np.arange(H, dtype=np.float32)[:, None]
    top = np.array([9, 24, 16], np.float32); mid = np.array([30, 50, 32], np.float32); gnd = np.array([66, 54, 32], np.float32)
    img = np.zeros((H, W, 3), np.float32)
    for y in range(H):
        if y < 1050:
            c = top + (mid-top) * (y/1050)
        else:
            c = mid + (gnd-mid) * ((y-1050)/870)
        img[y, :] = c
    img = np.repeat(img, 1, axis=1)
    rng = np.random.default_rng(31)
    speck = rng.random((H, W)).astype(np.float32)
    mask = (yy > 1240).astype(np.float32)
    img += (speck[..., None] - 0.5) * 26 * mask[..., None] * np.array([1.2, 0.9, 0.5])
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(base)
    # distant pines row
    rng2 = np.random.default_rng(7)
    x = -30
    while x < W + 40:
        pine(d, x, 1265, rng2.uniform(250, 430), (17, 40, 27, 255))
        x += rng2.uniform(85, 150)
    x = -20
    while x < W + 40:
        pine(d, x, 1385, rng2.uniform(200, 330), (12, 30, 20, 255))
        x += rng2.uniform(110, 190)
    # soft ground light pool
    glow = radial_glow(540, 1500, 620, 300, (190, 160, 95), 55)
    base.paste(glow, (0, 0), glow)
    return base

def log_sprite(width, length, bark=(112, 74, 40), seed=1):
    S = int(length + width * 2 + 140)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = S // 2; base_y = S - 70
    top_y = base_y - length
    rng = np.random.default_rng(seed)
    # bark body with vertical strips
    for xi in range(int(cx - width/2), int(cx + width/2)):
        frac = (xi - (cx - width/2)) / width
        shade = 0.62 + 0.55 * math.sin(frac * math.pi) ** 0.8
        col = tuple(int(min(255, c * shade)) for c in bark)
        d.line([(xi, top_y), (xi, base_y)], fill=col + (255,))
    d.rectangle([cx-width/2, top_y, cx+width/2, base_y], outline=(40, 24, 12, 255), width=3)
    # bark cracks
    for _ in range(9):
        lx = cx + rng.uniform(-width*0.38, width*0.38)
        lt = rng.uniform(0.15, 0.7); ll = rng.uniform(90, length*0.5)
        d.line([(lx, top_y + lt*length), (lx + rng.uniform(-7, 7), top_y + lt*length + ll)], fill=(52, 32, 16, 180), width=3)
    # cut end (top disc) - oriented ellipse
    rx, ry = width/2, width*0.30
    d.ellipse([cx-rx, top_y-ry, cx+rx, top_y+ry], fill=(212, 168, 108, 255), outline=(70, 44, 20, 255), width=3)
    for fr in (0.68, 0.45, 0.24):
        d.ellipse([cx-rx*fr, top_y-ry*fr, cx+rx*fr, top_y+ry*fr], outline=(150, 104, 58, 255), width=2)
    d.ellipse([cx-5, top_y-4, cx+5, top_y+4], fill=(120, 80, 42, 255))
    pivot = (cx, base_y)
    return im, pivot

class Domino:
    def __init__(self):
        self.base = domino_background()
        self.logo = load_logo(WHITE_SVG, 840)
        self.layers = split_layers(self.logo)
        self.halo = make_halo(self.logo, (150, 225, 95), 28, 1.05)
        self.shines = [shine_layer(self.logo, p) for p in np.linspace(0, 1, 25)]
        self.CX, self.CY = 540, 848
        # front row
        self.logs = []
        front_sprites = [log_sprite(80, 500, (118, 78, 42), s) for s in (3, 5, 8)]
        back_sprites = [log_sprite(54, 335, (86, 58, 34), s) for s in (13, 17)]
        for i in range(9):
            x = 82 + i * 115
            self.logs.append(dict(x=x, y=1812 + (i % 3) * 8, spr=front_sprites[i % 3], trig=0.25 + (x/W)*3.3, row=1))
        for i in range(10):
            x = 55 + i * 112
            self.logs.append(dict(x=x, y=1635 - (i % 2) * 14, spr=back_sprites[i % 2], trig=0.85 + (x/W)*3.3, row=0))
        self.logs.sort(key=lambda L: (L["row"], L["x"]))
        self.impacts = [L["trig"] + 0.62 for L in self.logs]
    def _shake(self, t):
        dx = dy = 0.0
        for ti in self.impacts:
            dt = t - ti
            if 0 <= dt < 0.55:
                a = math.exp(-dt * 9) * 6.0
                dx += a * math.sin(dt * 46); dy += a * 0.7 * math.cos(dt * 52)
        return dx, dy
    def _theta(self, t, trig):
        tau = (t - trig) / 0.62
        if tau <= 0: return 0.0
        if tau < 1:
            return 82.0 * (tau ** 2.1)
        dt = t - (trig + 0.62)
        return 82.0 - 3.5 * math.exp(-dt*7) * math.sin(dt * 18) if dt < 0.8 else 82.0
    def _draw_log(self, canvas, L, t, dx, dy):
        spr, (px0, py0) = L["spr"]
        theta = self._theta(t, L["trig"])
        bx, by = L["x"] + dx, L["y"] + dy
        # ground shadow
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
        ext = math.sin(math.radians(theta)) * spr.height * 0.42
        dd.ellipse([bx-58-ext*0.4, by-14, bx+58+ext, by+16], fill=(0, 0, 0, 90))
        canvas.paste(ov, (0, 0), ov)
        if theta < 0.5:
            canvas.paste(spr, (int(bx-px0), int(by-py0)), spr); return
        rot = spr.rotate(-theta, resample=Image.BILINEAR)
        S = spr.width; cx = cy = S/2
        px, py = px0 - cx, py0 - cy
        th = math.radians(-theta)
        rx = cx + px*math.cos(th) + py*math.sin(th)
        ry = cy - px*math.sin(th) + py*math.cos(th)
        canvas.paste(rot, (int(bx-rx), int(by-ry)), rot)
    def frame(self, f):
        t = f / FPS
        dx, dy = self._shake(t)
        canvas = self.base.copy()
        # dust puffs at landings
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for L in self.logs:
            age = t - (L["trig"] + 0.62)
            if 0 <= age < 0.9:
                spr, _ = L["spr"]; ln = spr.height * 0.42
                lx = L["x"] + dx + math.sin(math.radians(82)) * ln * 0.82
                ly = L["y"] + dy - 16
                r = 26 + age * 130; a = int(120 * (1 - age/0.9))
                d.ellipse([lx-r*1.5, ly-r*0.38, lx+r*1.5, ly+r*0.38], fill=(216, 184, 130, a))
        canvas.paste(ov, (0, 0), ov)
        for L in self.logs:
            self._draw_log(canvas, L, t, dx, dy)
        # logo after wave passes centre
        halo_p = (0.30 + 0.12*math.sin(t*1.6)) * smooth(1.3, 2.2, t)
        paste_scaled_alpha(canvas, self.halo, self.CX + dx*0.7, self.CY + dy*0.7, halo_p)
        for lay, st in zip(self.layers, [1.3, 2.3, 3.2]):
            p = smooth(st, st + 0.85, t)
            if p > 0:
                paste_scaled_alpha(canvas, lay, self.CX + dx*0.7, self.CY + dy*0.7, p, dy=(1-p)*42)
        if 6.1 <= t <= 7.6:
            pr = (t - 6.1) / 1.5; idx = min(24, int(pr*25)); sh = self.shines[idx]
            canvas.paste(sh, (int(self.CX + dx*0.7 - sh.width/2), int(self.CY + dy*0.7 - sh.height/2)), sh)
        return finish(canvas, f)

# ---------------------------------------------------------------- SWIT
def pine_tile(width, height, base_offset, hmin, hmax, color, seed, dip_center=None):
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    x = -40
    while x < width + 40:
        h = rng.uniform(hmin, hmax)
        if dip_center is not None:
            dist_c = abs(x - dip_center)
            if dist_c < 420:
                h *= 0.45 + 0.55 * (dist_c/420)
        pine(d, x, height - base_offset, h, color)
        x += rng.uniform(70, 140)
    # hill silhouette at bottom of tile
    d.rectangle([0, height-base_offset, width, height], fill=color)
    return im

def sky_base():
    yy = np.arange(H, dtype=np.float32)
    stops = [(0.0, (12, 40, 30)), (0.42, (46, 82, 56)), (0.68, (124, 134, 80)), (0.86, (206, 168, 100)), (1.0, (54, 56, 34))]
    img = np.zeros((H, W, 3), np.float32)
    for i in range(H):
        y = i / H
        for k in range(len(stops)-1):
            if stops[k][0] <= y <= stops[k+1][0]:
                a, b = stops[k], stops[k+1]
                fr = (y-a[0])/(b[0]-a[0])
                img[i, :] = np.array(a[1]) + (np.array(b[1])-np.array(a[1]))*fr
                break
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    # sun glow upper-left, clear of the logo icon
    g = radial_glow(235, 615, 380, 380, (255, 196, 112), 200)
    base.paste(g, (0, 0), g)
    d = ImageDraw.Draw(base)
    d.ellipse([235-50, 615-50, 235+50, 615+50], fill=(255, 224, 160, 235))
    return base

def fog_sprite(wd=760, ht=150, peak=95):
    yy, xx = np.mgrid[0:ht, 0:wd].astype(np.float32)
    d = (((xx-wd/2)/(wd/2))**2 + ((yy-ht/2)/(ht/2))**2)
    a = np.clip(np.exp(-d*3.6)*peak, 0, 255).astype(np.uint8)
    out = np.zeros((ht, wd, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = (235, 242, 225)
    out[:, :, 3] = a
    return Image.fromarray(out, "RGBA").filter(ImageFilter.GaussianBlur(6))

class Swit:
    def __init__(self):
        self.base = sky_base()
        self.far = pine_tile(1500, 560, 30, 240, 430, (30, 64, 44, 255), 41, dip_center=750)
        self.mid = pine_tile(1700, 680, 36, 320, 560, (18, 48, 32, 255), 43, dip_center=850)
        # near side framing pines (static, edges only, tops below logo zone)
        near = Image.new("RGBA", (W+160, 980), (0, 0, 0, 0)); d = ImageDraw.Draw(near)
        rng = np.random.default_rng(9)
        for x in list(range(10, 250, 58)) + list(range(930, 1180, 62)):
            pine(d, x, 950, rng.uniform(420, 640), (7, 24, 16, 255))
        d.rectangle([0, 950, W+160, 980], fill=(7, 24, 16, 255))
        self.near = near
        self.fogs = [(fog_sprite(820, 160, 85), 1160, 0.5), (fog_sprite(900, 180, 100), 1360, 0.32), (fog_sprite(760, 150, 115), 1630, 0.65)]
        self.center_glow = radial_glow(540, 880, 560, 560, (255, 232, 175), 175)
        self.logo = load_logo(DARK_SVG, 880)
        self.layers = split_layers(self.logo)
        self.shines = [shine_layer(self.logo, p, color=(255, 244, 200)) for p in np.linspace(0, 1, 25)]
        self.CX, self.CY = 540, 872
        rng = np.random.default_rng(23); n = 280
        self.px = rng.random(n)*W; self.py = rng.random(n)*H
        self.ps = rng.uniform(6, 26, n); self.pp = rng.uniform(0, 6.28, n); self.psz = rng.uniform(1.6, 3.6, n)
    def frame(self, f):
        t = f / FPS
        canvas = self.base.copy()
        # parallax layers pushing in slowly
        canvas.paste(self.far, (int(-210 - t*7), 1180), self.far)
        canvas.paste(self.mid, (int(-320 - t*15), 1340), self.mid)
        canvas.paste(self.center_glow, (0, 0), self.center_glow)
        # fog behind logo lower part
        for spr, fy, sp in self.fogs[:2]:
            fx = int(140 + math.sin(t*sp)*90 - spr.width/2 + 540 - 410)
            canvas.paste(spr, (fx, fy), spr)
        # logo growing in parts
        specs = [(0.35, 1.0, 0.72), (1.45, 0.9, 1.0), (2.35, 0.9, 1.0)]
        for i, (lay, (st, dur, s0)) in enumerate(zip(self.layers, specs)):
            p = smooth(st, st+dur, t)
            if p <= 0: continue
            sc = s0 + (1-s0)*p if i == 0 else 1.0
            paste_scaled_alpha(canvas, lay, self.CX, self.CY, p, dy=(1-p)*(30 if i else 0), scale=sc)
        # warm shine
        if 5.4 <= t <= 7.0:
            pr = (t-5.4)/1.6; idx = min(24, int(pr*25)); sh = self.shines[idx]
            canvas.paste(sh, (int(self.CX-sh.width/2), int(self.CY-sh.height/2)), sh)
        # light shafts from sun
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        sx, sy = 235, 615
        for k in range(5):
            ang = math.radians(38 + k*13 + math.sin(t*0.35 + k)*3.5)
            L = 1500; wd = 46 + k*14
            ex, ey = sx + math.cos(ang)*L, sy + math.sin(ang)*L
            pxv, pyv = -math.sin(ang)*wd, math.cos(ang)*wd
            a = int(26 + 16*math.sin(t*0.8 + k*1.7))
            d.polygon([(sx, sy), (ex-pxv, ey-pyv), (ex+pxv, ey+pyv)], fill=(255, 222, 155, max(0, a)))
        canvas.paste(ov, (0, 0), ov)
        # near framing pines + ground fog
        sway = int(math.sin(t*0.5)*5)
        canvas.paste(self.near, (-80+sway, 1080), self.near)
        spr, fy, sp = self.fogs[2]
        canvas.paste(spr, (int(120 + math.cos(t*sp)*70), fy), spr)
        # pollen in light
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for i in range(len(self.px)):
            x = (self.px[i] + t*self.ps[i]*2.2) % W
            y = (self.py[i] + math.sin(t*0.7 + self.pp[i])*22 + t*self.ps[i]*0.4) % H
            a = int(68*(0.4 + 0.6*abs(math.sin(t*1.4 + self.pp[i]*2))))
            s = self.psz[i]
            d.ellipse([x-s, y-s, x+s, y+s], fill=(255, 226, 160, a))
        canvas.paste(ov, (0, 0), ov)
        return finish(canvas, f)

REELS = {
    "sloje": (Sloje, "rolka-10s-sloje.mp4", "poster-10s-sloje.jpg", 25),
    "domino": (Domino, "rolka-10s-domino.mp4", "poster-10s-domino.jpg", 25),
    "swit": (Swit, "rolka-10s-swit.mp4", "poster-10s-swit.jpg", 25),
}

def trial(name):
    cls, mp4, poster, crf = REELS[name]
    r = cls(); os.makedirs("/tmp/qa_adv2", exist_ok=True)
    for fr in (20, 75, 150, 225, 285):
        r.frame(fr).save(f"/tmp/qa_adv2/{name}_f{fr}.jpg", quality=88)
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
            if f == 270:
                r.frame(f).save(os.path.join(ROOT, poster), quality=88)
            p.stdin.write(r.frame(f).tobytes())
    finally:
        if p.stdin: p.stdin.close()
    p.wait()
    print(name, "rc=", p.returncode, out, os.path.getsize(out))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reel", default="all", choices=["all", *REELS])
    ap.add_argument("--trial", action="store_true")
    args = ap.parse_args()
    names = list(REELS) if args.reel == "all" else [args.reel]
    for n in names:
        trial(n) if args.trial else render(n)
