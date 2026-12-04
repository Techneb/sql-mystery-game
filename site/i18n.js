// Interface strings, gettext-style keyed by the English text (plan 2026-12-04-french-spanish, section 2).
// Side-effect free. English needs no table: t(en) returns en, so English output is unchanged. A page awaits
// useLang(document.documentElement.lang) at boot; node tests and colour_learn.mjs call setStrings. Stored ids (badge
// names in saves, GA events, useFeature names) stay English: t() runs only at display.
const LOADERS = {
  // Literal imports so version_site.mjs and publish.mjs reach them; add a line when a table exists.
  fr: () => import("./i18n/fr.js"),
  es: () => import("./i18n/es.js"),
};
let code = "en", T = {};

export const lang = () => code;

export function setStrings(c, table) {
  code = c || "en";
  T = table || {};
}

export async function useLang(c) {
  c = (c || "en").toLowerCase().split("-")[0];
  const load = LOADERS[c];
  setStrings(load ? c : "en", load ? (await load()).default : {});
  return code;
}

// t("Chapter {n} of {total}", { n, total }): the translation, else the English, with {name} filled in.
export function t(en, vars) {
  const s = T[en] ?? en;
  return vars ? s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m)) : s;
}
