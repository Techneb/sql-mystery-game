// Builds the handbook pages (site/learn/*.html) in place, and the handbook's part of site/sitemap.xml. Run it after
// editing any example or the table of contents below: node colour_learn.mjs. The name is historical: it colours the
// SQL and also writes the navigation.
// It colours the SQL of every <pre><code> block with the game's own highlighter, at build time, so the handbook pages
// stay free of JavaScript. It also writes, after each <pre class="wrong"> block (on any learn page), the terminal's
// own refusal of it (strictCheck on the bakery schema of learn/database.html), so the page always shows what the game
// says. It writes the menu row, the pager, each learning chapter's side menu and the index's chapter list from
// CHAPTERS, between marker comments.
// Languages (plan 2026-12-04-french-spanish): it builds site/learn/ and, when they exist, site/learn/fr/ and
// site/learn/es/, labels through t() with that language's table (site/i18n/<lang>.js), the refusals too. A page held
// by two or more languages gets an alternates block (hreflang) in its head and a languages switcher under its menu
// row; a page in English alone gets neither, so the English pages are unchanged until a translation exists. A
// language folder may be partial: its menu and pager link the English page for a page it lacks.
// Idempotent: a coloured block is stripped back to plain SQL and coloured again to the same bytes.
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { t, setStrings } from "./site/i18n.js";
import { highlightSql } from "./site/terminal.js";
import { strictCheck } from "./site/strict.js";
import { HANDBOOK } from "./site/shared.js";

const ENT = { "&lt;": "<", "&gt;": ">", "&amp;": "&", "&quot;": '"', "&#x27;": "'", "&#39;": "'" };
export const plainSql = (inner) => inner.replace(/<\/?span[^>]*>/g, "").replace(/&(lt|gt|amp|quot|#x27|#39);/g, (e) => ENT[e]);
export const colourBlock = (inner) => highlightSql(plainSql(inner)).slice(0, -1);
const escHtml = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
// The bakery tables as strictCheck wants them ({ table: [[column, type, pk]] }), read from database.html's script.
export function bakerySchema(databaseHtml) {
  const script = plainSql(databaseHtml.match(/<details class="script">[\s\S]*?<pre[^>]*><code>([\s\S]*?)<\/code><\/pre>/)[1]);
  return Object.fromEntries([...script.matchAll(/CREATE TABLE (\w+) \(([^;]*)\);/g)].map(([, t, cols]) =>
    [t, cols.split(/,(?![^(]*\))/).map((c) => c.trim().split(/\s+/)).map((w) => [w[0], w[1], /PRIMARY KEY/.test(w.join(" ")) ? 1 : 0])]));
}
const refusalHtml = (r) => '<div class="refusal"><code>ERROR: ' + escHtml(r.error) + "</code> " + escHtml(r.why) + "</div>";
export const colourPage = (html, schema) => html
  .replace(/<pre( class="wrong")?><code>([\s\S]*?)<\/code><\/pre>(\n<div class="refusal">[\s\S]*?<\/div>)?/g, (_, wrong, inner) => {
    const out = "<pre" + (wrong || "") + "><code>" + colourBlock(inner) + "</code></pre>";
    if (!wrong) return out;
    const r = strictCheck(plainSql(inner), schema);
    if (!r) throw new Error("a wrong example is not refused: " + plainSql(inner));
    return out + "\n" + refusalHtml(r);
  });

// The handbook's table of contents, the one list its navigation is built from: the fourteen learning chapters in
// reading order, each [page, menu label, the index's one-line blurb]. Pages read: index, the chapters, exercises,
// grammar, glossary, PostgreSQL vs SQLite (an article, in the pagers and the index but not the menu row). Adding or reordering a chapter = one edit here (the new page copied from a sibling, for its markers), then
// node colour_learn.mjs. Pager and index labels are each target page's own <h1>.
export const CHAPTERS = [
  ["database.html", "Database", "the example data, with a script to recreate it."],
  ["schema.html", "Schema", "keys, relationships, exploring a database."],
  ["select-where.html", "SELECT", "choosing columns and filtering rows."],
  ["order-by-limit.html", "ORDER BY", "sorting and keeping the top rows."],
  ["like.html", "LIKE", "searching text with wildcards."],
  ["dates-times.html", "Dates", "comparing, ranges, substr and CAST, and why ISO dates sort."],
  ["group-by-having.html", "GROUP BY", "counting and summing per group."],
  ["joins.html", "JOIN", "combining tables and finding what is missing."],
  ["nulls.html", "NULL", "three-valued logic, COUNT, COALESCE and the NOT IN trap."],
  ["case-when.html", "CASE", "labels, buckets and conditional counts."],
  ["subqueries.html", "Subqueries", "scalar, IN, EXISTS, correlated and derived tables."],
  ["set-operations.html", "UNION", "stacking two results, the rows they share, the rows one lacks."],
  ["window-functions.html", "Windows", "ranking rows and comparing with the previous one."],
  ["ctes.html", "CTEs", "named steps and following chains."],
];
export const READING = ["index.html", ...CHAPTERS.map((c) => c[0]), "exercises.html", "grammar.html", "glossary.html", "postgresql-vs-sqlite.html"];
const isChapter = (f) => CHAPTERS.some((c) => c[0] === f);

// Each generated block sits between a <!-- name: colour_learn.mjs --> line and a <!-- /name --> line.
const fill = (html, name, body, f) => {
  const re = new RegExp(`(<!-- ${name}: colour_learn\\.mjs -->\\n)[\\s\\S]*?(<!-- \\/${name} -->\\n)`);
  if (!re.test(html)) throw new Error(`${f}: no ${name} markers (copy them from a sibling page)`);
  return html.replace(re, (_, a, b) => a + body + b);
};
const h1 = (html, f) => { const m = html.match(/<h1>([^<]*)<\/h1>/); if (!m) throw new Error(f + ": no plain <h1>"); return m[1]; };
// Links to the index use "./", its canonical address, never "index.html" (a second URL for the same page).
const url = (href) => (href === "index.html" ? "./" : href);
// In a language folder, a page it lacks is linked in English (one folder up). Set by buildPages for its language.
let held = null;
const link = (href) => (!held || held.has(href) ? url(href) : "../" + (href === "index.html" ? "" : href));
const item = (f, href, label) => (f === href ? `<span class="current" aria-current="page">${label}</span>` : `<a href="${link(href)}">${label}</a>`);

// The menu row: Index, the Learning chapters dropdown (its summary current, naming the page, on a chapter page),
// Exercises, Grammar, Glossary.
export function menuHtml(f) {
  const i = CHAPTERS.findIndex((c) => c[0] === f);
  const summary = i < 0 ? `<summary>${t("Learning chapters")}</summary>` : `<summary class="current">${t("Learning chapters: {n}. {title}", { n: i + 1, title: t(CHAPTERS[i][1]) })}</summary>`;
  return `<nav class="learn-menu">${item(f, "index.html", t("Index"))} &middot;\n  <details class="learn-chapters">${summary}<ol>\n` +
    CHAPTERS.map(([href, label], j) => `    <li>${item(f, href, `${j + 1}. ${t(label)}`)}</li>\n`).join("") +
    `  </ol></details> &middot;\n  ${item(f, "exercises.html", t("Exercises"))} &middot;\n  ${item(f, "grammar.html", t("Grammar"))} &middot;\n  ${item(f, "glossary.html", t("Glossary"))}</nav>\n`;
}
// The previous/next pager in reading order, each label naming the target's <h1> (the index keeps an empty prev slot).
export function pagerHtml(f, pages) {
  const i = READING.indexOf(f), prev = READING[i - 1], next = READING[i + 1];
  return '<nav class="learn-pager">' + (prev ? `<a class="prev" href="${link(prev)}">${t("Previous: {title}", { title: h1(pages[prev], prev) })}</a>` : "<span></span>") +
    (next ? `<a class="next" href="${link(next)}">${t("Next: {title}", { title: h1(pages[next], next) })}</a>` : "") + "</nav>\n";
}
// The side menu of a learning chapter: all fourteen, and under the current one its h2 sections (handbook.js marks the
// one being read). Inserted at the top of <main>, which gets the with-side class.
const SIDE_RE = /<!-- side menu: colour_learn.mjs -->\n[\s\S]*?<!-- \/side menu -->\n/;
export function sideMenuPage(html, f) {
  html = html.replace(SIDE_RE, "");
  if (!isChapter(f)) return html;
  const main = html.slice(html.indexOf('<main class="learn'));
  const sections = [...main.matchAll(/<h2 id="([\w-]+)"[^>]*>([\s\S]*?)<\/h2>/g)]
    .map(([, id, t]) => `      <li><a href="#${id}">${t.replace(/<[^>]+>/g, "")}</a></li>\n`).join("");
  const items = CHAPTERS.map(([href, label], j) => href !== f ? `  <li><a href="${link(href)}">${j + 1}. ${t(label)}</a></li>\n`
    : `  <li class="here"><span aria-current="page">${j + 1}. ${t(label)}</span>` + (sections ? `\n    <ol>\n${sections}    </ol>\n  ` : "") + "</li>\n").join("");
  const nav = `<!-- side menu: colour_learn.mjs -->\n<nav class="side-menu" aria-label="${t("Learning chapters")}"><ol>\n` + items + "</ol></nav>\n<!-- /side menu -->\n";
  return html.replace(/<main class="learn(?: with-side)?">\n/, '<main class="learn with-side">\n' + nav);
}
// The index's list of learning chapters, one numbered card each (learn.css .toc-groups ol.toc): the target's <h1>, then its blurb.
const tocHtml = (pages) => '<ol class="toc">\n' + CHAPTERS.map(([href, , blurb]) => `<li><a href="${link(href)}"><b>${h1(pages[href], href)}</b><span>${t(blurb)}</span></a></li>\n`).join("") + "</ol>\n";

// The languages and their folders under learn/ (English at the root). Names as entities, so the files stay ASCII.
export const LANGS = [["en", "", "English"], ["fr", "fr/", "Fran&ccedil;ais"], ["es", "es/", "Espa&ntilde;ol"]];
const pageUrl = (dir, f) => HANDBOOK + dir + (f === "index.html" ? "" : f);
const ALT_RE = /<!-- alternates: colour_learn\.mjs -->\n[\s\S]*?<!-- \/alternates -->\n/;
const LANG_RE = /<!-- languages: colour_learn\.mjs -->\n[\s\S]*?<!-- \/languages -->\n/;
// hreflang alternates (HTML only): every language holding f, and x-default the English page.
export function alternatesHtml(f, langs) {
  return "<!-- alternates: colour_learn.mjs -->\n" + LANGS.filter(([c]) => langs.includes(c))
    .map(([c, dir]) => `<link rel="alternate" hreflang="${c}" href="${pageUrl(dir, f)}">\n`).join("") +
    `<link rel="alternate" hreflang="x-default" href="${pageUrl("", f)}">\n<!-- /alternates -->\n`;
}
// The switcher (style.css .lang-switch; owner, 2026-12-07): a flag dropdown in the top-left corner, a native
// <details> (ui.js wireLangSwitch adds Escape and a click outside), the current language's flag and code on the
// button, the menu listing every language holding the page with its flag and name, the current one a span. The
// links stay real <a href> with hreflang and data-lang (ui.js remembers the choice, ritz.lang). switchHtml is shared
// with the game and privacy pages, which are written by hand: `node colour_learn.mjs` leaves them alone.
export function switchHtml(lang, hrefs, flags, label, keep = false) {
  const flag = (c) => `<img class="flag" src="${flags}flags/${c}.png" alt="" width="24" height="16">`;
  const name = Object.fromEntries(LANGS.map(([c, , n]) => [c, n]));
  return `<nav class="lang-switch" aria-label="${label}"${keep ? " data-keep-query" : ""}><details><summary aria-label="${name[lang]}" title="${label}">` +
    `${flag(lang)}<span class="lang-code" lang="${lang}">${lang.toUpperCase()}</span></summary><ul>` +
    LANGS.filter(([c]) => c === lang || hrefs[c] !== undefined).map(([c]) => c === lang
      ? `<li><span class="current" lang="${c}" aria-current="page">${flag(c)}${name[c]}</span></li>`
      : `<li><a href="${hrefs[c]}" hreflang="${c}" lang="${c}" data-lang="${c}">${flag(c)}${name[c]}</a></li>`).join("") + "</ul></details></nav>";
}
export function languagesHtml(f, lang, langs) {
  const up = lang === "en" ? "" : "../", file = f === "index.html" ? "" : f;
  const hrefs = Object.fromEntries(LANGS.filter(([c]) => c !== lang && langs.includes(c)).map(([c, dir]) => [c, up + dir + file || "./"]));
  return "<!-- languages: colour_learn.mjs -->\n" + switchHtml(lang, hrefs, "../" + up, t("Languages")) + "\n<!-- /languages -->\n";
}
// Both blocks, written after the canonical link and after the menu row when f is held by two or more languages,
// removed otherwise (a page in one language carries neither, not even the markers).
export function languageBlocks(html, f, lang, langs) {
  html = html.replace(ALT_RE, "").replace(LANG_RE, "");
  if (langs.length < 2) return html;
  for (const [re, what] of [[/<link rel="canonical"[^>]*>\n/, "canonical link"], [/<!-- \/menu -->\n/, "menu markers"]])
    if (!re.test(html)) throw new Error(`${lang}/${f}: no ${what}`);
  return html.replace(/<link rel="canonical"[^>]*>\n/, (m) => m + alternatesHtml(f, langs))
    .replace(/<!-- \/menu -->\n/, (m) => m + languagesHtml(f, lang, langs));
}

// Every learn page of one language ({ file: html } in, the same keys out): code coloured, refusals written, navigation
// generated. English holds every page; a language folder (opts.lang) may hold fewer, borrowing the English <h1> and
// page (opts.en) for the rest. opts.langsOf(f): the languages holding f. The caller sets the language's strings
// (setStrings) first; buildAll does.
export function buildPages(pages, { lang = "en", en = pages, langsOf = () => [lang] } = {}) {
  const odd = [...Object.keys(pages).filter((f) => !READING.includes(f)), ...(lang === "en" ? READING.filter((f) => !(f in pages)) : [])];
  if (odd.length) throw new Error(`CHAPTERS and site/learn/${lang === "en" ? "" : lang + "/"} disagree: ` + odd.join(", "));
  const all = { ...en, ...pages }, schema = bakerySchema(all["database.html"]);
  held = lang === "en" ? null : new Set(Object.keys(pages));
  try {
    return Object.fromEntries(READING.filter((f) => f in pages).map((f) => {
      let h = fill(fill(colourPage(pages[f], schema), "menu", menuHtml(f), f), "pager", pagerHtml(f, all), f);
      if (f === "index.html") h = fill(h, "toc", tocHtml(all), f);
      return [f, languageBlocks(sideMenuPage(h, f), f, lang, langsOf(f))];
    }));
  } finally { held = null; }
}
// learn/sitemap.xml (served at https://alephb.uk/learn/sitemap.xml, publish.mjs writes it to alephb-site): the handbook in reading
// order, English first, then each language folder's pages (held: { lang: [files] }), each keeping its lastmod from
// xml, the file as it is (a new page gets today's).
export function sitemapXml(xml, today, held = {}) {
  const last = (u) => (xml.match(new RegExp(`<loc>${u.replace(/\./g, "\\.")}</loc><lastmod>([^<]*)</lastmod>`)) || [, today])[1];
  return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + LANGS.flatMap(([c, dir]) => READING.filter((f) => c === "en" || (held[c] || []).includes(f)).map((f) => pageUrl(dir, f)))
      .map((u) => `  <url><loc>${u}</loc><lastmod>${last(u)}</lastmod></url>\n`).join("") + "</urlset>\n";
}

// Every generated file under root: { path: text as it should be }, the pages of each language folder that exists and
// the sitemap. A language's strings come from site/i18n/<lang>.js (beside root's parent) when it exists.
export async function buildAll(root = "site/learn/", today = new Date().toISOString().slice(0, 10)) {
  const read = (dir) => (fs.existsSync(dir) ? Object.fromEntries(fs.readdirSync(dir).filter((f) => f.endsWith(".html")).map((f) => [f, fs.readFileSync(dir + f, "utf8")])) : {});
  const sets = Object.fromEntries(LANGS.map(([c, dir]) => [c, read(root + dir)]).filter(([c, p]) => c === "en" || Object.keys(p).length));
  const langsOf = (f) => Object.keys(sets).filter((c) => f in sets[c]);
  const out = {}, i18n = path.join(root, "../i18n/");
  for (const [c, dir] of LANGS.filter(([c]) => c in sets)) {
    const file = i18n + c + ".js", table = c !== "en" && fs.existsSync(file) ? (await import(pathToFileURL(path.resolve(file)).href)).default : {};
    setStrings(c, table);
    try {
      for (const [f, h] of Object.entries(buildPages(sets[c], { lang: c, en: sets.en, langsOf }))) out[root + dir + f] = h;
    } finally { setStrings("en", {}); }
  }
  const sm = root + "sitemap.xml";
  out[sm] = sitemapXml(fs.readFileSync(sm, "utf8"), today, Object.fromEntries(Object.entries(sets).map(([c, p]) => [c, Object.keys(p)])));
  return out;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href)
  for (const [f, out] of Object.entries(await buildAll()))
    if (out !== fs.readFileSync(f, "utf8")) { fs.writeFileSync(f, out); console.log("wrote " + f); }
