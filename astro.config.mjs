import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://farm-cast.com',
  i18n: { locales: ['en', 'pl'], defaultLocale: 'en' },
});
