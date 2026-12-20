# Długa droga — oczekiwanie w 1080p

Trzyminutowy film: 6 sekund intra (trzy ujęcia), **150 sekund nieprzerwanego najazdu**, dwie plansze po 9 sekund i 6 sekund outro. Wyjście ma 1920 × 1080 i 60 kl./s, z muzyką „Akhet”.

Postacie stoją przy bramie, z opuszczonymi pelerynami. Dla obu przygotowano warianty póz i klatki pośrednie do delikatnych pętli oczekiwania; zastosowano interpolację optyczną obrazów, która może powodować deformacje. Kamera i warstwy poruszają się w 2.5D, nie w rzeczywistej scenie 3D. Niebo okresowo łagodnie się rozjaśnia, dopóki jest widoczne; oświetlenie postaci pozostaje równe. Tła pochodzą z ilustracji 1536 × 864 i są powiększane, szczególnie mocno na końcu, więc 1080p nie oznacza nowych szczegółów. Fragmenty intra mają różne źródłowe rozdzielczości i liczby klatek; wynikowe 60 kl./s nie oznacza, że każda oryginalna klatka intra jest unikalna.

Czcionka Atkinson Hyperlegible, SIL OFL 1.1, znajduje się wraz z licencją w `../oczy-w-swietle/czcionki/`. Klatki i warstwy pośrednie oraz plik samego najazdu można odtworzyć skryptami `wojownik-film/zoom-1080-klatki.py` i `wojownik-film/zoom-1080-czekanie.py`; plansze i montaż generują `zoom-1080-plansze.py` i `zoom-1080-montaz.py`. Montaż wymaga dodatkowo lokalnych plików multimedialnych opisanych w skrypcie (w `/tmp`) oraz Pillow, NumPy, OpenCV i imageio-ffmpeg; osobne pliki Pixabay nie są dystrybuowane w repozytorium.

## Źródła materiałów

- Muzyka: ArizonaGuide (Nate Loper), [Akhet](https://pixabay.com/music/world-akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525/), kopia z [Shadow-Maze](https://github.com/N041M/Shadow-Maze/blob/c2c4c0edc6b2921040ee8bae0f273332d8db1759/CREDITS.md). Możliwe automatyczne zgłoszenia Content ID.
- Intro 1: docorpm2007, [87192](https://pixabay.com/videos/pink-ink-blue-ink-ink-dye-liquid-87192/), kopia z repozytorium `diegofer/multilyrics`.
- Intro 2: adege, [22171](https://pixabay.com/videos/fog-mountain-landscape-time-lapse-22171/), przetworzona kopia 1600 × 900/60 z [aov-showcase-template](https://github.com/JiReN-Liao/aov-showcase-template/blob/2d9a6552085f0f7bd74d0c0f73fe558a9a1a5e30/THIRD_PARTY_NOTICES.md), powiększona do 1080p.
- Intro 3: Engin_Akyurt, [67358](https://pixabay.com/videos/ink-underwater-smoke-plume-67358/), kopia z [projeto_redes_convergentes](https://github.com/Gab-Menezes/projeto_redes_convergentes/tree/f80f0815dbe12007d1bbf1f0f1fcf535b1749a99/subject_videos).
- Outro: animowane statyczne [zdjęcie dymu goranmx](https://pixabay.com/photos/smoke-abstract-background-fumes-298243/).

Materiały Pixabay wykorzystano na zasadach [Pixabay Content License](https://pixabay.com/service/license-summary/); przypisanie kopii według repozytoriów źródłowych, bez bajtowego porównania z oryginałami.
