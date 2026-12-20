# Pomiędzy klatkami — test interpolacji mieczy

Test przedstawia tę samą historię i 10 ujęć co poprzedni film, ale w ujęciach **03 i 07** ruch dobywania broni wykorzystuje wygenerowane klatki pośrednie. Czas filmu: 3:00; 854 × 480, 30 kl./s; czytelne napisy, trzyczęściowe intro, sześć plansz i outro.

## Jak powstały klatki

Dla każdej postaci wykorzystano pięć wcześniej przygotowanych, statycznych ilustracji. Między każdą sąsiednią parą program wygenerował **11 obrazów pośrednich**: razem 49 klatek na postać, w tym pięć póz źródłowych i 44 pośrednie. Przezroczyste PNG 768 × 432 znajdują się w `klatki/wojownik/` i `klatki/straznik/`. W filmie sekwencja każdej postaci trwa około dwóch sekund i następnie zatrzymuje się na ostatniej pozie.

`wojownik-film/interpolacja-mieczy.py` korzysta z dwukierunkowego przepływu optycznego OpenCV DIS. Szacuje on przemieszczenie pikseli pomiędzy rysunkami, odkształca je i miesza; nie generuje prawdziwego modelu 3D ani nie zna anatomii czy konstrukcji miecza. Skrypt `wojownik-film/plynniejsze-miecze.py` składa klatki z wcześniejszym tłem; pozostałe ujęcia są takie same jak w „Spojrzeniu w ostrze”.

**Ograniczenia:** wejściowe obrazy nie są identycznym modelem z kolejnymi pozami. Przy większym ruchu ręki i klingi można zobaczyć podwójne krawędzie, rozmycie, zmianę kształtu miecza albo deformacje. Perspektywa ostrza w kierunku widza pozostaje umownym efektem 2D; interpolacja nie naprawia źle narysowanego ostrza. To materiał testowy do oceny płynności, a nie w pełni poprawna animacja. Dla lepszych rezultatów potrzebne byłyby bardziej spójne pozy lub osobno animowane elementy dłoni i broni.

## Oprawa i źródła

Pozostawiono poprzednią muzykę: ArizonaGuide (Nate Loper), [„Akhet, the Inundation of the Nile - Egyptian Double Reed Flute Music”](https://pixabay.com/music/world-akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525/), [Pixabay Content License](https://pixabay.com/service/license-summary/). Kopia pochodzi z [Shadow-Maze](https://github.com/N041M/Shadow-Maze/blob/c2c4c0edc6b2921040ee8bae0f273332d8db1759/Assets/Shadow%20Maze/Audio/akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525.mp3), przypisanie według [credits](https://github.com/N041M/Shadow-Maze/blob/c2c4c0edc6b2921040ee8bae0f273332d8db1759/CREDITS.md); oryginału nie porównano bajtowo. Mogą wystąpić automatyczne zgłoszenia Content ID.

Intro nadal wykorzystuje fragmenty Pixabay [87192](https://pixabay.com/videos/pink-ink-blue-ink-ink-dye-liquid-87192/), [247797](https://pixabay.com/videos/smoke-fire-dark-overlay-247797/) i [67358](https://pixabay.com/videos/ink-underwater-smoke-plume-67358/). Szczegóły pochodzenia kopii i ich ograniczeń znajdują się w `docs/oczy-w-swietle/README.md`. Outro jest animowaną kompozycją [statycznego zdjęcia dymu goranmx](https://pixabay.com/photos/smoke-abstract-background-fumes-298243/). Teksty w Atkinson Hyperlegible, licencja i czcionki w `docs/oczy-w-swietle/czcionki/`.
