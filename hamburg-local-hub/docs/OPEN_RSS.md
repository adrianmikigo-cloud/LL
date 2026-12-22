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

## II tura — nowe i poprawione adresy (2026-12-22)

Druga sonda: 34 kandydatów (poprawione adresy z I tury + nowe). Uwaga: kilka wyników
oznaczonych sondą jako CAPTCHA miało status 200 i długi tekst — to fałszywe alarmy
(słowo-klucz w kodzie strony); poniżej liczymy je jako dostępne.

### AI WORLD (nowe)

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| heise online | DE | https://www.heise.de/newsticker/heise-atom.xml | 200 (153 poz.) | 142 zn. (zajawka) | 200 | EKSTRAKCJA OK (część heise+) |
| Golem.de | DE | https://rss.golem.de/rss.php?feed=RSS2.0 | 200 (38 poz.) | 163 zn. | 200 | EKSTRAKCJA OK |
| How-To Geek | EN | https://feeds.howtogeek.com/howtogeek | 200 (10 poz.) | 321 zn. | 200 | EKSTRAKCJA OK |
| Hugging Face Blog | EN | https://huggingface.co/blog/feed.xml | 200 | krótka | 200 | EKSTRAKCJA OK |
| Rest of World | EN | https://restofworld.org/feed/ | 200 (12 poz.) | 184 zn. | 200 | EKSTRAKCJA OK |
| The Conversation | EN | https://theconversation.com/global/articles.rss | **406** | — | — | BRAK (ten adres/UA) |
| BleepingComputer | EN | https://www.bleepingcomputer.com/feed/ | **403** | — | — | BRAK (blokada feedu) |

### UNKNOWN WORLD (nowe/poprawione)

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| scinexx | DE | https://www.scinexx.de/feed/ | 200 (10 poz.) | **6519 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Archaeology.org | EN | https://www.archaeology.org/feed/ | 200 (10 poz.) | **1319 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Smithsonian (Science) | EN | https://www.smithsonianmag.com/rss/science-nature/ | 200 (21 poz.) | 176 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| Mental Floss | EN | https://www.mentalfloss.com/rss.xml | 200 (78 poz.) | 129 zn. (zajawka) | 200 | EKSTRAKCJA OK |
| Phys.org Biology | EN | https://phys.org/rss-feed/breaking/biology-news/ | 200 (31 poz.) | ~342 zn. (abstrakt) | **403** | FEED OK (abstrakty), artykuł blokada |
| Phys.org Ecology | EN | https://phys.org/rss-feed/biology-news/ecology/ | 200 (31 poz.) | ~286 zn. (abstrakt) | **403** | FEED OK (abstrakty), artykuł blokada |
| Spektrum.de | DE | https://www.spektrum.de/alias/rss/spektrum-de-rss-feed/996406 | 200 (21 poz.) | 162 zn. | błąd pobrania | FEED OK / ARTYKUŁ NIEZWERYFIKOWANY |
| ScienceDaily | EN | https://feeds.sciencedaily.com/sciencedaily | błąd sieci | — | — | BRAK (ten adres) |
| Archeologia Żywa | PL | https://archeologiazywa.pl/feed | błąd sieci | — | — | BRAK (ten adres) |

### ANIMAL PLANET (nowe)

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Dogster | EN | https://www.dogster.com/feed | 200 (31 poz.) | 248 zn. | 200 | EKSTRAKCJA OK |
| Catster | EN | https://www.catster.com/feed | 200 (31 poz.) | 247 zn. | 200 | EKSTRAKCJA OK |
| The Dodo | EN | https://www.thedodo.com/feed | 200 | zajawka | 200 | EKSTRAKCJA OK |
| IFLScience (wariant) | EN | https://www.iflscience.com/feeds/all.xml | **403** | — | — | BRAK (blokada) |

### AUTO FUTURE (nowe)

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Car and Driver | EN | https://www.caranddriver.com/rss/all.xml | 200 (51 poz.) | 105 zn. | 200 | EKSTRAKCJA OK |
| InsideEVs (`/feed/`) | EN | https://insideevs.com/feed/ | **404** | — | — | BRAK (poprawny jest `/rss/` z I tury) |
| Green Car Reports | EN | https://www.greencarreports.com/rss/all.xml | **404** | — | — | BRAK (ten adres) |
| Autoblog | EN | https://www.autoblog.com/rss/ | **403** | — | — | BRAK (blokada) |

### SMART LIFE (nowe)

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Well+Good | EN | https://www.wellandgood.com/feed/ | 200 | zajawka | 200 | EKSTRAKCJA OK |
| Kwestia Smaku | PL | https://www.kwestiasmaku.com/rss.xml | 200 (21 poz.) | nieregularna | **403** | FEED OK, artykuł blokada |
| Ania Gotuje | PL | https://aniagotuje.pl/feed | 200 | nieustalona | pusta odpowiedź | FEED OK / ARTYKUŁ NIEZWERYFIKOWANY |
| The Penny Hoarder | EN | https://www.thepennyhoarder.com/feed/ | 200 | nieustalona | niezweryfikowany | FEED OK / ARTYKUŁ NIEZWERYFIKOWANY |
| Medonet | PL | https://www.medonet.pl/feed/rss | **404** | — | — | BRAK (ten adres) |

### POP CULTURE (nowe/poprawione)

| Źródło | Jęz. | Feed | Feed | Treść w feedzie (mediana) | Artykuł | Ocena |
|---|---|---|---|---|---|---|
| Billboard | EN | https://www.billboard.com/feed/ | 200 (10 poz.) | **2257 zn.** (content) | 200 | **PEŁNY TEKST W FEEDZIE** |
| Pitchfork | EN | https://pitchfork.com/feed/rss | 200 (31 poz.) | 107 zn. | 200 | EKSTRAKCJA OK |
| Rolling Stone | EN | https://www.rollingstone.com/feed/ | 200 (11 poz.) | 115 zn. | 200 | EKSTRAKCJA OK |
| Koreaboo | EN | https://www.koreaboo.com/feed/ | 200 (10 poz.) | 373 zn. | 200 | EKSTRAKCJA OK |
| Popkiller | PL | https://popkiller.pl/feed | **404** | — | — | BRAK (ten adres) |

### Podsumowanie po II turze

- Łącznie sprawdzono 73 kandydatów: **52 feedy działają (200)**, 21 odrzucono (404/403/błąd sieci).
- Nowe pełne teksty w feedzie: **scinexx (DE), Archaeology.org (EN), Billboard (EN)**.
- Poprawione martwe adresy z I tury, które teraz działają: heise (atom), Golem (rss.php),
  Pitchfork (`/feed/rss`), Spektrum (alias), Smithsonian (science-nature), Phys.org
  (tylko abstrakty; artykuły 403), Kwestia Smaku (feed OK, artykuł 403).

Następny krok (opcjonalnie): zamienić ten katalog w przeszukiwalną stronę portalu
(filtrowanie po marce/języku/ocenie) — dane są już w formacie tabeli powyżej.
