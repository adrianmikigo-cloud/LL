# Crystal Frontier

A 2D top-down shooter built with **Phaser 3 + Vite**. Explore a magical forest,
fight crystal guardians, solve puzzles and reach the portal.

Art direction: hybrid — bright forest entrance that gradually turns into dark
ruins and crystal caves. Phase 0 uses Phaser Graphics placeholders in the
approved palette; hand-painted sprites come later under the same texture keys.

## Run locally

```bash
npm install
npm run dev
```

Open the shown URL in your browser.

## Controls

| Key | Action |
| --- | --- |
| WASD / Arrows | Move (8 directions) |
| Mouse | Aim |
| LMB | Shoot |
| 1 / 2 | Pistol / Energy Rifle |
| Shift | Dash |
| Esc | Pause |
| M | Mute |
| R | Retry (after death) |

Walk over switches and pickups to activate them.

## Deploy to GitHub Pages

The repo's GitHub Pages site uses **legacy** mode (serves the raw `main`
branch), so the built game is committed here. After changing the game:

```bash
cd crystal-frontier
npm run build   # regenerates dist/ (committed)
```

Game URL: https://adrianmikigo-cloud.github.io/LL/crystal-frontier/dist/
Vite uses `base: './'`, so the build works from any subpath.

## Roadmap

- **Phase 0 (done):** playable core — movement, aiming, 2 weapons, 2 enemy types,
  switch puzzle, stone door, portal, HUD, pause, synth sound, localStorage save.
- **Phase 1:** Hunter enemy, symbol puzzle, hidden chamber + crystal bonus, stronger guard.
- **Phase 2:** hand-painted art (same texture keys), sprite animations, level 2.
