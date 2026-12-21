# AIR FORCE – SPACE BATTLE 02

Druga wersja kosmicznej strzelanki HTML5 Canvas. Wersja 01 pozostaje w katalogu `../air-force-space-battle/`. Nie wymaga płatnych usług ani bibliotek zewnętrznych w czasie działania.

## Uruchomienie

W tym katalogu uruchom `python3 -m http.server 8000` i otwórz `http://localhost:8000/`. Moduły JavaScript wymagają serwera HTTP; samo otwarcie pliku HTML może nie działać. Testy mechaniki: `npm test` (Node.js).

## Nowości w wersji 02

Przed rozpoczęciem lub kontynuowaniem lotu widoczna jest odprawa z opisem broni, bonusów, przeciwników i sterowania. HUD pokazuje punkty, liczbę żyć, sektor, broń i jej moc, energię superataku oraz kredyty. Przycisk ⛶ włącza i wyłącza pełny ekran; tam, gdzie przeglądarka nie udostępnia Fullscreen API (np. część przeglądarek na iPhonie), gra korzysta z powiększenia w obrębie strony, które nie ukrywa koniecznie paska przeglądarki. Rekord i zapis wersji 02 są oddzielone od wersji 01.

## Sterowanie

- Strzał: spacja; ruch: strzałki w lewo/prawo lub A/D; superatak: X po naładowaniu do 100%; pauza: Escape lub przycisk na planszy.
- Telefon: przyciski ekranowe lub przesunięcie statku palcem; strzał przyciskiem STRZAŁ, superatak przyciskiem SUPER.
- START rozpoczyna nową grę. CONTINUE wznawia ostatni zapisany punkt kontrolny, o ile istnieje. Rekord, zapis i ustawienia są przechowywane lokalnie w przeglądarce; usunięcie danych przeglądarki je usuwa.
- Ustawienia pozwalają włączyć/wyłączyć efekty i muzykę oraz zmienić scenerię.

Gra zawiera dziesięć sektorów, pięć rodzajów przeciwników, asteroidy oraz bossów w sektorach 3, 6 i 10. Bossowie mają trzy fazy zależne od pozostałego życia.

Przed rozpoczęciem wybierz zwiadowcę, myśliwiec lub szturmowca. Bonusy zmieniają broń na rozrzut albo naprowadzane rakiety; początkową bronią jest laser. Niszczenie przeciwników ładuje superatak. W sklepie między sektorami można kupić moc broni, życie lub szybkość za kredyty zdobyte w walce. Wydawanie kredytów nie zmniejsza wyniku rekordu.

## Pliki i zmiany

`index.html` i `style.css` odpowiadają za interfejs, a `js/engine.js` za mechanikę. Parametry poziomów i przeciwników znajdują się w `js/model.js`, rysowanie w `js/render.js`, dźwięk w `js/audio.js`, sterowanie i menu w `js/main.js`.

W `assets/backgrounds/nebula.png` znajduje się wygenerowana grafika tła. Trzy scenerie to animacje Canvas, **nie filmy Pixabay**. Dźwięki i muzyka są generowane przez Web Audio API. Nie pobrano ani nie wykorzystano filmów Pixabay ani kodu z zewnętrznych bibliotek.

## Publikacja w GitHub Pages

1. Utwórz publiczne repozytorium `air-force-space-battle` na GitHubie.
2. Wgraj **zawartość tego katalogu** do katalogu głównego repozytorium, zachowując strukturę folderów, i zapisz ją na domyślnej gałęzi.
3. W repozytorium wejdź w Settings → Pages → Build and deployment. Wybierz „Deploy from a branch”, domyślną gałąź oraz `/ (root)` i zapisz.
4. Poczekaj na zakończenie wdrożenia. Pages wyświetli rzeczywisty adres strony w ustawieniach. Zmiany w plikach wymagają ponownego wdrożenia.
