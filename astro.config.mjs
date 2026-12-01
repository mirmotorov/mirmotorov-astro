// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// https://astro.build/config
export default defineConfig({
  site: 'https://mirmotorov24.ru',
  integrations: [
    sitemap({
      filter: (page) => !page.endsWith('/cart') && !page.endsWith('/cart/') && !page.endsWith('/search') && !page.endsWith('/search/'),
    }),
  ],
  // PRODUCTION (mirmotorov24.ru): trailingSlash: 'ignore' — на Apache shared-хостинге (reg.ru) работает корректно.
  trailingSlash: 'ignore',
  build: {
    inlineStylesheets: 'always',
  },
});

