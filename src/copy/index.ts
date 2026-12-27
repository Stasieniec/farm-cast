import { en } from './en';
import { pl } from './pl';

export type Copy = typeof en;
export type Lang = 'en' | 'pl';

// Polish typography: one-letter words (i, w, z, o...) don't end a line, and a number keeps its unit.
const glue = (s: string) => s.replace(/(?<=^|[\s(])([aiouwz]) /gi, '$1\u00a0').replace(/(\d) mm/g, '$1\u00a0mm');
const deep = <T>(v: T): T =>
  (typeof v === 'string' ? glue(v) : Array.isArray(v) ? v.map(deep) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, deep(x)])) : v) as T;

const all: Record<Lang, Copy> = { en, pl: deep(pl) };

/** Copy for a page, by Astro.currentLocale. `home` is that language's front page. */
export const copy = (locale?: string) => {
  const lang: Lang = locale === 'pl' ? 'pl' : 'en';
  return { ...all[lang], lang, home: lang === 'pl' ? '/pl/' : '/' };
};
