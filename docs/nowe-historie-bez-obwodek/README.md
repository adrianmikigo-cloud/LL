# Kolejne ujęcia — nowe scenerie i poprawione krawędzie

[Obejrzyj film](film-nowe-historie.mp4) · 10 ujęć · 854 × 480 px · 30 kl./s · 2:17  
[Zobacz porównanie krawędzi postaci przed i po](porownanie-krawedzi.jpg)

Pięć nowych scenerii i po dwa ujęcia w każdej, z szerokim początkiem, spokojnym najazdem, osobnym ruchem pierwszego planu oraz sześcioma planszami wyjaśniającymi na końcu. Animowane intro, outro i muzyka pochodzą z poprzedniej wersji.

## Biała obwódka i wygładzenie

Wojownika i czarnego strażnika przeskalowano do rozmiaru ujęć, po czym zastosowano delikatne zawężenie maski alfa o **1 piksel** i lekkie wygładzenie Gaussa. Na półprzezroczystej krawędzi ograniczono jasne pozostałości tła na podstawie barw wnętrza wycięcia. Zmniejsza to widoczną białą ramkę na ciemnym tle; może też nieznacznie zmniejszyć bardzo cienkie detale płaszcza lub ostrza. Nie zmieniono oryginalnych plików postaci. Porównanie wykonano na ciemnym i jasnym tle.

## Nowe scenerie i warstwy

| Czas | Ujęcia | Sceneria i pierwszy plan |
|---|---|---|
| 00:00–00:04 | — | Animowane intro |
| 00:04–00:16 | 01–02 | Latarnia na klifie; osobne kamienie i filar |
| 00:16–00:28 | 03–04 | Zimowa strażnica; osobny filar i kamienie, drobny śnieg |
| 00:28–00:40 | 05–06 | Grobowiec; osobna podłoga, filar i kamienie |
| 00:40–00:52 | 07–08 | Opuszczony ogród; osobne korzenie i filar |
| 00:52–01:13 | 09–10 | Brama w wąwozie; osobny filar i skały, długi najazd w ujęciu 10 |
| 01:13–02:13 | — | Sześć plansz o warstwach i wykonaniu |
| 02:13–02:17 | — | Animowane outro |

Tła są nowo wygenerowane. Osobne pierwsze plany dla zimowej strażnicy, grobowca i bramy również wygenerowano i wykluczowano. Dla latarni oraz ogrodu użyto dopasowanych wycinków z poprzedniego filmu: nowo wygenerowane plany zbyt mocno zasłaniały postacie. Surowe nowe pierwsze plany, także te niewykorzystane, są w `zrodla/`, a plany faktycznie użyte w filmie w `warstwy/`.

Warstwy mają 1536 × 864 px. Początek ujęć pokazuje praktycznie całe płótno (skala 0,833×). Ruch boczny i najazd zaczynają się od pierwszej klatki; współczynniki przesunięcia: tło 0,14, postacie 0,60, przód 1,52. Ujęcie 10 trwa 15 s, z powiększeniem tła do 2,40×, postaci do 2,80× i przodu do 3,10×. Wybrane pozy stojące i klęczące zmieniają się między ujęciami — postacie są statycznymi ilustracjami, bez animacji kończyn. Brak osobnego planu środkowego.

Jedynym dodanym efektem w scenach jest drobny śnieg w ujęciach 03–04. To płaski animatik 2.5D, nie pełna rekonstrukcja 3D; cienie, położenie stóp i perspektywa są przybliżone, a w długim zbliżeniu drobne krawędzie mogą nadal wymagać ręcznej korekty.

## Źródła

- Animowane intro i outro wykorzystują nieruchome [zdjęcie dymu goranmx z Pixabay](https://pixabay.com/photos/smoke-abstract-background-fumes-298243/), poruszane w montażu; nie jest to nagranie wideo.
- Muzyka: WELC0MEИ0, [221109 - Piano / Gothic / Fantasy / Mystery / Horror](https://pixabay.com/music/solo-piano-221109-piano-gothic-fantasy-mystery-horror-155650/). Wykorzystano [kopię hub.mp3](https://github.com/w0zzah/Nun_But_Blood/blob/d42400d4ed62df05f5937b3de7c3cd18a5e7af99/src/main/resources/audio/hub.mp3), którą autor repozytorium przypisuje temu utworowi; bez porównania z oryginałem Pixabay. [Licencja Pixabay](https://pixabay.com/service/license-summary/).
- Wycięcia i ponownie użyte warstwy: [poprzedni film](../nowe-scenerie-naturalne/README.md).
