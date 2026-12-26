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
| WASD | Move (8 directions) |
| Arrows | Aim the gun (8 directions) |
| Space (hold) | Shoot |
| 1 / 2 | Pistol / Energy Rifle |
| Shift | Dash |
| Esc | Pause |
| M | Mute |
| R | Retry (after death) |

Walk over switches and pickups to activate them.

## Deploy to GitHub Pages

The repo's GitHub Pages site is the Hamburg Local Hub portal (Astro, deployed
as a GitHub Actions artifact). The game ships with every deploy: both
`hamburg-collect-and-deploy` and `hamburg-pages-deploy` workflows copy
`crystal-frontier/dist/` into the site artifact under `/crystal-frontier/`
(same pattern as `/wuebbe/`).

After changing the game:

```bash
cd crystal-frontier
npm run build   # regenerates dist/ (committed)
```

commit the updated `dist/` — the next deploy includes it.

Game URL: https://adrianmikigo-cloud.github.io/LL/crystal-frontier/
Vite uses `base: './'`, so the build works from any subpath.

## Roadmap

- **Phase 0 (done):** playable core — movement, aiming, 2 weapons, 2 enemy types,
  switch puzzle, stone door, portal, HUD, pause, synth sound, localStorage save.
- **Phase 1:** Hunter enemy, symbol puzzle, hidden chamber + crystal bonus, stronger guard.
- **Phase 2:** hand-painted art (same texture keys), sprite animations, level 2.
