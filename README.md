# Pulsecut — music video studio (early development)

Pulsecut is an **unfinished** browser-only automatic video-editing workspace. It uses local signal processing, not generative AI. Audio and video files are not uploaded. The current build is a foundation, not a finished video production tool.

## Current functionality

- Import and locally decode one audio track and multiple browser-supported videos, including drag and drop. Video thumbnails, duration and resolution are displayed.
- Analyze audio in a web worker using a Hann-windowed FFT, spectral flux, autocorrelation and energy heuristics. The resulting BPM, beat grid and sections are estimates, not guaranteed musical truth. BPM can be corrected manually.
- Generate a contiguous montage with five cut-selection modes; preview it with the soundtrack, scrub, select, split and delete shots, and undo/redo timeline edits.
- Switch workspace presets and color palettes. Responsive layout is included but has not been verified on physical devices.

## Important limitations

**There is no export yet.** Effects, transitions, text, full multitrack editing, precise manual beat placement, IndexedDB projects/autosave, and a first-run wizard are also not implemented. The current layout presets are simple workspace variations, not complete specialized workspaces. Clip quality, black/frozen frames, source ending suitability, drop detection and audio/video synchronization are not guaranteed. Timeline preview uses HTML video and seeks, so accuracy depends on the browser and media. Deleting shots ripples video only and may leave the soundtrack longer than the montage. Long audio is fully decoded into memory for analysis; large files may exhaust browser memory. Thumbnails and imported media are held for the life of the page. There is no recovery of work after reload. Do not use this build for important work.

Chrome and Edge are the intended initial targets; Firefox media support varies by operating system and codec. AAC/MP3/FLAC/MOV support depends on the browser and installed codecs. This project has not yet been tested across browsers, with real-world media, or against an actual Pages deployment. No demo assets are included.

## Using a deployed site

No installation is needed by an end user once deployed: open the HTTPS Pages URL, import a track and clips, analyze, generate, then preview/edit. No user files are transmitted by the application. The URL for this repository's deployment has not yet been verified.

## Development

Requires Node.js 20 or later:

```sh
npm ci
npm test
npm run build
```

The `dist/` directory contains the static production build. The Vite configuration uses relative asset paths for repository subpaths. For development only, run `npm run dev`.

## GitHub Pages

The included Actions workflow is prepared to build this branch, copy the existing Pages branch into an artifact, and add the app at `pulsecut/` without overwriting an existing directory of that name. Deployment requires Pages to use **GitHub Actions** and the `github-pages` environment to allow this branch. The current GitHub integration was denied permission to change that environment, so the existing Pages source remains unchanged and this workflow has not been verified. Later updates to the legacy Pages branch would not publish automatically when using this workflow.

## Tests and roadmap

The Node tests cover FFT behavior, synthetic-signal analysis, BPM correction, resampling and generated-shot boundaries. They do **not** establish real-world detection accuracy, browser media support, mobile layout, export, synchronization, memory usage or deployed Pages functionality.

Before release: implement and test real WebCodecs/Mediabunny rendering and muxing, capability detection and fallbacks, effects, timeline operations, persistent projects, memory management and the remaining onboarding flow; then verify the requested real-media, MP4 sync, mobile and Pages checks.
