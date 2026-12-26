import { defineConfig } from 'vite';

export default defineConfig({
  // Relative paths so the game works on GitHub Pages (project subpath)
  base: './',
  build: {
    // Phaser is ~1.4 MB minified — split it into its own vendor chunk
    chunkSizeWarningLimit: 1600,
    rollupOptions: {
      output: {
        manualChunks: { phaser: ['phaser'] },
      },
    },
  },
  server: {
    host: '0.0.0.0',
    port: 5173,
    // Allow the Arena live-preview host (proxied e2b.app subdomain)
    allowedHosts: true,
  },
});
