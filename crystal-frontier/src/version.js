// Build identity shown in menu + HUD so players can tell which build is running.
// The hash comes from this module's own URL (Vite renames hashed assets) — it changes
// automatically on every rebuild, so 'am I on the latest deploy?' is verifiable at a glance.
import pkg from '../package.json';

export const APP_VERSION = `v${pkg.version}`;
export const BUILD_ID = (import.meta.url.match(/index-([A-Za-z0-9_-]+)\.js/) || [])[1] || 'dev';
export const VERSION_STAMP = `${APP_VERSION} · build ${BUILD_ID}`;
