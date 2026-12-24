#!/usr/bin/env python3
"""
Wuebbe 4K wallpapers: website hero photos (wuebbe-forst.de) graded cinematic,
with the white SVG logo composited over a darkened glow zone.
Variants (desktop 3840x2160 + phone 2160x3840):
  traktor-pnie   - tractor with log stack: warm dust grade, light rays, pollen
  pole-aerial    - aerial top-down field machine: teal-green split tone, geometry
  traktor-pole   - tractor + loader on field: dusk grade, horizon fog, rays
Logo always from Logo_Wuebbe_weiss.svg via resvg (never drawn/generated).
Usage: python3 generate_wallpapers.py [--only traktor-pnie]
"""
import argparse, io, math, os, sys
sys.path.insert(0, "/tmp/pylibs")
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import resvg_py

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # wuebbe/
IMG = os.path.join(ROOT, "img")
OUT = os.path.join(IMG, "wallpaper")
LOGO_SVG = os.path.join(IMG, "Logo_Wuebbe_weiss.svg")
_logo_cache = {}

def load_logo(width):
    width = int(width)
    if width not in _logo_cache:
        png = resvg_py.svg_to_bytes(svg_path=LOGO_SVG, width=width)
        im = Image.open(io.BytesIO(png)).convert("RGBA")
        bb = im.split()[3].getbbox()
        if bb:
            pad = max(8, width // 60)
            im = im.crop((max(0, bb[0]-pad), max(0, bb[1]-pad), min(im.width, bb[2]+pad), min(im.height, bb[3]+pad)))
        _logo_cache[width] = im
    return _logo_cache[width]

def cover_crop(im, tw, th, focal):
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(im.width*scale + 0.5), int(im.height*scale + 0.5)
    im = im.resize((nw, nh), Image.BICUBIC)
    fx = min(max(focal[0]*nw - tw/2, 0), nw - tw)
    fy = min(max(focal[1]*nh - th/2, 0), nh - th)
    return im.crop((int(fx), int(fy), int(fx)+tw, int(fy)+th))

def grade(im, brightness=0.85, contrast=1.15, color=1.10, shadow_tint=(0.82, 1.05, 0.95), highlight_tint=(1.10, 1.00, 0.86)):
    im = ImageEnhance.Brightness(im).enhance(brightness)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    arr = np.asarray(im).astype(np.float32)
    lum = (arr @ np.array([0.299, 0.587, 0.114], np.float32)) / 255.0
    mult = (np.array(shadow_tint, np.float32)*(1-lum[..., None]) + np.array(highlight_tint, np.float32)*lum[..., None])
    arr = np.clip(arr*mult, 0, 255)
    im = Image.fromarray(arr.astype(np.uint8), "RGB")
    im = im.filter(ImageFilter.UnsharpMask(radius=6, percent=115, threshold=2))
    return im

def radial(w, h, cx, cy, rx, ry, color, peak):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = ((xx-cx)/rx)**2 + ((yy-cy)/ry)**2
    a = np.clip(np.exp(-d*2.0)*peak, 0, 255).astype(np.uint8)
    out = np.zeros((h, w, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = color
    out[:, :, 3] = a
    return Image.fromarray(out, "RGBA")

def add_rays(canvas, origin, base_deg, spread, count, length, width, alpha, color=(255, 225, 165)):
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ox, oy = origin
    for k in range(count):
        ang = math.radians(base_deg - spread/2 + spread*(k/max(1, count-1)))
        ex, ey = ox + math.cos(ang)*length, oy + math.sin(ang)*length
        pxv, pyv = -math.sin(ang)*width, math.cos(ang)*width
        d.polygon([(ox, oy), (ex-pxv, ey-pyv), (ex+pxv, ey+pyv)], fill=color+(alpha,))
    ov = ov.filter(ImageFilter.GaussianBlur(10))
    canvas.paste(ov, (0, 0), ov)

def add_particles(canvas, n, seed, colors=((255, 230, 170), (190, 230, 140), (245, 248, 235))):
    w, h = canvas.size
    rng = np.random.default_rng(seed)
    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    scale = w / 1080.0
    for _ in range(n):
        x, y = rng.random()*w, rng.random()*h
        s = rng.uniform(1.6, 4.2)*scale
        a = int(rng.uniform(40, 170)); c = colors[rng.integers(0, len(colors))]
        d.ellipse([x-s, y-s, x+s, y+s], fill=c+(a,))
        if rng.random() < 0.3:
            gd.ellipse([x-s*3, y-s*3, x+s*3, y+s*3], fill=c+(a//3,))
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    canvas.paste(glow, (0, 0), glow); canvas.paste(ov, (0, 0), ov)

def add_fog(canvas, y_fracs, peak=70):
    w, h = canvas.size
    for i, yf in enumerate(y_fracs):
        spr = radial(w, int(h*0.16), w//2, int(h*0.08), w*0.62, int(h*0.08), (235, 242, 228), peak)
        canvas.paste(spr, (0, int(h*yf - h*0.08)), spr)

def add_logo(canvas, cx, cy, width_frac, dark_peak=150):
    w, h = canvas.size
    logo = load_logo(w*width_frac)
    # dark readability zone + green halo behind logo
    zone = radial(w, h, cx, cy, logo.width*0.72, logo.height*0.85, (2, 10, 5), dark_peak)
    canvas.paste(zone, (0, 0), zone)
    halo_a = logo.split()[3].filter(ImageFilter.GaussianBlur(max(8, int(w*0.012))))
    halo = Image.new("RGBA", logo.size, (140, 225, 95, 0)); halo.putalpha(halo_a.point(lambda v: int(v*0.55)))
    hx, hy = int(cx-halo.width/2), int(cy-halo.height/2)
    canvas.paste(halo, (hx, hy), halo)
    # soft shadow
    sh_a = logo.split()[3].filter(ImageFilter.GaussianBlur(max(6, int(w*0.008))))
    sh = Image.new("RGBA", logo.size, (0, 0, 0, 0)); sh.putalpha(sh_a.point(lambda v: int(v*0.55)))
    canvas.paste(sh, (int(cx-logo.width/2 + w*0.006), int(cy-logo.height/2 + h*0.010)), sh)
    canvas.paste(logo, (int(cx-logo.width/2), int(cy-logo.height/2)), logo)

def finish(canvas, seed, vig=0.42, grain_amp=7.0):
    w, h = canvas.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx-w/2)/(w*0.72))**2 + ((yy-h/2)/(h*0.62))**2)
    a = (np.clip((d-0.70)/0.85, 0, 1)*vig)
    arr = np.asarray(canvas.convert("RGB")).astype(np.float32)
    arr *= (1-a)[..., None]
    rng = np.random.default_rng(seed)
    arr += ((rng.random((h, w), np.float32)-0.5)*2*grain_amp)[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")

VARIANTS = {
    "traktor-pnie": dict(
        src="Wuebbe-GmbH-1500x630.jpg",
        desktop=dict(focal=(0.58, 0.50), logo=(0.38, 0.52), bright=0.84, contrast=1.18, color=1.12, rays=((0.86, -0.05), 118, 42, 7, 1500, 90, 42), particles=260, seed=11),
        phone=dict(focal=(0.66, 0.46), logo=(0.50, 0.40), bright=0.84, contrast=1.18, color=1.12, rays=((0.86, -0.05), 118, 42, 7, 1500, 90, 42), particles=260, seed=11),
    ),
    "pole-aerial": dict(
        src="Wuebbe-GmbH-3-1.jpg",
        desktop=dict(focal=(0.50, 0.50), logo=(0.30, 0.34), bright=0.88, contrast=1.13, color=1.08, rays=((0.5, -0.05), 90, 55, 5, 1400, 70, 26), particles=180, seed=23),
        phone=dict(focal=(0.50, 0.48), logo=(0.50, 0.19), bright=0.88, contrast=1.13, color=1.08, rays=((0.5, -0.05), 90, 55, 5, 1400, 70, 26), particles=180, seed=23),
    ),
    "traktor-pole": dict(
        src="Wuebbe-GmbH-6-1.jpg",
        desktop=dict(focal=(0.42, 0.48), logo=(0.48, 0.40), bright=0.68, contrast=1.20, color=1.08, rays=((0.08, -0.05), 62, 40, 7, 1600, 100, 40), particles=220, seed=37, fog=(0.55, 0.72)),
        phone=dict(focal=(0.34, 0.46), logo=(0.50, 0.36), bright=0.68, contrast=1.20, color=1.08, rays=((0.08, -0.05), 62, 40, 7, 1600, 100, 40), particles=220, seed=37, fog=(0.58, 0.74)),
    ),
}

def make(name, kind):
    cfg = VARIANTS[name][kind]
    tw, th = (3840, 2160) if kind == "desktop" else (2160, 3840)
    src = Image.open(os.path.join(IMG, VARIANTS[name]["src"])).convert("RGB")
    im = cover_crop(src, tw, th, cfg["focal"])
    im = grade(im, cfg["bright"], cfg["contrast"], cfg["color"]).convert("RGBA")
    w, h = im.size
    if "fog" in cfg:
        add_fog(im, cfg["fog"])
    (oxf, oyf), base_deg, spread, count, ln, wd, al = cfg["rays"]
    add_rays(im, (w*oxf, h*oyf), base_deg, spread, count, ln*w/1080, wd*w/1080, al)
    add_particles(im, cfg["particles"], cfg["seed"])
    add_logo(im, w*cfg["logo"][0], h*cfg["logo"][1], 0.34 if kind == "desktop" else 0.74)
    out = finish(im, cfg["seed"]+100)
    os.makedirs(OUT, exist_ok=True)
    fname = f"wallpaper-4k-{name}-{kind}.jpg"
    out.save(os.path.join(OUT, fname), quality=92)
    print(fname, out.size, os.path.getsize(os.path.join(OUT, fname)))
    return fname

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only", default=None, choices=list(VARIANTS))
    a = ap.parse_args()
    for n in ([a.only] if a.only else list(VARIANTS)):
        for kind in ("desktop", "phone"):
            make(n, kind)
