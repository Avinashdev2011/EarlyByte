import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://earlybyte.avinashkale2752005.workers.dev',
  integrations: [sitemap()],
  build: {
    format: 'directory',
  },
});
