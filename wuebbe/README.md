# 05M – Wübbe GmbH (Forst und Landschaftspflege)

Statyczna strona firmy Wübbe GmbH.

## Struktura

- `img/` – wszystkie zdjęcia i logo (katalog główny z grafikami).
- `generate.py` – generator: buduje `index.html` na podstawie plików w `img/`
  (nowe zdjęcia trafiają automatycznie do galerii).
- `style.css` – style strony.
- `index.html` – wygenerowana strona (uruchom generator po zmianach).

## Generowanie

```bash
python3 generate.py
```

Podgląd: `python3 -m http.server 8000` i otwórz http://localhost:8000.

## Kopia w repozytorium LL (GitHub Pages)

Ten katalog to kopia całej strony z repozytorium `05M` (branch
`arena/ce3b67b8-05m`), opublikowana dodatkowo w osobnym podkatalogu:
<https://adrianmikigo-cloud.github.io/LL/wuebbe/>.
Workflowy `hamburg-collect-and-deploy` i `hamburg-pages-deploy` kopiują
`wuebbe/` do artefaktu Pages (`dist/wuebbe/`) przy każdym wdrożeniu strony
Hamburg Local Hub, która nadal zajmuje `/LL/`.
