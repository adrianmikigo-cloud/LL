# Lisek w świetle gwiazd

15-sekundowa kompozycja React + Remotion + Three.js, inspirowana podejściem do ruchu kamery i sceny z [Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts). Używa 20 wygenerowanych dla LL ilustracji i świetlików jako obiektów 3D. Ilustracje przenikają się: postać nie jest podzielona na ruchome części. Bez dźwięku.

## Odtworzenie

Wymagane Node.js, Chromium obsługiwany przez Remotion oraz FFmpeg. W folderze repozytorium:

```sh
cd fox-3d
npm ci
mkdir -p public/fox
cp ../docs/lisek-ai/*.jpg public/fox/
npm run render
```

Chromium można wskazać przez `--browser-executable`, a rozwiązanie problemów z WebGL zależy od systemu. Obrazy istnieją pod `docs/lisek-ai` i nie są duplikowane w tym projekcie.
