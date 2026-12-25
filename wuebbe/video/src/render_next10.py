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

class PhotoPush:
    """Slow, calm push-in over the whole reel (7% total)."""
    def __init__(self, path, focal, brightness, centre_dark=0.46):
        self.canvas = photo_canvas(path, focal, brightness, centre_dark=centre_dark)
    def frame(self, prog):
        cw, ch = self.canvas.size
        wz = cw * (1.0 - 0.07 * prog)
        wh = wz * H / W
        x0 = (cw - wz) / 2
        y0 = (ch - wh) / 2
        crop = self.canvas.crop((int(x0), int(y0), int(x0 + wz), int(y0 + wh)))
        return crop.resize((W, H), Image.BICUBIC)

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

# ------------------------------------------------------------ driver
REELS = {
    "deszcz103": (Rain103, "rolka-103-deszcz-v2.mp4", "poster-103-deszcz-v2.jpg", 23),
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
