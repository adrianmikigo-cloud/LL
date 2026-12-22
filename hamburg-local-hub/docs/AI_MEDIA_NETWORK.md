# AI MEDIA NETWORK — poprawki do koncepcji

Tylko zmiany względem koncepcji „AI MEDIA NETWORK”. Reszta koncepcji bez zmian.

## 1. Backend i stack (pkt 7)

- **Start: GitHub Actions (Python) + GitHub Pages**, nie Cloudflare Workers.
- Workers to środowisko JS — **Trafilatura tam nie działa**; Readability w JS to osobny byt.
- **FFmpeg nie w Workers** (limity CPU/czasu). Wideo: runner Actions albo osobna usługa renderująca.
- Cloudflare (Workers + D1 + R2) wprowadzamy dopiero, gdy panel/API przekroczy możliwości statyki + Actions.
- Sekrety: tylko zmienne środowiskowe backendu/Actions; nigdy w repo ani w kodzie frontendowym.

## 2. Panel administracyjny (pkt 6)

- Najpierw **minimalny Inbox**: lista materiałów ze statusami i akcjami `Akceptuj / Odrzuć / Ponów ekstrakcję`. Pełny admin (15 modułów) dopiero przy realnym wolumenie.
- Dodać status **`QUARANTINE`** (niska jakość ekstrakcji) jako osobny od `NEW`.
- Akceptacja **osobno per format** (tekst / grafika / wideo) — doprecyzowanie statusów.

## 3. Wielojęzyczność (pkt 5)

- Model danych i URLe wielojęzyczne od razu, ale **publikacja etapami**: PL na start, DE jako drugi, EN później; ES/FR dopiero po wykazaniu popytu.
- Każda wersja językowa = osobny produkt z własną akceptacją; brak publikacji automatycznych tłumaczeń niskiej jakości (zgodnie z koncepcją — doprecyzowanie: próg jakości per język, nie globalnie).

## 4. Ekstrakcja i dobór źródeł (pkt 3)

- Kryterium wyboru źródeł: preferować kanały z pełną treścią (full-content RSS, komunikaty instytucji, CC/Wikimedia/Wikipedia, agencje). Źródła za paywallem traktować wyłącznie jako źródło zajawki + linku.
- **Rejestr per domena** w konfiguracji źródła: znana blokada (403/WAF), paywall, własny `user_agent`, reguły kontenera. Okresowa sonda dostępności.
- Trafilatura i Readability **równolegle** (+ JSON-LD `articleBody`); każdy kandydat z **oceną jakości** (długość, stosunek tekstu do linków, brak nagłówków ramek na starcie). Poniżej progu → `QUARANTINE`, bez uzupełniania brakujących zdań.

## 5. AI Editor — zasady prawne i jakościowe (pkt 4A)

- **Zakaz „przepisywania” pojedynczego artykułu.** Materiał = własne opracowanie na faktach, docelowo z min. 2 źródeł, z listą źródeł i linkami; krótkie cytaty dopuszczalne.
- Etykieta AI przy publikacji.
- Każde kluczowe twierdzenie weryfikowalne w źródle (fragment/cytat). Brak źródła → nie publikować. LLM nie zastępuje weryfikacji faktów.

## 6. Grafiki i wideo (pkt 4B–C)

- Media wyłącznie po `APPROVED` tekstu (zgodnie z koncepcją); dodatkowo: przy materiałach stock/licencjonowanych **licencja zapisana w rekordzie** materiału.

## 7. Kolejność wdrożenia (nowy punkt)

MVP etapami, bez budowy całej fabryki na starcie:

1. Jedna marka na istniejącym silniku (RSS → ekstrakcja → bramka jakości → publikacja statyczna).
2. Inbox semi-auto (akceptacja materiału).
3. Grafiki.
4. Shortsy wideo.
5. Multi-brand + ewentualny backend Cloudflare.

## 8. Marka startowa (pkt 2)

- Obok marek globalnych rozważyć start od **niszy polsko-niemieckiej** (region Hamburg/Kociewie): istniejąca publiczność, źródła i przewaga językowa; globalne marki (AI WORLD itd.) jako kolejne wdrożenia na tej samej konfiguracji.

## 9. Koszty i limity (pkt 8)

- Limity per marka i per format w konfiguracji + **twardy dzienny budżet** (tokeny / obrazy / minuty renderowania) z automatycznym zatrzymaniem kolejki po przekroczeniu.
