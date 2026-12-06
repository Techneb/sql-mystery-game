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

// French typography (review R7-24): a no-break space before : and » and after «, a narrow one before ; ? !. Added at
// display only, by typeset: the sources and the database keep plain spaces (LIKE, check_data).
export const frenchSpaces = (s) => s.replace(/ ([:»])/g, " $1").replace(/ ([;?!])/g, " $1").replace(/« /g, "« ");
// SQL and result cells stay as typed and stored (a cell copied into a query must still match)
const RAW = "code, pre, textarea, script, style, #results td, #prologue-results td, #ex-results td, .results td";
export function typeset(root) {
  if (code !== "fr" || typeof document === "undefined") return;
  const fix = (node) => {
    const w = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
    for (let n = node.nodeType === 3 ? node : w.nextNode(); n; n = w.nextNode())
      if (/[ «]/.test(n.data) && !n.parentElement?.closest(RAW)) { const s = frenchSpaces(n.data); if (s !== n.data) n.data = s; }
  };
  fix(root);
  // later text (stories, replies, dialogs); editing a text node is a characterData mutation, so this never feeds itself
  new MutationObserver((ms) => ms.forEach((m) => m.addedNodes.forEach(fix))).observe(root, { childList: true, subtree: true });
}
