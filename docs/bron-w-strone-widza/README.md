# Spojrzenie w ostrze

Trzyminutowy motion comic 2.5D: 10 ujęć, trzy krótkie części intra, sześć plansz objaśniających warstwy i outro. Szerokie kadry dwóch przeciwników przeplatają się z frontalnymi ujęciami dobywania miecza oraz zbliżeniami twarzy i oczu. Historia kończy się przed rozpoczęciem walki.

## Nowe klatki i wykonanie

Wygenerowano po pięć frontalnych ilustracji wojownika i strażnika, od dłoni na rękojeści po pozycję z wyciągniętym mieczem; są zapisane w `zrodla/` oraz wycięte na osobnych, jednakowych rozmiarów warstwach w `warstwy/`. Tło i szerokie ujęcia wykorzystują wcześniej przygotowany karawanseraj i pozy z filmu „Przed bitwą”.

- Oddzielne, statyczne rysunki póz są łączone krótkimi przenikaniami. To nie jest płynna animacja szkieletowa; mogą być widoczne przeskoki, podwójne kontury oraz różnice w zbroi, hełmie i kształcie miecza między ilustracjami.
- Frontalne pozy i powolny najazd dają **przybliżony dwuwymiarowy efekt** skierowania miecza ku widzowi. Skrót perspektywiczny jest narysowany w ilustracjach — klinga nie jest modelem 3D, a jej kąt i szerokość są miejscami umowne.
- Zbliżenia pojedynczych postaci kierują się ku głowie i oczom. W szerokim ujęciu 06 kamera przemieszcza się w bok bez zoomu. Postacie, tło i pierwszy plan są osobnymi płaskimi warstwami.
- Stała wspólna korekcja RGB całej klatki daje równomierny kolor na postaciach; nie jest to fizyczne światło 3D. W wybranych ujęciach dodano drobny pył.
- Użyto czcionki Atkinson Hyperlegible w intrze, na planszach, w outrze i na stronie; pliki oraz licencja OFL znajdują się w `docs/oczy-w-swietle/czcionki/`.

## Muzyka i źródła intra

Muzyka pozostaje taka sama: ArizonaGuide (Nate Loper), [„Akhet, the Inundation of the Nile - Egyptian Double Reed Flute Music”](https://pixabay.com/music/world-akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525/), [Pixabay Content License](https://pixabay.com/service/license-summary/). Kopię pozyskano z [Shadow-Maze](https://github.com/N041M/Shadow-Maze/blob/c2c4c0edc6b2921040ee8bae0f273332d8db1759/Assets/Shadow%20Maze/Audio/akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525.mp3), przypisanie według [credits](https://github.com/N041M/Shadow-Maze/blob/c2c4c0edc6b2921040ee8bae0f273332d8db1759/CREDITS.md); bajtów nie porównano z oryginałem. Możliwe jest automatyczne zgłoszenie Content ID.

Intro wykorzystuje trzy fragmenty z Pixabay: [87192](https://pixabay.com/videos/pink-ink-blue-ink-ink-dye-liquid-87192/) (docorpm2007), [247797](https://pixabay.com/videos/smoke-fire-dark-overlay-247797/) (Book_of_Life, pomniejszona animacja WebP) i [67358](https://pixabay.com/videos/ink-underwater-smoke-plume-67358/) (Engin_Akyurt). Szczegóły kopii i ograniczenia opisano w `docs/oczy-w-swietle/README.md`; nie porównano ich bajtowo z oryginałami Pixabay. Outro jest animowaną kompozycją ze [statycznego zdjęcia dymu goranmx z Pixabay](https://pixabay.com/photos/smoke-abstract-background-fumes-298243/), nie filmem stockowym.
