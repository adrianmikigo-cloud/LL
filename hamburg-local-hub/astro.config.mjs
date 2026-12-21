import { defineConfig } from 'astro/config';

// GitHub-Pages deployments from a subfolder of the LL repo need a base path.
// Local dev/preview: base = '/'
// In CI set ASTRO_BASE, e.g. '/LL/' when the artifact becomes the repo site,
// or '/hamburg-local-hub/' in a dedicated repository. See docs/DEPLOYMENT.md.
const base = process.env.ASTRO_BASE || '/';

export default defineConfig({
  base,
  trailingSlash: 'ignore',
  vite: {
    server: {
      // Allow the Arena live-preview host (*.e2b.app) during development.
      allowedHosts: ['.e2b.app', 'localhost', '127.0.0.1'],
    },
  },
});
