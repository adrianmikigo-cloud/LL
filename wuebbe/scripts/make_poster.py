#!/usr/bin/env python3
"""Generuje planszę reklamową 4K (3840x2160, 16:9) Wübbe GmbH.

Oryginalne zdjęcia i oryginalne logo (PNG z przezroczystym tłem) są
nakładane bez przeróbek. Tło, światło, mgła, iskry i typografia powstają
programowo, dzięki czemu napisy są ostre i dokładnie takie, jakie podano.

Użycie:  /tmp/venv/bin/python scripts/make_poster.py  (wymaga pillow, numpy)
"""
from __future__ import annotations

import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "img"
ADS = IMG / "ads"
OUT = ADS / "plansza-reklamowa-4k.png"

W, H = 3840, 2160
DEJAVU_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LIME = (149, 193, 31)
WHITE = (255, 255, 255)
random.seed(7)
np.random.seed(7)


def photo(path: Path, width: int, grade: bool = True) -> Image.Image:
    im = Image.open(path).convert("RGB")
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    if grade:
        im = ImageEnhance.Contrast(im).enhance(1.12)
        im = ImageEnhance.Color(im).enhance(1.05)
    return im


def framed(im: Image.Image, border: int = 6) -> Image.Image:
    """Dodaje cienką metaliczną ramkę i głęboki cień."""
    w, h = im.size
    out = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    frame = Image.new("RGBA", out.size, (200, 210, 190, 255))
    out.paste(frame, (0, 0))
    out.paste(im.convert("RGBA"), (border, border))
    shadow = Image.new("RGBA", (out.width + 160, out.height + 160), (0, 0, 0, 0))
    mask = Image.new("L", shadow.size, 0)
    ImageDraw.Draw(mask).rectangle([80, 100, 80 + out.width, 100 + out.height], fill=190)
    mask = mask.filter(ImageFilter.GaussianBlur(40))
    shadow.putalpha(mask)
    shadow.alpha_composite(out, (80, 80))
    return shadow


def place(canvas: Image.Image, layer: Image.Image, xy: tuple[int, int]) -> None:
    canvas.alpha_composite(layer, xy)


def background() -> Image.Image:
    """Ciemne tło z zielonym blaskiem, gradientem i mgłą."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.zeros((H, W, 3), np.float32)
    base[..., 0] = 4 + 6 * (x / W)
    base[..., 1] = 8 + 10 * (1 - y / H)
    base[..., 2] = 6 + 4 * (x / W)
    # zielony blask za główną fotografią
    cx, cy = 2750, 1000
    d = np.sqrt(((x - cx) / 1500) ** 2 + ((y - cy) / 900) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 2.2
    base += glow[..., None] * np.array([40, 75, 12], np.float32)
    # lekka mgła: rozmyty szum o niskiej rozdzielczości
    noise = np.random.rand(H // 80 + 1, W // 80 + 1).astype(np.float32)
    fog = Image.fromarray((noise * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    fog = fog.filter(ImageFilter.GaussianBlur(120))
    f = np.asarray(fog).astype(np.float32) / 255.0
    base += (f[..., None] - 0.5) * np.array([10, 14, 8], np.float32) + 6
    # winieta
    v = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    base *= np.clip(1.15 - 0.45 * v, 0.3, 1)[..., None]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    return img


def light_streaks(canvas: Image.Image) -> None:
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(6):
        x0 = 1500 + i * 280 + random.randint(-60, 60)
        d.line([(x0, 0), (x0 + 900, H)], fill=(180, 230, 60, 18 + 6 * (i % 3)), width=random.randint(3, 10))
    layer = layer.filter(ImageFilter.GaussianBlur(6))
    canvas.alpha_composite(layer)


def sparks(canvas: Image.Image, region: tuple[int, int, int, int], n: int = 260) -> None:
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = region
    for _ in range(n):
        x = random.randint(x0, x1)
        y = random.randint(y0, y1)
        r = random.choice([1, 1, 2, 2, 3, 4])
        a = random.randint(90, 255)
        col = random.choice([(255, 240, 180), (220, 255, 120), (255, 200, 90)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(*col, a))
    glow = layer.filter(ImageFilter.GaussianBlur(5))
    canvas.alpha_composite(glow)
    canvas.alpha_composite(layer)


def text_block(canvas: Image.Image) -> None:
    d = ImageDraw.Draw(canvas)
    f_big = ImageFont.truetype(DEJAVU_B, 210)
    f_mid = ImageFont.truetype(DEJAVU_B, 92)
    f_small = ImageFont.truetype(DEJAVU_B, 64)
    f_tag = ImageFont.truetype(DEJAVU, 58)

    x = 170
    # Slogan: POTĘGA • SIŁA • MOC • PRESTIŻ
    d.text((x, 1000), "POTĘGA • SIŁA • MOC", font=f_small, fill=LIME)
    d.text((x, 1090), "PRESTIŻ", font=f_small, fill=WHITE)
    # Duża typografia
    d.text((x - 6, 1190), "WIELKIE", font=f_big, fill=WHITE)
    d.text((x - 6, 1390), "PROJEKTY", font=f_big, fill=LIME)
    # Hasło główne
    d.rectangle([x, 1700, x + 1000, 1706], fill=LIME)
    d.text((x, 1740), "JESTEŚMY FIRMĄ,", font=f_mid, fill=WHITE)
    d.text((x, 1845), "KTÓRA ROBI WIELKIE RZECZY", font=f_mid, fill=WHITE)
    d.text((x, 1985), "Forst und Landschaftspflege · Erneuerbare Energie", font=f_tag, fill=(200, 210, 190))


def main() -> None:
    canvas = background()
    light_streaks(canvas)

    # Zdjęcie główne (dominujące)
    main_img = framed(photo(ADS / "IMG_20200609_093717787_HDR-1030x773.jpg", 1960))
    place(canvas, main_img, (1640, 230))

    # Zdjęcia uzupełniające
    sun = framed(photo(ADS / "14079720_1158724877532965_8191427875346319870_n.jpg", 780))
    place(canvas, sun, (1460, 1130))
    root = framed(photo(ADS / "IMG_20220929_101543-1030x773.jpg", 700))
    place(canvas, root, (2950, 1420))

    # Iskry wokół zdjęć
    sparks(canvas, (1500, 120, 3700, 2050), n=320)

    # Logo – oryginalny plik z przezroczystym tłem
    logo = Image.open(IMG / "Logo_Wuebbe_weiss-1.png").convert("RGBA")
    logo_w = 900
    logo = logo.resize((logo_w, round(logo.height * logo_w / logo.width)), Image.LANCZOS)
    canvas.alpha_composite(logo, (150, 130))

    text_block(canvas)

    # Subtelne ziarno filmowe
    arr = np.asarray(canvas.convert("RGB")).astype(np.float32)
    arr += np.random.normal(0, 3.0, arr.shape[:2])[..., None]
    final = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    final.save(OUT, optimize=True)
    print(f"Zapisano {OUT.relative_to(ROOT)} {final.size}")


if __name__ == "__main__":
    main()
