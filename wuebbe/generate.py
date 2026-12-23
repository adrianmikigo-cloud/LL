#!/usr/bin/env python3
"""Generator strony Wübbe GmbH.

Buduje statyczny plik index.html na podstawie plików w katalogu img/.
Użycie:  python3 generate.py
Wymaga tylko biblioteki standardowej Pythona.
"""
from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMG_DIR = ROOT / "img"
OUT = ROOT / "index.html"

COMPANY = "Wübbe GmbH"
TAGLINE = "Forst und Landschaftspflege"

# Zdjęcia użyte w konkretnych miejscach strony (nazwy plików w img/).
HERO = "Titelbild-4-1500x430.jpg"
LOGO = "Logo_Wuebbe_weiss-1.png"

SECTIONS = [
    {
        "id": "leistungen",
        "title": "Leistungen",
        "text": "Wir pflegen Wälder, Straßenränder, Gewässer und Landschaften – "
                "vom Fällen und Aufarbeiten über Mulchen bis zum Wegebau.",
        "images": ["IMG-20221113-WA0003-1030x685.jpg",
                   "IMG-20221104-WA0036-1030x773.jpg",
                   "Titelbild-min.jpg"],
    },
    {
        "id": "energie",
        "title": "Erneuerbare Energie aus eigener Produktion",
        "text": "Holz und Biomasse aus der Pflege unserer Flächen werden zu "
                "Hackschnitzeln verarbeitet – im Kreislauf der Natur.",
        "images": ["IMG-20221103-WA0083-1-773x1030.jpg",
                   "Titelbild-2-1500x430.jpg",
                   "IMG-20220621-WA0121-1030x685.jpg"],
    },
    {
        "id": "gewaesser",
        "title": "Naturschutz und Gewässerpflege",
        "text": "Renaturierung von Bächen, Uferbefestigungen mit Naturstein "
                "und die Pflege von Feuchtgebieten.",
        "images": ["pa_nebel_04-1.jpg",
                   "IMG-20211016-WA0011-1030x773.jpg",
                   "Titelbild-5-1500x430.jpg"],
    },
]

GALLERY_TITLE = "Galerie"

# Obrazy, które nie trafiają do galerii (logo, banery, już użyte).
EXCLUDE_FROM_GALLERY = {LOGO, HERO} | {
    img for s in SECTIONS for img in s["images"]
}

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def image_files() -> list[str]:
    if not IMG_DIR.is_dir():
        return []
    return sorted(p.name for p in IMG_DIR.iterdir()
                  if p.suffix.lower() in IMAGE_EXT and p.is_file())


def img_tag(name: str, alt: str, cls: str = "", lazy: bool = True) -> str:
    loading = ' loading="lazy"' if lazy else ""
    return (f'<img src="img/{html.escape(name)}" alt="{html.escape(alt)}"'
            f' class="{cls}"{loading}>')


def render_sections() -> str:
    parts = []
    for s in SECTIONS:
        existing = [i for i in s["images"] if (IMG_DIR / i).is_file()]
        figures = "".join(
            f'<figure>{img_tag(i, s["title"])}</figure>' for i in existing
        )
        parts.append(
            f'<section id="{s["id"]}" class="section">'
            f'<div class="container">'
            f'<h2>{html.escape(s["title"])}</h2>'
            f'<p class="lead">{html.escape(s["text"])}</p>'
            f'<div class="grid3">{figures}</div>'
            f'</div></section>'
        )
    return "\n".join(parts)


def render_gallery() -> str:
    items = [f for f in image_files() if f not in EXCLUDE_FROM_GALLERY]
    if not items:
        return ""
    figures = "".join(
        f'<figure>{img_tag(f, f"{COMPANY} Projektfoto {n}")}</figure>'
        for n, f in enumerate(items, start=1)
    )
    return (
        '<section id="galerie" class="section alt">'
        '<div class="container">'
        f'<h2>{GALLERY_TITLE}</h2>'
        f'<div class="grid4">{figures}</div>'
        '</div></section>'
    )


def render() -> str:
    logo = (f'<img src="img/{LOGO}" alt="{COMPANY} Logo" class="logo">'
            if (IMG_DIR / LOGO).is_file() else
            f'<span class="brand">{COMPANY}</span>')
    hero = img_tag(HERO, f"{COMPANY} – {TAGLINE}", cls="hero-img", lazy=False)
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{COMPANY} – {TAGLINE}</title>
<meta name="description" content="{COMPANY}: {TAGLINE}, erneuerbare Energie aus eigener Produktion.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="site-header">
  <div class="container nav">
    <a href="#top" class="brand-link">{logo}</a>
    <nav>
      <a href="#leistungen">Leistungen</a>
      <a href="#energie">Energie</a>
      <a href="#gewaesser">Gewässer</a>
      <a href="#galerie">Galerie</a>
      <a href="#kontakt">Kontakt</a>
    </nav>
  </div>
</header>
<main id="top">
  <div class="hero">
    {hero}
    <div class="hero-text">
      <h1>{COMPANY}</h1>
      <p>{TAGLINE}</p>
      <p class="sub">Erneuerbare Energie aus eigener Produktion im Kreislauf der Natur</p>
    </div>
  </div>
{render_sections()}
{render_gallery()}
  <section id="kontakt" class="section contact">
    <div class="container">
      <h2>Kontakt</h2>
      <p>{COMPANY}<br>Hamburg, Deutschland</p>
      <p class="muted">Kontaktdaten bitte hier ergänzen.</p>
    </div>
  </section>
</main>
<footer class="site-footer">
  <div class="container">&copy; {COMPANY} · {TAGLINE}</div>
</footer>
</body>
</html>
"""


def main() -> None:
    OUT.write_text(render(), encoding="utf-8")
    print(f"Zapisano {OUT.relative_to(ROOT)} "
          f"({len(image_files())} obrazów w img/)")


if __name__ == "__main__":
    main()
