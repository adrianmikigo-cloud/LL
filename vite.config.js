import { defineConfig } from 'vite';

// GitHub Pages serves this app from a sub-path (e.g. /LL/), so all asset
// URLs must be relative. `base: './'` makes the build work from any path.
export default defineConfig({
  base: './',
  build: {
    outDir: 'dist',
    target: 'es2022',
    sourcemap: false,
    chunkSizeWarningLimit: 1500,
  },
  server: {
    host: '0.0.0.0',
    allowedHosts: ['.e2b.app'],
    port: 5173,
  },
});
