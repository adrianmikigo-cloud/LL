# Test ruchu kamery — najazd i ruch w bok

14 sekund, 960 × 540, 30 kl./s. Kamera jedzie do przodu, a następnie przesuwa się w prawo, kierując się na głowę i oczy strażnika. Podłoga, proste filary i prostokątna rama są bryłami wyświetlanymi w perspektywie 3D, co daje rzeczywistą zmianę ich widoku i paralaksę przy ruchu kamery.

To **techniczny test hybrydowy**, nie gotowa pełna scena 3D: postacie i tło to płaskie, nieruchome ilustracje umieszczone w przestrzeni. Postacie nie obracają się zgodnie z nowym kątem kamery, są bez animacji oczekiwania, a oświetlenie jest uproszczone. Geometria jest świadomie bardzo prosta; nie ma realistycznych kamiennych tekstur. Wersja 3D z rzeczywistym obchodzeniem postaci wymagałaby jej modelu przestrzennego, wraz z materiałami i animacją. Tło i postacie powstały na potrzeby wcześniejszego testu w `../zoom-1080-czekanie/` i `../zoom-od-przodu/`.

Muzyka: ArizonaGuide (Nate Loper), [Akhet](https://pixabay.com/music/world-akhet-the-inundation-of-the-nile-egyptian-double-reed-flute-music-176525/), kopia opisana w [README poprzedniego testu](../zoom-1080-czekanie/README.md), [Pixabay Content License](https://pixabay.com/service/license-summary/). Generator `wojownik-film/test-obrot-3d.py` wymaga NumPy, OpenCV, Pillow, imageio-ffmpeg oraz lokalnej kopii muzyki `/tmp/pixabay-akhet-176525.mp3`.

## Wersja filmowa

`test-obrot-3d-filmowy.mp4` zachowuje identyczny ruch kamery i muzykę; dodaje chłodniejszą korekcję barwną, subtelną winietę i ziarno, miękką mgłę oraz poświatę za postaciami. Dalekie tło rozmyto dla wrażenia głębi ostrości — to efekt 2D, a nie symulacja optyczna. Plany postaci nadal są płaskie i nieruchome. Źródło: `wojownik-film/test-obrot-3d-filmowy.py`.
