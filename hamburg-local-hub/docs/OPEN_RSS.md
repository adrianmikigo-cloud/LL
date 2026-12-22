# Katalog otwartych RSS — zweryfikowane źródła

Zweryfikowano **2026-12-22** z GitHub Actions (User-Agent przeglądarkowy, tak jak pobiera portal).
Dla każdego kandydata sprawdzono: status feedu, liczbę pozycji, **medianę długości treści w feedzie**
(`content:encoded`, a gdy brak — `description`) oraz status i długość najnowszego artykułu.
Samych tekstów nie kopiowano — tylko statusy i długości.

**Oceny:**
- **PEŁNY TEKST W FEEDZIE** — mediana treści w kanale ≥ ok. 600 znaków; portal nie musi pobierać oryginału.
- **EKSTRAKCJA OK** — feed daje tylko zajawkę, ale artykuł z oryginału jest dostępny i czysty po ekstrakcji.
- **FEED OK / ARTYKUŁ NIEZWERYFIKOWANY** — kanał działa, ale sonda nie potwierdziła pobrania artykułu.
- **BRAK** — ten adres zwrócił 404/403 (niezgadnięta ścieżka albo feed wyłączony).

Uwaga: „artykuł dostępny” oznacza, że serwer wpuszcza pobieranie. Kwestie paywalla i licencji
(przedruk/przetworzenie) to osobna ocena — patrz `AI_MEDIA_NETWORK.md`, poprawki pkt 4–5.

## AI WORLD

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Ars Technica | EN | https://feeds.arstechnica.com/arstechnica/index | 200 (20 poz.) | **1034 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| MIT Technology Review | EN | https://www.technologyreview.com/feed/ | 200 (10 poz.) | **5897 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| TechCrunch | EN | https://techcrunch.com/feed/ | 200 (21 poz.) | 132 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| The Verge | EN | https://www.theverge.com/rss/index.xml | 200 | zajawka | 200 | EKSTRAKCJA OK |
| Wired | EN | https://www.wired.com/feed/rss | 200 (51 poz.) | 137 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| Spider's Web | PL | https://www.spidersweb.pl/feed | 200 (51 poz.) | 77 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| Antyweb | PL | https://antyweb.pl/feed | 200 (99 poz.) | 152 zn. | 200 | EKSTRAKCJA OK |
| t3n | DE | https://t3n.de/rss.xml | 200 (21 poz.) | 228 zn. | błąd pobrania | FEED OK / ARTYKUŁ NIEZWERYFIKOWANY |
| heise online | DE | https://www.heise.de/rss/heise.rss | **404** | — | — | BRAK (ten adres) |
| Golem.de | DE | https://www.golem.de/rss/detail.php?type=rss2 | **404** | — | — | BRAK (ten adres) |

## UNKNOWN WORLD

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Live Science | EN | https://www.livescience.com/feeds.xml | 200 (50 poz.) | **4992 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Ars Technica Science | EN | https://feeds.arstechnica.com/arstechnica/science | 200 (20 poz.) | **1196 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| ScienceAlert | EN | https://www.sciencealert.com/feed | 200 (11 poz.) | 157 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| Nauka w Polsce (PAP) | PL | https://naukawpolsce.pap.pl/rss.xml | 200 (10 poz.) | **711 zn.** (description) | 200 | **DŁUGA TREŚĆ W FEEDZIE** |
| Focus | PL | https://www.focus.pl/feed | 200 (51 poz.) | **756 zn.** (description) | 200 | **DŁUGA TREŚĆ W FEEDZIE** |
| Smithsonian Magazine | EN | https://www.smithsonianmag.com/rss/full | **404** | — | — | BRAK (ten adres) |
| Spektrum der Wissenschaft | DE | https://www.spektrum.de/feed/rss/ | **404** | — | — | BRAK (ten adres) |

## ANIMAL PLANET

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Mongabay | EN | https://news.mongabay.com/feed/ | 200 (32 poz.) | **1631 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| ZME Science | EN | https://www.zmescience.com/feed | 200 (21 poz.) | 89 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| Ekologia.pl | PL | https://ekologia.pl/feed | 200 | nieustalona | niezweryfikowany | FEED OK / ARTYKUŁ NIEZWERYFIKOWANY |
| IFLScience | EN | https://www.iflscience.com/feed | **403** | — | — | BRAK (blokada feedu) |
| Phys.org Ecology | EN | https://phys.org/rss-feed/ecology-news/ | **404** | — | — | BRAK (ten adres) |

## AUTO FUTURE

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| WysokieNapięcie | PL | https://wysokienapiecie.pl/rss | 200 (10 poz.) | **9201 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Elektroauto-News | DE | https://www.elektroauto-news.net/feed | 200 (18 poz.) | **3340 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Electrek | EN | https://electrek.co/feed/ | 200 (151 poz.) | 256 zn. | 200 | EKSTRAKCJA OK |
| Jalopnik | EN | https://jalopnik.com/rss | 200 (20 poz.) | 148 zn. | 200 | EKSTRAKCJA OK |
| Elektrowóz | PL | https://elektrowoz.pl/feed/ | 200 (11 poz.) | 332 zn. | 200 | EKSTRAKCJA OK |
| InsideEVs | EN | https://insideevs.com/rss/ | 200 | nieustalona | niezweryfikowany | FEED OK / ARTYKUŁ NIEZWERYFIKOWANY |
| ecomento | DE | https://ecomento.de/feed/ | 200 | nieustalona | niezweryfikowany | FEED OK / ARTYKUŁ NIEZWERYFIKOWANY |

## SMART LIFE

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Lifehacker | EN | https://lifehacker.com/feed | 200 (100 poz.) | **4370 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Kwestia Smaku | PL | https://www.kwestiasmaku.com/feed | **404** | — | — | BRAK (ten adres) |
| Medonet | PL | https://www.medonet.pl/rss.xml | **404** | — | — | BRAK (ten adres) |
| Lifeline | DE | https://www.lifeline.de/rss.xml | **404** | — | — | BRAK (ten adres) |

## POP CULTURE

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| NME | EN | https://www.nme.com/feed | 200 (10 poz.) | **2999 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Stereogum | EN | https://www.stereogum.com/feed/ | 200 (41 poz.) | 100 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| Soompi | EN | https://www.soompi.com/feed | 200 (61 poz.) | 544 zn. | 200 | EKSTRAKCJA OK |
| CGM | PL | https://www.cgm.pl/feed | 200 (22 poz.) | 174 zn. | 200 | EKSTRAKCJA OK |
| Pitchfork | EN | https://pitchfork.com/feed/rss/reviews | **404** | — | — | BRAK (ten adres) |

## Podsumowanie

- Sprawdzono 39 kandydatów: **28 feedów działa (200)**, 11 adresów odrzucono (404/403 przy próbie).
- **Pełny tekst od razu w feedzie**: Ars Technica, MIT Technology Review, Live Science, Ars Technica
  Science, Mongabay, WysokieNapięcie, Elektroauto-News, Lifehacker, NME (+ długa treść w `description`:
  Nauka w Polsce, Focus).
- **Feed = zajawka, ale artykuł się pobiera**: TechCrunch, The Verge, Wired, Spider's Web, Antyweb,
  ScienceAlert, ZME Science, Electrek, Jalopnik, Elektrowóz, Stereogum, Soompi, CGM.
- **Do potwierdzenia ręcznie**: t3n, InsideEVs, ecomento, Ekologia.pl (feed działa; sonda nie potwierdziła artykułu).
- Martwe zgadywane adresy wymagają prawdziwej ścieżki kanału, nie zgadywania — heise, Golem,
  Smithsonian, Spektrum, Phys.org, Pitchfork, Kwestia Smaku, Medonet, Lifeline.

Następny krok (opcjonalnie): zamienić ten katalog w przeszukiwalną stronę portalu
(filtrowanie po marce/języku/ocenie) — dane są już w formacie tabeli powyżej.
