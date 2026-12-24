#!/usr/bin/env python3
"""
Wuebbe cube-field reels: thousands of cubes seen from above (oblique top view).
A wave travels across the field and the cubes fall/settle into a relief whose
height map is the logo alpha - so the WUEBBE logo reads from above.
Variants:
  kostki-fala   - hovering cube field; a curved wavefront sweeps top->bottom and
                  each cube drops (with bounce) from a random air height to its
                  relief height; logo colour appears as each cube settles
  kostki-deszcz - cubes rain down from above the frame in a diagonal wave onto
                  faint landing pads and land into the same logo relief
Logo is never drawn - only its SVG alpha shapes cube heights/colours.
1080x1920, 10 s, silent. Python frame-by-frame at 30 fps.
Usage:
  python3 render_cubes.py --trial
  python3 render_cubes.py --reel kostki-fala|kostki-deszcz|all
"""
import argparse, os, subprocess, sys
sys.path.insert(0, "/tmp/pylibs")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg
import render_advanced as RA

W, H, FPS = RA.W, RA.H, RA.FPS
FRAMES = RA.FRAMES
ROOT, IMG = RA.ROOT, RA.IMG
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

GX, GY = 90, 184                 # 16560 cubes
CS, ROW_STEP, TOP, ELEV = 12, 10, 72, 30

def bounce_ease(x):
    x = np.clip(x, 0.0, 1.0)
    n1, d1 = 7.5625, 2.75
    out = np.empty_like(x)
    m1 = x < 1/d1; m2 = (x >= 1/d1) & (x < 2/d1); m3 = (x >= 2/d1) & (x < 2.5/d1); m4 = ~(m1|m2|m3)
    out[m1] = n1*x[m1]**2
    out[m2] = n1*(x[m2]-1.5/d1)**2 + 0.75
    out[m3] = n1*(x[m3]-2.25/d1)**2 + 0.9375
    out[m4] = n1*(x[m4]-2.625/d1)**2 + 0.984375
    return out

def bg_base():
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    img = np.array([7, 16, 11], np.float32) + (np.array([15, 30, 18], np.float32)-np.array([7, 16, 11], np.float32))*(yy/H)
    img = np.repeat(img, W, axis=1)
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    glow = RA.radial_glow(540, 920, 620, 620, (40, 80, 45), 60)
    base.paste(glow, (0, 0), glow)
    return base

class CubeField:
    def __init__(self, mode):
        self.mode = mode
        self.base = bg_base()
        rng = np.random.default_rng(97)
        # --- logo height/alpha map in grid cells (sharp colour, softer height)
        logo = RA.load_logo(RA.WHITE_SVG, 1400)
        lw_cells = 72
        lh_cells = int(round(lw_cells * (logo.height/logo.width) * CS/ROW_STEP))
        alpha_small = logo.split()[3].resize((lw_cells, lh_cells), Image.LANCZOS)
        alpha_grid = np.zeros((GY, GX), np.float32)
        ox = (GX - lw_cells)//2
        oy = 92 - lh_cells//2                      # centre row ~92 (screen y ~990)
        alpha_grid[oy:oy+lh_cells, ox:ox+lw_cells] = np.asarray(alpha_small).astype(np.float32)/255.0
        blur = Image.fromarray((alpha_grid*255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.8))
        self.alpha = np.asarray(blur).astype(np.float32)/255.0
        self.alpha_col = np.clip((self.alpha - 0.18)/0.35, 0, 1)      # sharpened for colour
        self.target = 0.10 + self.alpha*0.95 + (rng.random((GY, GX))-0.5)*0.03
        self.target = np.clip(self.target, 0.03, 1.15)
        # --- per-cell colours: final (relief) and airborne (uniform)
        shade = rng.uniform(0.82, 1.16, (GY, GX))[..., None]
        bg_col = np.zeros((GY, GX, 3), np.float32)
        warm = rng.random((GY, GX)) < 0.14
        bg_col[:] = (33, 52, 36)
        bg_col[warm] = (64, 56, 37)
        logo_col = np.array([132, 205, 82], np.float32)
        self.col_final = (bg_col*(1-self.alpha_col[..., None]) + logo_col*self.alpha_col[..., None]) * shade
        air_base = np.array([76, 96, 68], np.float32) * rng.uniform(0.8, 1.15, (GY, GX, 1))
        self.col_air = air_base * shade
        # --- triggers
        gy, gx = np.mgrid[0:GY, 0:GX].astype(np.float32)
        self.gy, self.gx = gy, gx
        if mode == "fala":
            self.air = rng.uniform(0.75, 1.30, (GY, GX))
            self.trigger = 0.6 + (gy/(GY-1))*4.2 + np.sin(gx/(GX-1)*np.pi)*0.4 + rng.uniform(0, 0.06, (GY, GX))
            self.fall_dur = 0.6
            self.settle_t = 5.4
        else:
            self.air = np.zeros((GY, GX))
            self.trigger = 0.35 + (gy/GY)*2.6 + (gx/GX)*0.8 + rng.uniform(0, 0.05, (GY, GX))
            self.fall_dur = 1.25
            self.settle_t = 5.0
    def state(self, t):
        tau = (t - self.trigger) / self.fall_dur
        if self.mode == "fala":
            e = bounce_ease(tau)
            h = self.air + (self.target - self.air)*e
            age = t - (self.trigger + self.fall_dur)
            h = h + np.where(age > 0, 0.045*np.sin(self.gy*0.45 - age*6.0)*np.exp(-age*1.1), 0.0)
            moving = ((tau > 0) & (tau < 1)).astype(np.float32)
            return h, np.zeros_like(h), moving, e, tau
        drop = np.where((tau > 0) & (tau < 1), 620*(1-np.clip(tau, 0, 1)**1.7), 0.0)
        age = np.maximum(0.0, t - (self.trigger + self.fall_dur))
        h = self.target + np.where(age > 0, 0.05*np.sin(age*16)*np.exp(-age*4.5), 0.0)
        spawned = (tau > 0).astype(np.float32)
        settled = np.clip(tau*1.6, 0, 1)
        return h, drop, spawned, settled, tau
    def frame(self, f):
        t = f / FPS
        h, drop, aux, settled, tau = self.state(t)
        zoom = 1.0 + 0.05*RA.smooth(self.settle_t, 10.0, t)
        factor = 0.70 + 0.55*np.clip(h, 0, 1.2)
        if self.mode == "fala":
            factor = factor * (1.0 + 0.20*aux)
        if 7.0 < t < 8.6:
            prog = (t-7.0)/1.6
            band = np.exp(-(((self.gx+self.gy) - prog*(GX+GY))/12.0)**2)
            factor = factor * (1.0 + 0.45*band*(self.alpha > 0.25))
        col_base = self.col_air*(1-settled[..., None]) + self.col_final*settled[..., None]
        cols = np.clip(col_base * factor[..., None], 0, 255).astype(np.int32)
        canvas = self.base.copy()
        d = ImageDraw.Draw(canvas)
        cs_z, row_z, elev_z = CS*zoom, ROW_STEP*zoom, ELEV*zoom
        for gyi in range(GY):
            for gxi in range(GX):
                raw_y = TOP + gyi*ROW_STEP - float(h[gyi, gxi])*ELEV - float(drop[gyi, gxi])
                sy = 960 + (raw_y - 960)*zoom
                if sy + cs_z < -20 or sy > H + 40:
                    continue
                sx = 540 + (gxi*CS + CS/2 - 540)*zoom - cs_z/2
                if self.mode == "deszcz" and tau[gyi, gxi] < 1.0:
                    fy = sy + float(drop[gyi, gxi])*zoom      # landing spot (empty while cube is airborne)
                    d.rectangle([sx+1, fy, sx+cs_z-2, fy+row_z-2], fill=(30, 48, 33, 255))
                    if aux[gyi, gxi] <= 0:
                        continue
                c = cols[gyi, gxi]
                top_col = (int(c[0]), int(c[1]), int(c[2]), 255)
                side_col = (int(c[0]*0.48), int(c[1]*0.48), int(c[2]*0.48), 255)
                fh = max(2.0, float(h[gyi, gxi])*elev_z*0.55)
                d.rectangle([sx+1, sy+row_z-1, sx+cs_z-2, sy+row_z-1+fh], fill=side_col)
                d.rectangle([sx+1, sy, sx+cs_z-2, sy+row_z-2], fill=top_col)
        return RA.finish(canvas, f)

REELS = {
    "kostki-fala": ("fala", "rolka-10s-kostki-fala.mp4", "poster-10s-kostki-fala.jpg"),
    "kostki-deszcz": ("deszcz", "rolka-10s-kostki-deszcz.mp4", "poster-10s-kostki-deszcz.jpg"),
}

def trial(name):
    mode, _, _ = REELS[name]; r = CubeField(mode); os.makedirs("/tmp/qa_cubes", exist_ok=True)
    for fr in (20, 90, 150, 210, 285):
        r.frame(fr).save(f"/tmp/qa_cubes/{name}_f{fr}.jpg", quality=88)
    print("trial", name, "done")

def render(name):
    mode, mp4, poster = REELS[name]; r = CubeField(mode)
    out = os.path.join(ROOT, mp4)
    cmd = [FFMPEG, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "27",
           "-preset", "medium", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for f in range(FRAMES):
            if f == 285:
                r.frame(f).save(os.path.join(ROOT, poster), quality=88)
            p.stdin.write(r.frame(f).tobytes())
    finally:
        if p.stdin: p.stdin.close()
    p.wait(); print(name, "rc=", p.returncode, out, os.path.getsize(out))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reel", default="all", choices=["all", *REELS]); ap.add_argument("--trial", action="store_true")
    a = ap.parse_args()
    for n in (list(REELS) if a.reel == "all" else [a.reel]):
        trial(n) if a.trial else render(n)
