# Zewnętrzny cron jako zabezpieczenie automatyki

Cel: collect (czytanie RSS → zapis → audyt → publikacja na Pages) ma działać,
nawet gdy zawiedzie zegar GitHuba **i** gdy nie działa sandbox czatu.

Warstwy wyzwalania (każda niezależna infrastrukturalnie):

1. GitHub cron `*/15` (workflow Collect) — dziś zawodny, gubi sloty.
2. GitHub watchdog (cron przesunięty o 2 min) — ten sam scheduler GitHuba.
3. Scheduler czatu (proces w sandboxie Areny) — żyje tylko z sesją czatu.
4. **Zewnętrzny cron (ten dokument)** — osobny serwis, osobny zegar, wywołuje
   nasz workflow przez oficjalne API GitHuba (workflow_dispatch).

## Co trzeba zrobić (ok. 5 minut, jednorazowo)

### Krok 1: konto w cron-job.org

Załóż darmowe konto na https://cron-job.org (własny e-mail/hasło — nie podawaj
ich na czacie, nie są potrzebne).

### Krok 2: token GitHub ograniczony tylko do tego repo

Token pozwala serwisowi zewnętrznemu odpalać workflow. Tworzymy go z
najmniejszym możliwym zakresem:

1. GitHub → avatar (prawy górny róg) → **Settings** → na dole po lewej
   **Developer settings** → **Personal access tokens → Fine-grained tokens**
   → **Generate new token**.
2. **Resource owner:** Twoje konto (`adrianmikigo-cloud`).
3. **Repository access:** *Only select repositories* → zaznacz tylko `LL`.
4. **Repository permissions:** ustaw tylko **Actions = Read and write**
   (nic więcej nie jest potrzebne).
5. **Expiration:** np. maksymalny dozwolony okres (do roku). Zapisz datę
   rotacji — po wygaśnięciu cron-job.org zacznie dostawać odpowiedź 401
   (objaw: błędy 401 w historii wywołań).
6. Wygeneruj i **skopiuj token od razu** (pokazuje się tylko raz).

Zasady bezpieczeństwa:

- Token wpisujesz **wyłącznie** w ustawieniach cron-job.org.
- **Nie** wpisuj go na czacie, **nie** commituj do repo, nikomu go nie wysyłaj.
- Przy podejrzeniu wycieku: GitHub → Settings → Developer settings → token →
  **Revoke**, wygeneruj nowy i podmień w cron-job.org.
- Zakres jest celowo minimalny: tym tokenem można tylko odpalać workflow
  (uruchamiać istniejące workflow z `main`) w tym jednym repo.

### Krok 3: zadanie cron w cron-job.org

Utwórz zadanie (Create cron job) z tymi ustawieniami:

- **Title:** `HLH Collect ODPAL`
- **Schedule (zalecane):** co 30 minut, w minutach **07 i 37**
  (przesunięte względem slotów GitHuba `:00/:15/:30/:45` i watchdoga).
  Jeśli chcesz maksymalnej świeżości niezależnie od GitHuba, ustaw zamiast
  tego co 15 minut: `07, 22, 37, 52`. due-check w środku workflow chroni
  przed zbędnymi pobraniami.
- **Request method:** `POST`
- **URL:**
  `https://api.github.com/repos/adrianmikigo-cloud/LL/actions/workflows/hamburg-collect-and-deploy.yml/dispatches`
- **Headers** (każdy w osobnym wierszu):
  - `Authorization: Bearer <TWÓJ_TOKEN>`
  - `Accept: application/vnd.github+json`
  - `X-GitHub-Api-Version: 2022-11-28`
  - `Content-Type: application/json`
- **Request body:**
  ```json
  {"ref":"main"}
  ```

Oczekiwana odpowiedź: **204 No Content**. W historii wywołań cron-job.org
dobry run widać jako status 204, a po chwili w zakładce Actions repo pojawia
się nowy run workflow „Collect & Deploy” (uruchomiony przez właściciela
tokena). Napisz potem na czacie „status”, a zweryfikuję run i publikację.

## Awaria samego cron-job.org

Pojedynczy zgubiony ping oznacza tylko tyle, że następny przyjdzie za
15/30 minut. Przy dłuższej awarii serwisu wracają do pracy pozostałe warstwy:
cron+watchdog GitHuba, scheduler czatu oraz ręczne „odpal”. Dlatego
zewnętrzny cron jest **czwartą warstwą**, a nie jedyną.

## Opcja zaawansowana (opcjonalnie)

Cloudflare Worker z Cron Trigger mógłby najpierw zapytać API o wiek
ostatniego runa i dispatchować tylko, gdy jest > 18 minut (zero zbędnych
buildów), z tokenem trzymanym jako Worker secret. Wymaga konta Cloudflare;
szkielet kodu mogę dopisać na żądanie. Dla większości przypadków wystarczy
prosty ping z cron-job.org powyżej.
