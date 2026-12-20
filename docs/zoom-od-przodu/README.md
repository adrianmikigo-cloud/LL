# Długa droga — test najazdu

Test trwa dokładnie 3:00 i zawiera **jedno nieprzerwane ujęcie kamery trwające 150 sekund**. Zaczyna się od szerokiego widoku początku pierwszego planu, następnie przechodzi przez kamienną drogę na drugim planie i dociera do postaci przy odległej bramie. Nie ma cięć, resetu zoomu ani powtarzania ujęcia. Film ma także trzy krótkie części intra (razem 6 s), dwie plansze po 9 s i 6-sekundowe outro.

## Warstwy i ruch

- `warstwy/01-przedni-plan.png`: oddzielna podłoga i filary. Początkowo wypełniają przód kadru, powiększają się szybciej niż drugi plan i wychodzą poza kadr. Aby nie zakrywać postaci, odległy środek narysowanej podłogi został stopniowo wygaszony; w miejscu połączenia podłóg może być widoczne dopasowanie.
- `warstwy/02-dalszy-plan.png`: pełny obraz drogi i bramy, z namalowanym tłem także za pierwszym planem. Rozpoczęcie jest szerokie (skala 0,833), koniec wynosi 4,2; daje to około **5-krotne powiększenie** drugiego planu w trakcie ujęcia.
- `warstwy/03-postacie.png`: dwie nieruchome, wcześniej przygotowane postacie umieszczone wysoko, przy odległej bramie na drugim planie. Są oddzielnym obrazem, lecz mają dokładnie tę samą transformację co drugi plan, dlatego nie przesuwają się względem jego podłoża.
- Wszystkie warstwy obejmuje stała, równomierna korekcja kolorów; nie dodano nakładek ani animacji postaci. Napisów nie ma w trakcie samego testu, aby nie zasłaniały planów. Intro, plansze, outro i strona korzystają z czcionki Atkinson Hyperlegible; licencja jest w `docs/oczy-w-swietle/czcionki/OFL.txt`.

To **paralaksa 2.5D**: obrazy są płaskie, a przedni i drugi plan są skalowane z różną prędkością wokół jednego celu. Nie jest to fizyczna kamera przesuwająca się przez prawdziwą, przestrzenną podłogę. Powiększanie rysunku pod koniec może ujawnić mniejszą szczegółowość.

## Muzyka i materiały Pixabay

Bez zmiany względem poprzednich prób: ArizonaGuide (Nate Loper), [„Akhet, the Inundation of the Nile - Egyptian Double Reed Flute Music”](https://pixabay.com/music/world-akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525/), [Pixabay Content License](https://pixabay.com/service/license-summary/). Użyta kopia pochodzi z [Shadow-Maze](https://github.com/N041M/Shadow-Maze/blob/c2c4c0edc6b2921040ee8bae0f273332d8db1759/Assets/Shadow%20Maze/Audio/akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525.mp3), przypisanie według [credits](https://github.com/N041M/Shadow-Maze/blob/c2c4c0edc6b2921040ee8bae0f273332d8db1759/CREDITS.md); nie porównano jej bajtów z oryginałem Pixabay. Możliwe automatyczne zgłoszenia Content ID.

Trzy części intra wykorzystują fragmenty Pixabay [87192](https://pixabay.com/videos/pink-ink-blue-ink-ink-dye-liquid-87192/), [247797](https://pixabay.com/videos/smoke-fire-dark-overlay-247797/) i [67358](https://pixabay.com/videos/ink-underwater-smoke-plume-67358/); szczegóły pochodzenia kopii i ograniczeń opisano w `docs/oczy-w-swietle/README.md`. Outro jest animowaną kompozycją [statycznego zdjęcia dymu goranmx](https://pixabay.com/photos/smoke-abstract-background-fumes-298243/), a nie klipem wideo.
