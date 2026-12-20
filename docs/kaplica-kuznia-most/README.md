# Za bramą — kaplica, kuźnia i most w chmurach

[Obejrzyj film MP4](film-kaplica-kuznia-most.mp4) · 10 ujęć · 854 × 480 · 30 kl./s · 2:17

Pięć kolejnych wygenerowanych scenerii: zatopiona kaplica, zimowa wieża, opuszczona kuźnia, most w chmurach i sala posągów. Każda występuje w dwóch ujęciach. Zmieniłam animowane intro oraz muzykę; na końcu pozostaje sześć szczegółowych plansz i znane outro.

## Scenerie, warstwy i pozy

| Czas | Sceneria | Pierwszy plan |
|---|---|---|
| 00:00–00:04 | Nowe intro „Za bramą” | Animowany przesuw obrazu mostu i wejście napisów |
| 00:04–00:16 | Zatopiona kaplica | Nowa posadzka i kamienie; usunięto niepasujący wiszący filar |
| 00:16–00:28 | Zimowa wieża | Nowy filar, kamienie i śnieg na ziemi; dodatkowo drobny padający śnieg |
| 00:28–00:40 | Opuszczona kuźnia | Nowa podłoga, narzędzia i filar; bez animowanego ognia |
| 00:40–00:52 | Most w chmurach | Filar i kamienie z poprzedniej sceny wąwozu |
| 00:52–01:13 | Sala posągów | Nowy kamienny pierwszy plan; 15-sekundowy najazd w ujęciu 10 |
| 01:13–02:13 | Plansze | Faktyczne warstwy i parametry wykonania |
| 02:13–02:17 | Outro | Zachowana animowana plansza dymu z poprzedniej wersji |

Dla każdej scenerii osobno wygenerowano pełne tło i pierwszy plan na zielonym tle. Po wykluczowaniu w kaplicy usunięto oderwany filar, a w scenie mostu zastąpiono nowy przód starszym, ponieważ zasłaniał postacie. Surowe wygenerowane materiały są w `zrodla/`, a faktycznie użyte wycinki w `warstwy/`.

Wykorzystano różne istniejące pozy wojownika i strażnika, z poprawionymi krawędziami: maskę delikatnie zawężono i wygładzono, ograniczając jasną obwódkę. Pozy są **statyczne**, zmieniają się między ujęciami; nie są animacją kończyn. W kaplicy odbicia architektury są namalowane w tle, natomiast postacie nie mają odbić w wodzie.

## Ruch i efekty

Początek każdego ujęcia pokazuje praktycznie całe płótno 1536 × 864 px (skala 0,833×), po czym od pierwszej klatki zaczyna się najazd i boczny przejazd. Współczynniki przesunięcia: tło 0,14, postacie 0,60, przód 1,52. W ujęciu 10 skala tła rośnie do 2,40×, postaci do 2,80×, a przodu do 3,10×. To płaskie plany 2.5D, nie przestrzenne modele; styki i perspektywa pozostają przybliżone. Jedyną dodaną nakładką animowaną w scenach jest drobny śnieg w ujęciach 03–04.

Intro jest nową własną animowaną kompozycją z ilustracji mostu, przyciemnienia i poruszających się napisów; nie jest gotowym klipem stockowym. Outro wykorzystuje [nieruchome zdjęcie dymu goranmx z Pixabay](https://pixabay.com/photos/smoke-abstract-background-fumes-298243/) poruszane w montażu.

## Muzyka

Tym razem powraca inny utwór niż w poprzednim filmie: **DeusLower — [Dark Fantasy Ambient (Dungeon Synth)](https://pixabay.com/music/ambient-dark-fantasy-ambient-dungeon-synth-248213/)**. Użyto [publicznej kopii GitHub](https://github.com/Raurs2/frontier-knight/blob/1eb5997cad7f2a2d374cb5045305ebd77d3490a9/assets/musics/dark-fantasy-ambient-dungeon-synth-248213.mp3); jej zgodności z oryginałem z Pixabay nie sprawdzono bajt po bajcie. Muzyka jest powtórzona z trzysekundowym przejściem i wyciszona na końcu. [Licencja Pixabay](https://pixabay.com/service/license-summary/); automatyczne zgłoszenia Content ID są możliwe.
