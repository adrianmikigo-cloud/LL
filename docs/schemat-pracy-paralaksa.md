# LL — schemat pracy: scena 2.5D parallax

Ten dokument opisuje uzgodniony sposób pracy nad kolejnymi ujęciami. Celem jest spójna scena z czytelną głębią, a nie nakładanie przypadkowych wycinków na spłaszczone tło.

## 1. Plan ujęcia

- Ustalić kadr, historię, kierunek i zakres ruchu kamery, położenie postaci oraz kolejność planów.
- Zaplanować scenę jako całość: perspektywę, światło, linię ziemi i skalę elementów. Nie łączyć różnych pięter ani sklepienia jako poruszających się względem siebie fragmentów tej samej powierzchni.
- Wybrać przygotowanie: **jedna ilustracja i wycinanie** albo **scena zaprojektowana od początku z niezależnych warstw**. Nie przedstawiać jednej metody jako drugiej.

## 2. Przygotowanie grafiki i warstw

1. Przygotować odległe tło, plan środkowy, postać, pierwszy plan i atmosferę. Niebo lub kolejne plany wydzielić, gdy scena tego wymaga.
2. Jeśli rozdzielamy istniejącą ilustrację, zamaskować obiekty i wiarygodnie uzupełnić miejsca zasłonięte przez wycięte elementy. Sprawdzić, co odsłoni planowany ruch. Gdy tło powstaje niezależnie i jest pełne, rekonstrukcja nie musi być potrzebna.
3. Zachować wspólne płótno i zgodne pozycje wszystkich warstw. Zapisać PNG z alfą; tło może być nieprzezroczyste. Nie przycinać osobno płótna warstw przeznaczonych do automatycznego nakładania.
4. Przygotować zapas poza kadrem, zwykle 10–20% na stronę zależnie od ruchu, i zweryfikować go dla rzeczywistych przesunięć. Jeśli źródło ma mniejszą rozdzielczość, opisać ewentualne powiększanie; nie nazywać go natywnym 4K.
5. Poprawić maski, zielone obwódki, przerwy, styki i linie podłoża. Wyraźnie zaznaczyć, kiedy zakrycie nóg wynika z pierwszego planu, a nie z niedopasowania postaci.

## 3. Próba ruchu

- Złożyć scenę w pozycji zerowej i sprawdzić zgodność perspektywy i połączeń.
- Użyć jednego zaplanowanego ruchu kamery: dalsze plany reagują słabiej, bliższe silniej. Postać pozostaje przypisana do swojego planu; nie przesuwać jej względem podłoża tak, aby sprawiała wrażenie lewitowania.
- Zacząć od subtelnego ruchu 5–10 sekund, a następnie sprawdzić początek, środek, koniec i odtwarzanie całego filmu. Testować każdą krawędź i ewentualne odsłonięte miejsca, szczególnie przy zmianie prędkości lub zoomie.
- Atmosferę animować niezależnie, bez udawania, że statyczne części postaci są animowane.

## 4. Wydanie

- Zachować scenę złożoną, warstwy, skrypt/projekt, parametry i film. Udostępnić użytkownikowi link oraz, w razie potrzeby, ZIP z warstwami.
- Podać rzeczywistą rozdzielczość, czas trwania, obecność lub brak dźwięku, zastosowaną metodę i znane niedoskonałości. Podawać źródło i warunki użycia muzyki, jeśli jej użyto.
- Mapa głębi, PSD i kamera 3D są opcjonalne. Nie przedstawiać ich jako wykonanych, jeśli ich nie przygotowano; mapa głębi nie zastępuje uzupełnienia zasłoniętego tła.
- Utrzymywać źródła, które umożliwiają późniejsze poprawki. Przed opublikowaniem sprawdzić film oraz poprawność archiwum i wdrożenia.

## Przykład: nowa scena z wojownikiem

`docs/nowa-scena-paralaksa/warstwy/` — pięć warstw 1536 × 864, wspólne płótno; wyjście wideo 1280 × 720, więc zapas wynosi 128 pikseli poziomo i 72 pionowo na stronę. Złożona scena: `scena-zlozona.jpg`; film: `animacja.mp4`; skrypt: `wojownik-film/nowa-scena-warstwowa.py`.

To scena zaprojektowana z osobno generowanych planów, nie automatyczny podział jednego obrazu: tło jest samodzielną pełną ilustracją, ruiny i skały wycięto z zieleni, wojownika wykorzystano z istniejącego PNG, mgłę utworzono proceduralnie. Obrazy źródłowe otoczenia wygenerowano w rozmiarze 1376 × 768 i przeskalowano na wspólne płótno. Nie wykonano tu rekonstrukcji z jednego zdjęcia, mapy głębi ani pliku PSD. Postać jest statyczna, a dół nóg przesłania pierwszy plan. To wstępny test, nie bezbłędna rekonstrukcja przestrzeni.

## Przykład: płynniejsze ujęcia tej samej sceny

`wojownik-film/nowa-scena-ujecia-plynne.py` renderuje trzy próby 1280 × 720 przy 30 fps: przejazd, zoom i połączenie obu. Wykorzystuje współrzędne ułamkowe i interpolację; minimalne odkształcenie całej postaci sugeruje oddech, ale nie jest osobnym rigowaniem ciała. Filmy są nieme i nie są gwarancją płynnego odtwarzania na każdym urządzeniu.

## Przykład: dziesięć prób z dwiema postaciami

`wojownik-film/dziesiec-ujec-dwie-postacie.py` renderuje dziesięć niemych prób 1280 × 720 / 30 fps. Pięć teł wykorzystano z wcześniejszych prób, pięć wygenerowano ponownie. Każde tło jest spłaszczoną ilustracją; postacie, wybrane elementy pierwszego planu i efekty są osobnymi warstwami. To szybkie testy kompozycji, nie precyzyjna segmentacja wszystkich planów ani uzupełnianie zasłoniętych fragmentów oryginalnego zdjęcia. Ruch sugerujący oddech odkształca całe ilustracje, nie animuje osobno kończyn.

## Preferencja dla kolejnych testów

Użytkownik prosi, aby w każdym filmiku było 10 ujęć i żeby wymieniać użyte efekty. Do wersji testowych można stosować 480p; należy odróżniać nowe scenerie od wykorzystanych ponownie i wskazywać ograniczenia animacji oraz źródło muzyki.

## Ostatnia korekta efektów

Użytkownik odrzucił dodatkowe nakładki (m.in. ogniki, runy i smugi): w kolejnej wersji zostawiono tylko śnieg oraz ruch kamery i planów. Woli większe i szczegółowe plansze końcowe wykorzystujące powierzchnię ekranu, dokładnie opisujące warstwy, ruch i pracę wykonaną w scenie. Wzorcowa wersja: `docs/czyste-plany-snieg/README.md`.
