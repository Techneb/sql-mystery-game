import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { strictCheck, STRICT_SECTIONS } from "./site/strict.js";
import { strictHtml } from "./site/terminal.js";
import { themeButtonHtml, erdButtonHtml, feedbackButtonHtml, keepQuery } from "./site/ui.js";
import { colourBlock, colourPage, bakerySchema, plainSql, sideMenuPage, buildPages, buildAll, sitemapXml, READING, CHAPTERS } from "./colour_learn.mjs";
import { execFileSync } from "node:child_process";
import { tablesNamed, startLevel, levelPick, levelId } from "./site/learn/exercises.js";
import { sameResult, sameValue, checkOptions, SQL_JS, SQL_JS_SRI } from "./site/learn/bakery.js";
import path from "node:path";
import { publishFiles, bridgeFiles, bridgeTarget, bridgeHtml, ADSENSE_META } from "./publish.mjs";
import { GAME_URL, HANDBOOK, OLD_ORIGIN } from "./site/shared.js";
import { versionText } from "./version_site.mjs";
import { readImport, importWrites } from "./site/state.js";

const data = JSON.parse(fs.readFileSync("site/chapters.json", "utf8"));
// The Clerk's Handbook (site/learn/): colour_learn.mjs writes its menu row, pagers, side menus and index list from
// CHAPTERS; the masthead nav and footer are repeated by hand, so these pin them.
const LEARN = "site/learn/";
const learnPages = fs.readdirSync(LEARN).filter((f) => f.endsWith(".html")).sort();
const learnHtml = Object.fromEntries(learnPages.map((f) => [f, fs.readFileSync(LEARN + f, "utf8")]));
// The language folders (French and Spanish, plan 2026-12-04-french-spanish): { lang: { file: html } }, and the
// languages holding a page. noLang: a page without its hreflang alternates and switcher, as an English-only page is.
const LANG_DIRS = ["fr", "es"].filter((l) => fs.existsSync(LEARN + l));
const langHtml = Object.fromEntries(LANG_DIRS.map((l) => [l, Object.fromEntries(fs.readdirSync(LEARN + l).filter((f) => f.endsWith(".html")).sort().map((f) => [f, fs.readFileSync(LEARN + l + "/" + f, "utf8")]))]));
const langsOf = (f) => ["en", ...LANG_DIRS.filter((l) => f in langHtml[l])];
const heldPages = Object.fromEntries(LANG_DIRS.map((l) => [l, Object.keys(langHtml[l])]));
const noLang = (h) => h.replace(/<!-- (alternates|languages): colour_learn\.mjs -->\n[\s\S]*?<!-- \/\1 -->\n/g, "");
// the index lists its pages in groups (chapters, then the exercises, grammar and glossary cards), in reading order
// Reading order (the pagers): the chapters list, then the exercises card, then grammar, then the glossary; checked against colour_learn.mjs READING.
const tocGroups = learnHtml["index.html"].match(/<div class="toc-groups">([\s\S]*?)<\/div><!-- \/toc-groups -->/)[1];
const tocLinks = (html) => [...html.matchAll(/<a (?:class="toc-card" )?href="([^"]+)"/g)].map((m) => m[1]);
const chapterLinks = tocLinks(tocGroups.match(/<ol class="toc">([\s\S]*?)<\/ol>/)[1]);
const readingOrder = ["index.html", ...chapterLinks, ...tocLinks(tocGroups).filter((h) => !chapterLinks.includes(h))];

test("handbook: the generated blocks are fresh (node colour_learn.mjs changes nothing) and follow CHAPTERS", () => {
  assert.deepEqual(readingOrder, READING, "the index's table of contents is CHAPTERS, then exercises, grammar and glossary");
  assert.deepEqual(chapterLinks, CHAPTERS.map((c) => c[0]));
  const built = buildPages(learnHtml, { langsOf });
  for (const f of learnPages) assert.equal(built[f], learnHtml[f], f + ": run node colour_learn.mjs");
  // the blocks really are generated: a page whose menu, pager and side menu were emptied is rebuilt to the same bytes
  const blank = learnHtml["like.html"].replace(/(<!-- (menu|pager): colour_learn\.mjs -->\n)[\s\S]*?(<!-- \/\2 -->\n)/g, "$1$3")
    .replace(/<!-- side menu: colour_learn.mjs -->\n[\s\S]*?<!-- \/side menu -->\n/, "").replace('<main class="learn with-side">', '<main class="learn">');
  assert.notEqual(blank, learnHtml["like.html"]);
  assert.equal(buildPages({ ...learnHtml, "like.html": blank }, { langsOf })["like.html"], learnHtml["like.html"]);
  assert.throws(() => buildPages({ ...learnHtml, "new.html": "" }), /CHAPTERS and site\/learn\/ disagree/);
  const xml = fs.readFileSync("site/learn/sitemap.xml", "utf8");
  assert.equal(sitemapXml(xml, "today", heldPages), xml, "learn/sitemap.xml: run node colour_learn.mjs");
  const dropped = xml.replace(/ {2}<url><loc>[^<]*\/learn\/like\.html<[^\n]*\n/, "");
  assert.ok(sitemapXml(dropped, "2099-01-01").includes("learn/like.html</loc><lastmod>2099-01-01<"), "a new page gets today's date");
});

test("handbook languages: every language folder's generated blocks and the sitemap are fresh (node colour_learn.mjs changes nothing)", async () => {
  for (const [f, out] of Object.entries(await buildAll("site/learn/", "today"))) assert.equal(out, fs.readFileSync(f, "utf8"), f + ": run node colour_learn.mjs");
});

test("handbook languages: a page in two languages gets reciprocal hreflang alternates and a switcher, a page in English alone neither; labels go through t()", async () => {
  const os = (await import("node:os")).default;
  const dir = fs.mkdtempSync(path.join(fs.realpathSync(os.tmpdir()), "langs-"));
  try {
    const root = dir + "/site/learn/";
    fs.cpSync("site/learn", root, { recursive: true, filter: (f) => !/\.(webp|jpg)$/.test(f) && !/site\/learn\/(fr|es)$/.test(f) });   // English alone
    fs.mkdirSync(root + "fr");
    for (const f of ["index.html", "like.html"]) fs.copyFileSync(root + f, root + "fr/" + f);
    fs.mkdirSync(dir + "/site/i18n");   // the pseudo-language: every label bracketed
    fs.writeFileSync(dir + "/site/i18n/fr.js", 'export default new Proxy({}, { get: (o, k) => (typeof k === "string" ? "[" + k + "]" : undefined) });\n');
    const out = await buildAll(root, "today");
    const en = out[root + "like.html"], fr = out[root + "fr/like.html"];
    const alts = (h) => [...h.matchAll(/<link rel="alternate" hreflang="([\w-]+)" href="([^"]+)">/g)].map((m) => m[1] + " " + m[2]);
    const want = ["en " + HANDBOOK + "like.html", "fr " + HANDBOOK + "fr/like.html", "x-default " + HANDBOOK + "like.html"];
    assert.deepEqual(alts(en), want);
    assert.deepEqual(alts(fr), want, "reciprocal");
    assert.deepEqual(alts(out[root + "fr/index.html"]), ["en " + HANDBOOK, "fr " + HANDBOOK + "fr/", "x-default " + HANDBOOK]);
    const flag = (up, c) => `<img class="flag" src="${up}flags/${c}.png" alt="" width="24" height="16">`;
    assert.ok(en.includes(`<nav class="lang-switch" aria-label="Languages"><details><summary aria-label="English" title="Languages">${flag("../", "en")}<span class="lang-code" lang="en">EN</span></summary><ul>` +
      `<li><span class="current" lang="en" aria-current="page">${flag("../", "en")}English</span></li><li><a href="fr/like.html" hreflang="fr" lang="fr" data-lang="fr">${flag("../", "fr")}Fran&ccedil;ais</a></li></ul></details></nav>`), "the English dropdown");
    assert.ok(fr.includes(`<nav class="lang-switch" aria-label="[Languages]"><details><summary aria-label="Fran&ccedil;ais" title="[Languages]">${flag("../../", "fr")}<span class="lang-code" lang="fr">FR</span></summary><ul><li><a href="../like.html" hreflang="en" lang="en" data-lang="en">`), "the French dropdown");
    assert.match(out[root + "fr/index.html"], /<a href="\.\.\/" hreflang="en"/);
    for (const f of ["select-where.html", "grammar.html"]) assert.equal(out[root + f], noLang(learnHtml[f]), f + ": English alone, neither block");
    assert.doesNotMatch(out[root + "select-where.html"], /alternates|languages:/);
    assert.match(fr, /<a href="\.\.\/select-where\.html">3\. \[SELECT\]<\/a>/, "a page the folder lacks is linked in English; labels through t()");
    assert.match(fr, /<span aria-current="page">5\. \[LIKE\]<\/span>/);
    assert.match(fr, /\[Previous: [^\]]+\]/);
    assert.match(out[root + "fr/index.html"], /<a href="like\.html"><b>/, "a page the folder holds is linked beside it");
    assert.doesNotMatch(en, /\[Index\]/, "English labels stay English");
    const sm = out[root + "sitemap.xml"];
    assert.ok(sm.includes(`<loc>${HANDBOOK}fr/like.html</loc>`) && sm.includes(`<loc>${HANDBOOK}fr/</loc>`) && !sm.includes(`${HANDBOOK}fr/joins.html`));
    assert.ok(sm.indexOf(`${HANDBOOK}postgresql-vs-sqlite.html`) < sm.indexOf(`${HANDBOOK}fr/`), "English first");
    // rebuilt from its own output: the same bytes
    for (const [f, h] of Object.entries(out)) fs.writeFileSync(f, h);
    for (const [f, h] of Object.entries(await buildAll(root, "today"))) assert.equal(h, out[f], f + " idempotent");
    // the translation removed: the English page loses both blocks
    fs.rmSync(root + "fr", { recursive: true });
    assert.equal((await buildAll(root, "today"))[root + "like.html"], noLang(learnHtml["like.html"]));
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});
const one = (html, re, what) => { const m = html.match(re); assert.ok(m, what); return m[1]; };
// the header nav's two items, a link or the current section's span, and the current one alone
const navItems = (h) => [...h.matchAll(/<(?:a href="[^"]+"|span class="current" aria-current="page")(?: title="[^"]*")?>([^<]*)<\/(?:a|span)>/g)].map((m) => m[1]);
const navCurrent = (h) => [...h.matchAll(/<span class="current" aria-current="page"(?: title="[^"]*")?>([^<]*)<\/span>/g)].map((m) => m[1]);
const unentity = (s) => s.replace(/&#x27;/g, "'").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");

test("handbook: every page carries the same masthead nav and footer; the generated menu has one current item, in order", () => {
  assert.deepEqual([...readingOrder].sort(), learnPages, "the index's table of contents lists every page once");
  const nav = one(learnHtml["index.html"], /<nav class="learn-nav muted">([\s\S]*?)<\/nav>/, "index nav");
  const foot = one(learnHtml["index.html"], /<footer class="learn-foot muted">([\s\S]*?)<\/footer>/, "index footer");
  const links = (h) => [...h.matchAll(/<a href="([^"]+)"(?: title="[^"]*")?>([^<]*)<\/a>/g)].map((m) => m[2]);
  assert.deepEqual(navItems(nav), ["The Ritz Affair", "The Clerk's Handbook"], "the header: the game and the handbook only (owner, 2026-10-24)");
  assert.deepEqual(navCurrent(nav), ["The Clerk's Handbook"], "the handbook's section in colour, a span (owner, 2026-10-26)");
  assert.deepEqual(links(foot), ["Privacy notice", "The Clerk's Desk (teachers)", "AlephB", "About", "Contact"], "the footer: the rest, the desk included (Statistics has an id)");
  const admin = fs.readFileSync("site/admin.html", "utf8");
  const adminNav = one(admin, /<nav class="learn-nav muted">([\s\S]*?)<\/nav>/, "admin nav");
  assert.deepEqual(navItems(adminNav), navItems(nav), "the admin page's header");
  assert.deepEqual(navCurrent(adminNav), [], "the desk is neither section");
  assert.deepEqual(links(one(admin, /<footer class="learn-foot muted">([\s\S]*?)<\/footer>/, "admin footer")), links(foot), "the admin page's footer");
  const desk = ["admin.html", "monitor.html", "monitor-game.html", "monitor-handbook.html", "explore.html", "inbox.html"].map(f => [f, fs.readFileSync("site/" + f, "utf8")]);
  for (const [f, h] of desk.slice(1))
    for (const tag of [/<nav class="learn-nav muted">[\s\S]*?<\/nav>/, /<footer class="learn-foot muted">[\s\S]*?<\/footer>/, /<dialog id="passgate"[\s\S]*?<\/dialog>/])
      assert.equal(h.match(tag)[0], admin.match(tag)[0], f + " repeats the desk's " + tag.source.slice(1, 9));
  // The desk's own menu row: Setup, the three monitoring views, Pivot table and Feedback, the same on the six pages but for the current marker.
  const deskMenu = (h, f) => one(h, /<\/header>\n<nav class="learn-menu">([\s\S]*?)<\/nav>/, f + " desk menu");
  const deskItems = ['<a id="setup-link" href="admin.html">Setup</a>', '<a id="monitor-link" href="monitor.html">Global</a>', '<a id="game-link" href="monitor-game.html">Game</a>',
    '<a id="handbook-link" href="monitor-handbook.html">Handbook</a>', '<a id="explore-link" href="explore.html">Pivot table</a>', '<a id="inbox-link" href="inbox.html">Feedback</a>'];
  desk.forEach(([f, h], i) => {
    const want = deskItems.map((it, j) => (j === i ? '<span class="current" aria-current="page">' + it.match(/>([^<]*)</)[1] + "</span>" : it)).join(" &middot;\n  ");
    assert.equal(deskMenu(h, f), want, f + " menu: one current item, the others linked");
  });
  // each monitor page names its view for monitor.js; each carries the Count select beside the period buttons
  assert.deepEqual(desk.slice(1, 4).map(([, h]) => [h.match(/<body data-view="(\w+)">/)[1], /<span id="days"[^]*<label class="pick">Count <select id="count"><\/select><\/label>/.test(h)]), [["global", true], ["game", true], ["handbook", true]]);
  assert.equal((admin.match(/monitor-link/g) || []).length, 1, "the old SEASONS-row link is gone");
  const chapters = readingOrder.filter((f) => !["index.html", "exercises.html", "grammar.html", "glossary.html", "postgresql-vs-sqlite.html"].includes(f));
  const linked = (f) => {
    const menu = one(learnHtml[f], /<nav class="learn-menu">([\s\S]*?)<\/nav>/, f + " menu");
    const cur = [...menu.matchAll(/<span class="current" aria-current="page">([^<]*)<\/span>/g)];
    if (f === "postgresql-vs-sqlite.html") { assert.equal(cur.length + (menu.match(/class="current"/g) || []).length, 0, f + ": an article, not in the menu row"); return menu; }
    assert.equal(cur.length, 1, f + ": one current item");
    assert.equal((menu.match(/class="current"/g) || []).length, chapters.includes(f) ? 2 : 1, f + ": Learning chapters is current on a learning page only");
    if (chapters.includes(f)) assert.ok(menu.includes(`<summary class="current">Learning chapters: ${cur[0][1]}</summary>`), f + " summary names the page");
    return menu.replace(cur[0][0], `<a href="${f === "index.html" ? "./" : f}">${cur[0][1]}</a>`).replace(/<summary class="current">[^<]*<\/summary>/, "<summary>Learning chapters</summary>");
  };
  const ref = linked("index.html");
  assert.match(ref, /<details class="learn-chapters"><summary>Learning chapters<\/summary><ol>/, "a native disclosure, no script needed");
  const items = [...ref.matchAll(/<a href="([^"]+)">([^<]*)<\/a>/g)];
  assert.deepEqual(items.map((m) => m[1]), ["./", ...chapters, "exercises.html", "grammar.html", "glossary.html"], "menu in table of contents order");
  assert.deepEqual(items.map((m) => m[2]).filter((t) => !/^\d/.test(t)), ["Index", "Exercises", "Grammar", "Glossary"]);
  items.slice(1, -3).forEach((m, i) => assert.ok(m[2].startsWith(`${i + 1}. `), "chapters numbered from 1: " + m[2]));
  // the game's consent banner and Statistics link, asked by handbook.js (one ritz.consent answer site-wide)
  assert.ok(foot.includes('<a href="../privacy.html">Privacy notice</a><span id="stats-link" hidden> &middot; <a href="#" id="btn-stats">Statistics</a></span>'), "the consent link in the footer");
  const banner = one(fs.readFileSync("site/index.html", "utf8"), /(<div id="consent"[\s\S]*?<\/div>)\n/, "the game's banner").replace('href="privacy.html"', 'href="../privacy.html"');
  for (const f of learnPages) {
    assert.ok(learnHtml[f].includes(banner + '\n<script type="module" src="handbook.js"></script>\n'), f + ": the game's banner, then handbook.js");
    if (f === "exercises.html") assert.ok(learnHtml[f].indexOf('src="handbook.js"') < learnHtml[f].indexOf('src="exercises.js"'), "consent set up before initAds");
    assert.equal(one(learnHtml[f], /<nav class="learn-nav muted">([\s\S]*?)<\/nav>/, f + " nav"), nav, f + " nav");
    assert.equal(one(learnHtml[f], /<footer class="learn-foot muted">([\s\S]*?)<\/footer>/, f + " footer"), foot, f + " footer");
    assert.equal(linked(f), ref, f + " menu (the current item is the page itself)");
  }
});

test("landing and privacy: the handbook's header nav under the masthead, its footer in .landing-foot", () => {
  const page = fs.readFileSync("site/index.html", "utf8");
  const labels = (h) => [...h.matchAll(/<a href="[^"]+"(?: id="[^"]+")?>([^<]*)<\/a>/g)].map((m) => m[1]);
  const nav = navItems(one(learnHtml["index.html"], /<nav class="learn-nav muted">([\s\S]*?)<\/nav>/, "index nav"));
  const foot = labels(one(learnHtml["index.html"], /<footer class="learn-foot muted">([\s\S]*?)<\/footer>/, "index footer"));
  const gameNavs = [...page.matchAll(/<nav class="landing-nav muted( mast-nav)?">([\s\S]*?)<\/nav>/g)].map((m) => m[2]);
  assert.equal(gameNavs.length, 2, "the landing card and the game's masthead");
  // the masthead's nav also carries the chapter line (next to The Ritz Affair) and the Back button
  const bare = gameNavs[1].replace(/<span class="mast-chapter">[\s\S]*?<\/span><\/span>/, "").replace(/<button id="btn-back"[\s\S]*?<\/button>/, "");
  assert.match(gameNavs[1], /The Ritz Affair<\/span><span class="mast-chapter"> &mdash; <span id="masthead-chapter"/);
  assert.equal(bare, gameNavs[0], "otherwise the same nav on both");
  assert.deepEqual(navItems(gameNavs[0]), nav);
  assert.deepEqual(navCurrent(gameNavs[0]), ["The Ritz Affair"], "the game's section in colour");
  const landingFoot = one(page, /<p class="muted landing-foot">([\s\S]*?)<\/p>/, "landing footer");
  assert.match(landingFoot, /<span id="stats-link" hidden>(?: |&nbsp;)&middot; <a href="#" id="btn-stats">Statistics<\/a><\/span>/, "the consent link app.js shows and relabels");
  assert.deepEqual(labels(landingFoot), foot, "the handbook's footer, Statistics included");
  // privacy.html runs no consent code: the same header, the footer without Statistics or a link to itself
  const privacy = fs.readFileSync("site/privacy.html", "utf8");
  const privacyNav = one(privacy, /<nav class="landing-nav muted">([\s\S]*?)<\/nav>/, "privacy nav");
  assert.deepEqual(navItems(privacyNav), nav);
  assert.deepEqual(navCurrent(privacyNav), [], "privacy.html is neither section");
  assert.deepEqual(labels(one(privacy, /<p class="muted landing-foot">([\s\S]*?)<\/p>/, "privacy footer")), foot.filter((t) => t !== "Statistics" && t !== "Privacy notice" && !t.startsWith("The Clerk's Desk")));
});

test("Day/Night button: the game's button on every handbook page, the desk and the board, theme.js draws the game's icons", async () => {
  const game = fs.readFileSync("site/index.html", "utf8");
  const btn = one(game, /\n(<button id="btn-theme"[^\n]*<\/button>)\n/, "the game's button");
  assert.equal(btn, `<button id="btn-theme" class="quiet theme-corner" title="Night edition" aria-label="Night edition">${themeButtonHtml("day")}</button>`);
  const corners = `<div class="corners">\n${feedbackButtonHtml}\n${btn}\n</div>`;
  assert.ok(game.includes("<body>\n" + corners + "\n"), "the game: Send feedback beside the button");
  const pages = { ...learnHtml, "../admin.html": fs.readFileSync("site/admin.html", "utf8"), "../leaderboard.html": fs.readFileSync("site/leaderboard.html", "utf8"), "../monitor.html": fs.readFileSync("site/monitor.html", "utf8"), "../monitor-game.html": fs.readFileSync("site/monitor-game.html", "utf8"), "../monitor-handbook.html": fs.readFileSync("site/monitor-handbook.html", "utf8"), "../explore.html": fs.readFileSync("site/explore.html", "utf8") };
  for (const [f, html] of Object.entries(pages)) {
    assert.ok(/<body( data-view="\w+")?>\n/.test(html) && html.includes(">\n" + corners + "\n"), f + ": the same Feedback link and button, first in the body");
    const head = html.slice(0, html.indexOf("</head>"));
    assert.ok(head.includes(f.startsWith("../") ? '<script src="learn/theme.js"></script>' : '<script src="theme.js"></script>'), f + ": theme.js in <head>, no defer (no flash)");
  }
  const js = fs.readFileSync("site/learn/theme.js", "utf8").replace(/' \+ A \+ '/g, one(themeButtonHtml("day"), /<svg class="icon moon" ([^>]*)>/, "attrs"));
  for (const mood of ["day", "night"]) assert.ok(js.includes(one(themeButtonHtml(mood), /^(<svg[\s\S]*<\/svg>)/, mood)), mood + " icon matches ui.js");
  assert.match(js, /"ritz\.theme"/, "the game's key");
  // the label follows the page's language (review R3-10): run it against a stub page per language
  for (const lang of ["en", "fr", "es"]) {
    const table = lang === "en" ? {} : (await import("./site/i18n/" + lang + ".js")).default;
    const btn = { setAttribute(k, v) { this[k] = v; } }; let ready;
    const doc = { documentElement: { lang, dataset: {} }, getElementById: () => btn, addEventListener: (e, f) => { ready = f; } };
    new Function("document", "localStorage", "matchMedia", js)(doc, { getItem: () => null, setItem() {} }, () => ({ matches: false, addEventListener() {} }));
    ready();
    assert.equal(btn.title, table["Night edition"] || "Night edition", lang + ": the day page offers the night edition in its language");
    btn.onclick();
    assert.equal(btn["aria-label"], table["Day edition"] || "Day edition", lang + ": and the day edition once night");
  }
});

test("AlephB back link: top left on privacy only; none on the game, the handbook, the desk or the board (owner)", () => {
  const link = '<a class="home-link" href="https://alephb.uk/">&larr; AlephB</a>\n';
  assert.ok(fs.readFileSync("site/privacy.html", "utf8").includes('<header class="masthead">\n' + link), "privacy: first in the masthead, level with the title");
  for (const [f, html] of Object.entries(learnHtml)) assert.doesNotMatch(html, /home-link/, f + " has no back link");
  for (const f of ["index.html", "admin.html", "leaderboard.html", "monitor.html", "monitor-game.html", "monitor-handbook.html", "explore.html", "inbox.html"])
    assert.doesNotMatch(fs.readFileSync("site/" + f, "utf8"), /home-link/, f + " has no back link");
});

test("handbook: the previous/next pager follows the table of contents, links resolve, labels name the target's title", () => {
  readingOrder.forEach((f, i) => {
    assert.ok(!learnHtml[f].includes('href="index.html"'), f + ": the index is linked as ./, its canonical address");
    const pager = one(learnHtml[f], /<nav class="learn-pager">([\s\S]*?)<\/nav>/, f + " pager");
    for (const [cls, want, word] of [["prev", readingOrder[i - 1], "Previous"], ["next", readingOrder[i + 1], "Next"]]) {
      const m = pager.match(new RegExp(`<a class="${cls}" href="([^"]+)">([^<]*)</a>`));
      if (!want) { assert.equal(m, null, `${f} has no ${cls}`); continue; }
      assert.ok(m, `${f} ${cls}`);
      assert.equal(m[1], want === "index.html" ? "./" : want, `${f} ${cls} (so A's next is B exactly when B's previous is A)`);
      assert.ok(fs.existsSync(LEARN + want), want);
      assert.equal(m[2], `${word}: ${one(learnHtml[want], /<h1>([^<]*)<\/h1>/, want + " h1")}`, `${f} ${cls} label`);
    }
  });
});

// Each indexed page's file under site/ and the sitemap that lists it: the game's on alephb.uk/ritz-affair/, the handbook's on
// alephb.uk/learn/ (publish.mjs serves site/sitemap.xml as ritz-affair/sitemap.xml and learn/sitemap.xml as is).
const SITEMAPS = [["site/sitemap.xml", "https://alephb.uk/ritz-affair/", "site/"], ["site/learn/sitemap.xml", "https://alephb.uk/learn/", "site/learn/"]];
const indexed = () => SITEMAPS.flatMap(([sm, host, dir]) => {
  const xml = fs.readFileSync(sm, "utf8"), locs = [...xml.matchAll(/<loc>([^<]*)<\/loc>/g)].map((m) => m[1]);
  return locs.map((loc) => {
    assert.ok(loc.startsWith(host), sm + " lists only " + host + ": " + loc);
    const rel = loc.slice(host.length);
    return { loc, rel, f: dir + (rel === "" || rel.endsWith("/") ? rel + "index.html" : rel) };
  });
});
test("handbook: the sitemaps list the landing page and privacy, and every learn page on alephb.uk, and nothing missing", () => {
  const files = indexed().map((e) => e.f);
  for (const f of files) assert.ok(fs.existsSync(f), "sitemap entry exists: " + f);
  assert.deepEqual([...new Set(files)].sort(), ["site/index.html", "site/fr/index.html", "site/es/index.html", "site/privacy.html", "site/fr/privacy.html", "site/es/privacy.html", ...learnPages.map((f) => "site/learn/" + f),
    ...LANG_DIRS.flatMap((l) => heldPages[l].map((f) => `site/learn/${l}/${f}`))].sort(), "French and Spanish handbook pages are indexed (owner, 2026-12-04)");
  assert.equal(files.length, new Set(files).size, "each page once");
});

test("search and previews: every indexed page has its own title, a description, a canonical at its sitemap URL, og tags and JSON-LD that parses", () => {
  const titles = new Set();
  for (const { loc, rel, f } of indexed()) {
    const h = fs.readFileSync(f, "utf8"), meta = (re) => (h.match(re) || [])[1];
    const title = meta(/<title>([^<]+)<\/title>/);
    assert.ok(title && !titles.has(title), f + " has a unique title");
    if (f.startsWith("site/learn/")) assert.ok(title.endsWith(" -- AlephB") && meta(/<meta property="og:title" content="([^"]+)">/) === title, f + " title and og:title end -- AlephB (owner, 2026-11-22)");
    titles.add(title);
    assert.equal(meta(/<link rel="canonical" href="([^"]+)">/), loc, f + " canonical is its sitemap URL");
    if (rel.endsWith("privacy.html")) continue;
    assert.ok(meta(/<meta name="description" content="([^"]{50,})">/), f + " description");
    assert.ok(meta(/<meta property="og:title" content="([^"]+)">/), f + " og:title");
    assert.equal(meta(/<meta property="og:url" content="([^"]+)">/), loc, f + " og:url");
    assert.equal(meta(/<meta property="og:image" content="([^"]+)">/), "https://alephb.uk/ritz-affair/landing-pillow.jpg", f + " og:image");
    assert.ok(fs.existsSync("site/landing-pillow.jpg") && h.includes('<meta name="twitter:card" content="summary_large_image">'), f + " twitter card");
    const ld = JSON.parse(meta(/<script type="application\/ld\+json">([^<]+)<\/script>/));
    assert.equal(ld["@context"], "https://schema.org", f + " JSON-LD");
    if (f.startsWith("site/learn/")) assert.deepEqual(ld.isPartOf, { "@type": "WebSite", name: "AlephB", url: "https://alephb.uk/" }, f + " is part of alephb.uk");
  }
  for (const f of ["admin.html", "leaderboard.html", "monitor.html", "explore.html"]) assert.doesNotMatch(fs.readFileSync("site/" + f, "utf8"), /canonical|og:title/, f + " stays out of search");
});

test("handbook: no page names a game table or a cast member", () => {
  const tables = [...new Set(data.chapters.flatMap((c) => c.tables))];
  const cast = data.cast.flatMap((c) => [c.name, c.name.split(" ").pop()]);
  assert.ok(tables.length >= 13 && cast.length >= 12);
  for (const f of learnPages) {
    let text = unentity(learnHtml[f]);
    for (const c of data.chapters) text = text.split(c.title).join(" "); // chapter titles are allowed ("The Neighbouring Suite")
    for (const w of [...tables, ...cast]) assert.doesNotMatch(text, new RegExp(`\\b${w}\\b`, "i"), `${f} mentions ${w}`);
  }
});

test("handbook: every code block is already coloured by colour_learn.mjs", () => {
  let n = 0;
  for (const f of learnPages)
    for (const [, inner] of learnHtml[f].matchAll(/<pre(?: class="wrong")?><code>([\s\S]*?)<\/code><\/pre>/g)) {
      n++;
      assert.equal(colourBlock(inner), inner, `${f}: a code block is not coloured, run node colour_learn.mjs`);
    }
  assert.ok(n >= 40, "the handbook's code blocks were found");
});

test("handbook: each learning chapter's side menu lists the fourteen in order, its own sections under it", () => {
  assert.equal(chapterLinks.length, 14);
  const ids = [];
  for (const f of learnPages) {
    const h = learnHtml[f];
    assert.equal(sideMenuPage(h, f), h, f + ": run node colour_learn.mjs");
    const heads = [...h.matchAll(/<h2( id="([\w-]+)")?[^>]*>/g)];
    if (!["index.html", "exercises.html"].includes(f)) heads.forEach((m) => { assert.ok(m[2], f + ": every h2 has an id"); ids.push(m[2]); });
    const nav = h.match(/<nav class="side-menu" aria-label="Learning chapters"><ol>([\s\S]*?)<\/ol><\/nav>/);
    assert.equal(!!nav, chapterLinks.includes(f), f + ": a side menu on the learning chapters only");
    if (!nav) continue;
    assert.ok(h.includes('<main class="learn with-side">\n<!-- side menu: colour_learn.mjs -->\n'), f);
    const top = nav[1].replace(/\n    <ol>[\s\S]*?<\/ol>\n  /, "");
    const pages = [...top.matchAll(/<li(?: class="here")?>(?:<a href="([^"]+)">|<span aria-current="page">)/g)].map((m) => m[1] || f);
    assert.deepEqual(pages, chapterLinks, f + ": all fourteen, in table of contents order");
    assert.equal((top.match(/class="here"/g) || []).length, 1, f + ": one current chapter");
    assert.deepEqual([...nav[1].matchAll(/<a href="#([\w-]+)">/g)].map((m) => m[1]), heads.map((m) => m[2]), f + ": its sections are its h2s");
  }
  assert.equal(new Set(ids).size, ids.length, "h2 ids are unique across the handbook");
});

test("handbook: every example passes the strict terminal; each wrong one is refused, its refusal written by colour_learn.mjs", () => {
  const bakery = bakerySchema(learnHtml["database.html"]);
  assert.deepEqual(Object.keys(bakery).sort(), ["customer", "order_item", "orders", "product", "refund", "staff", "staff_leave"]);
  let wrong = 0;
  for (const f of learnPages) {
    assert.equal(colourPage(learnHtml[f], bakery), learnHtml[f], f + ": run node colour_learn.mjs");
    for (const [, cls, inner] of learnHtml[f].matchAll(/<pre( class="wrong")?><code>([\s\S]*?)<\/code><\/pre>/g)) {
      const q = plainSql(inner);
      if (/^\s*CREATE TABLE/.test(q)) continue;
      if (cls) { wrong++; assert.ok(strictCheck(q, bakery), f + " wrong example refused: " + q); }
      else assert.equal(strictCheck(q, bakery), null, f + ": " + q);
    }
  }
  assert.ok(wrong >= 10);
  const page = learnHtml["grammar.html"];
  for (const [a, [f]] of Object.entries(STRICT_SECTIONS)) {
    assert.match(learnHtml[f + ".html"], new RegExp(`<h2 id="${a}"[ >]`), "section " + a + " on " + f);
    assert.ok(page.includes(f === "grammar" ? `href="#${a}"` : `href="${f}.html#${a}"`), "the grammar hub lists " + a);
  }
  assert.match(page, /follows PostgreSQL's rules/);
  assert.match(page, /<h2 id="order-of-execution">/);
  const ids = learnPages.flatMap((f) => [...learnHtml[f].matchAll(/ id="([\w-]+)"/g)].map((m) => m[1]));
  for (const a of Object.keys(STRICT_SECTIONS)) assert.equal(ids.filter((i) => i === a).length, 1, a + " is unique across the handbook");
  for (const f of learnPages)   // every in-handbook anchor link lands on an id
    for (const [, p, a] of learnHtml[f].matchAll(/href="([\w-]*\.html)?#([\w-]+)"/g))
      assert.match(learnHtml[p || f], new RegExp(` id="${a}"`), f + " links " + (p || "") + "#" + a);
  assert.ok(fs.readFileSync("site/index.html", "utf8").includes('class="dialect" href="learn/grammar.html"'), "the terminal's PostgreSQL label");
  assert.equal(strictCheck("SELECT id FROM orders WHERE day = 20260302", bakery).anchor, "types", "the page's text-against-number claim");
});

// --- The handbook's interactive exercises (site/learn/exercises.js) -------------------------------------------
// Each solution run on the bakery database by Python's sqlite3 with the terminal's semantics (generate_db.strict_conn),
// as the page runs it in sql.js, then checked the way the page checks a student's result.
const EX_RE = /<p class="exercise" id="([^"]+)"([^>]*)>[\s\S]*?Expected: (\d+) rows?\.<\/p>\n<details class="solution"><summary>Solution<\/summary>\n<pre><code>([\s\S]*?)<\/code><\/pre>\n<table class="result">([\s\S]*?)<\/table>/g;
const exercises = [...learnHtml["exercises.html"].matchAll(EX_RE)].map(([, slug, attrs, rows, code, table]) => {
  const dataset = Object.fromEntries([...attrs.matchAll(/data-(\w+)(?:="([^"]*)")?/g)].map(([, k, v]) => [k, v ?? ""]));
  const cells = (tag, tr) => [...tr.matchAll(new RegExp(`<${tag}>([^<]*)</${tag}>`, "g"))].map((m) => unentity(m[1]));
  const trs = [...table.matchAll(/<tr>([\s\S]*?)<\/tr>/g)].map((m) => m[1]);
  return { slug, opts: checkOptions(dataset), rows: Number(rows), sql: plainSql(code),
    page: { columns: cells("th", trs[0]), values: trs.slice(1).map((tr) => cells("td", tr).map((v) => (v === "NULL" ? null : v))) } };
});
// Queries run on the bakery of one learn folder (its database.html's script), English by default.
const runOnBakery = (sqls, dir = "site/learn") => JSON.parse(execFileSync("python3", ["-c", `
import sys, json, erd, generate_db as g
conn = g.strict_conn(erd.bakery_conn(open(sys.argv[1] + "/database.html", encoding="utf-8").read()))
out = []
for q in json.load(sys.stdin):
    cur = conn.execute(g.sqlite_sql(q))
    out.append({"columns": [d[0] for d in cur.description], "values": [list(r) for r in cur.fetchall()]})
print(json.dumps(out))`, dir], { input: JSON.stringify(sqls), encoding: "utf8" }));
const exRun = runOnBakery(exercises.map((e) => e.sql));

test("exercises: each solution's result marks its own question solved, and no other one", () => {
  assert.equal(exercises.length, 23);
  exercises.forEach((e, i) => {
    const res = exRun[i];
    assert.equal(res.values.length, e.rows, e.slug + ": the expected row count");
    assert.ok(sameResult(e.page, res, e.opts), e.slug + ": the page's printed result is the real one");
    exercises.forEach((o, j) => assert.equal(sameResult(res, exRun[j], o.opts), i === j, `${e.slug} result against ${o.slug}`));
    assert.ok(tablesNamed(e.sql, Object.keys(bakerySchema(learnHtml["database.html"]))).length >= 1, e.slug);
    const flipped = { ...res, values: [...res.values].reverse() };
    if (res.values.length > 1) assert.equal(sameResult(flipped, res, e.opts), !e.opts.ordered, e.slug + ": row order counts only when asked");
    assert.equal(sameResult({ ...res, values: res.values.slice(1) }, res, e.opts), false, e.slug + ": a missing row");
    const wider = { columns: ["x", ...res.columns].reverse(), values: res.values.map((r) => ["junk", ...r].reverse()) };
    assert.ok(sameResult(wider, res, e.opts), e.slug + ": extra columns, other order, other names");
  });
});

// Review R4-2 / R4-3 (2026-12-06): the catalogue price fails exercise 10, and exercise 13 takes the customer and both towns.
test("exercises: product.price fails Takings per day; Referred from afar needs only what it asks", () => {
  const by = Object.fromEntries(exercises.map((e, i) => [e.slug, [e, exRun[i]]]));
  const [ten, tenRes] = by["takings-per-day"], [thirteen, thirteenRes] = by["referred-from-afar"];
  const [catalogue, threeCols] = runOnBakery([
    ten.sql.replace("oi.unit_price", "p.price").replace("JOIN order_item AS oi ON oi.order_id = o.id", "$& JOIN product AS p ON p.id = oi.product_id"),
    "SELECT n.name, n.town, r.town FROM customer AS n JOIN customer AS r ON r.id = n.referred_by WHERE n.town <> r.town AND n.joined >= '2026-01-01'"]);
  assert.equal(sameResult(catalogue, tenRes, ten.opts), false, "the catalogue price is not the price paid that week");
  assert.ok(sameResult(threeCols, thirteenRes, thirteen.opts), "the customer and both towns solve exercise 13");
});

// French and Spanish (plan 2026-12-04-french-spanish, P2): what the English tests above pin, on each language folder.
test("handbook languages: each folder's chrome is one, its tags name its language, every link and Try it name resolves, every exercise solves itself alone", () => {
  assert.deepEqual(LANG_DIRS, ["fr", "es"]);
  const LOCALE = { en: "en_GB", fr: "fr_FR", es: "es_ES" };
  const seo = (l, f, h) => {
    assert.match(h, new RegExp(`^<!DOCTYPE html>\\n<html lang="${l}"`), f + " lang");
    assert.ok(h.includes(`<meta property="og:locale" content="${LOCALE[l]}">`), f + " og:locale");
    assert.deepEqual([...h.matchAll(/<meta property="og:locale:alternate" content="(\w+)">/g)].map((m) => m[1]).sort(), Object.values(LOCALE).filter((v) => v !== LOCALE[l]).sort(), f + " og:locale:alternate");
    assert.equal(JSON.parse(one(h, /<script type="application\/ld\+json">([^<]+)<\/script>/, f + " JSON-LD")).inLanguage, l, f + " inLanguage");
  };
  for (const f of learnPages) seo("en", f, learnHtml[f]);
  for (const l of LANG_DIRS) {
    const pages = langHtml[l], at = (f) => `learn/${l}/${f}`;
    assert.deepEqual(Object.keys(pages), learnPages, l + " holds every page");
    const chrome = (h) => [/<div class="corners">[\s\S]*?<\/div>/, /<header[\s\S]*?<\/header>/, /<footer[\s\S]*?<\/footer>/, /<div id="consent"[\s\S]*?<\/div>/].map((re) => one(h, new RegExp("(" + re.source + ")"), "chrome"));
    const first = chrome(pages["index.html"]);
    assert.notDeepEqual(first, chrome(learnHtml["index.html"]), l + ": translated");
    const ids = Object.fromEntries(Object.entries(pages).map(([f, h]) => [f, new Set([...h.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1]))]));
    const names = Object.fromEntries([...pages["exercises.html"].matchAll(/<p class="exercise" id="([^"]+)"[^>]*><b>(?:\d+\. )?([^<]*?)\.?<\/b>/g)].map((m) => [m[1], m[2]]));
    assert.equal(Object.keys(names).length, 23, l + " exercises");
    for (const [f, h] of Object.entries(pages)) {
      seo(l, at(f), h);
      assert.deepEqual(chrome(h), first, at(f) + ": the same corner buttons, masthead nav, footer and consent banner as the index");
      assert.doesNotMatch(h, /\u00a0|&nbsp;(?=[:;?!])/, at(f) + ": a plain space before : ; ? !");
      assert.equal(h, h.normalize("NFC"), at(f) + " is NFC");
      for (const [, href, text] of h.matchAll(/<a [^>]*?href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g)) {
        if (/^([a-z]+:|\.\.\/)/i.test(href)) continue;   // other sites, and the English folders above (the game, its privacy notice)
        const [pg, anchor] = href.split("#"), to = pg === "" ? f : pg === "./" ? "index.html" : pg;
        assert.ok(to in pages, at(f) + " links a page the folder lacks: " + href);
        if (anchor) assert.ok(ids[to].has(anchor), at(f) + " links a missing anchor: " + href);
        if (to === "exercises.html" && anchor in names && f !== "index.html")   // the index card is a call to warm up, not the exercise by name
          assert.equal(text.replace(/<[^>]+>/g, ""), names[anchor], at(f) + ": the link names the exercise as exercises.html does");
      }
      // every stated row count is the pasted result's
      for (const [, n, table] of h.matchAll(/(\d+) [^\s<.]+\.<\/p>\n<details class="solution"><summary>[^<]*<\/summary>\n<pre><code>[\s\S]*?<\/code><\/pre>\n<table class="result">([\s\S]*?)<\/table>/g))
        assert.equal((table.match(/<tr>/g) || []).length - 1, Number(n), at(f) + ": the expected row count is the result's");
    }
    // the exercises, as the page checks them: each solution marks its own question solved and no other
    const exs = [...pages["exercises.html"].matchAll(/<p class="exercise" id="([^"]+)"([^>]*)>[\s\S]*?<details class="solution"><summary>[^<]*<\/summary>\n<pre><code>([\s\S]*?)<\/code><\/pre>/g)].map(([, slug, attrs, code]) =>
      ({ slug, sql: plainSql(code), opts: checkOptions(Object.fromEntries([...attrs.matchAll(/data-(\w+)(?:="([^"]*)")?/g)].map(([, k, v]) => [k, v ?? ""]))) }));
    assert.deepEqual(exs.map((e) => e.slug), exercises.map((e) => e.slug), l + ": the English exercises, in order");
    assert.deepEqual(exs.map((e) => e.opts), exercises.map((e) => e.opts), l + ": the same checks");
    const run = runOnBakery(exs.map((e) => e.sql), LEARN + l);
    exs.forEach((e, i) => {
      assert.equal(run[i].values.length, exercises[i].rows, at("exercises.html") + " " + e.slug + ": the English row count");
      exs.forEach((o, j) => assert.equal(sameResult(run[i], run[j], o.opts), i === j, `${l}: ${e.slug} result against ${o.slug}`));
    });
  }
});

test("exercises: the order rule, the needed columns, the number tolerance", () => {
  assert.deepEqual(checkOptions({}), { ordered: false, need: null, tol: 1e-6 });
  assert.deepEqual(checkOptions({ ordered: "", need: "0,3", tolerance: "0.01" }), { ordered: true, need: [0, 3], tol: 0.01 });
  assert.ok(sameValue(7, "07") && sameValue(4.5, "4.50") && sameValue(21, 21.000000000000004) && sameValue(null, undefined));
  assert.ok(!sameValue(null, 0) && !sameValue("a", "A") && !sameValue(3.33, 3.32));
  assert.ok(sameValue(3.325, 3.32, 0.01) && sameValue(3.33, 3.32, 0.01) && !sameValue(3.34, 3.32, 0.01));
  const sol = { columns: ["id", "name"], values: [[4, "Croissant"], [6, "Almond croissant"]] };
  assert.ok(sameResult({ columns: ["name"], values: [["Almond croissant"], ["Croissant"]] }, sol, { need: [1] }), "only the name is asked");
  assert.ok(!sameResult({ columns: ["name"], values: [["Almond croissant"], ["Croissant"]] }, sol), "the id too, by default");
  assert.ok(sameResult(null, { columns: ["a"], values: [] }) && !sameResult(null, sol));
  assert.deepEqual(tablesNamed("SELECT 1 FROM orders o JOIN order_item oi ON 1 ORDER BY 1", ["customer", "order_item", "orders", "product"]), ["order_item", "orders"]);
});

test("exercises: every Try it link names a question; the page keeps its static content and loads its module", () => {
  const ids = exercises.map((e) => e.slug);
  for (const f of learnPages)
    for (const [, slug] of learnHtml[f].matchAll(/exercises\.html#([\w-]+)/g)) assert.ok(ids.includes(slug), f + " links " + slug);
  const page = learnHtml["exercises.html"];
  assert.equal((page.match(/<details class="solution">/g) || []).length, 23);
  assert.match(page, /<section id="workbench" class="workbench" hidden/, "the interactive part shows only once the script runs");
  assert.match(page, /<script type="module" src="exercises\.js"><\/script>/);
  assert.match(page, /class="dialect" href="grammar\.html"/, "the terminal's link to the grammar");
  assert.match(strictHtml(strictCheck("SELECT name FROM product WHERE price == 2", bakerySchema(learnHtml["database.html"])), ""), /href="select-where\.html#double-equals"/);
  assert.doesNotMatch(page + fs.readFileSync("site/learn/exercises.js", "utf8"), /[^\n -~]/, "pure ASCII");
});

// --- The lesson pages' small tasks (div.task; handbook.js adds Try it here, tasks.js the terminal) -------------
const TASK_RE = /<div class="task"([^>]*)>\n<p class="task-q"><b>Your turn\.<\/b> [\s\S]*? &middot; Expected: (\d+) rows?\.<\/p>\n<details class="solution"><summary>Solution<\/summary>\n<pre><code>([\s\S]*?)<\/code><\/pre>\n<table class="result">([\s\S]*?)<\/table>\n<\/details>\n<\/div>/g;
const tasks = CHAPTERS.flatMap(([f]) => [...learnHtml[f].matchAll(TASK_RE)].map(([, attrs, rows, code, table]) => {
  const dataset = Object.fromEntries([...attrs.matchAll(/data-(\w+)(?:="([^"]*)")?/g)].map(([, k, v]) => [k, v ?? ""]));
  const cells = (tag, tr) => [...tr.matchAll(new RegExp(`<${tag}>([^<]*)</${tag}>`, "g"))].map((m) => unentity(m[1]));
  const trs = [...table.matchAll(/<tr>([\s\S]*?)<\/tr>/g)].map((m) => m[1]);
  return { f, opts: checkOptions(dataset), rows: Number(rows), sql: plainSql(code),
    page: { columns: cells("th", trs[0]), values: trs.slice(1).map((tr) => cells("td", tr).map((v) => (v === "NULL" ? null : v))) } };
}));
const taskRun = JSON.parse(execFileSync("python3", ["-c", `
import sys, json, erd, generate_db as g
conn = g.strict_conn(erd.bakery_conn(open("site/learn/database.html").read()))
out = []
for q in json.load(sys.stdin):
    cur = conn.execute(g.sqlite_sql(q))
    out.append({"columns": [d[0] for d in cur.description], "values": [list(r) for r in cur.fetchall()]})
print(json.dumps(out))`], { input: JSON.stringify(tasks.map((t) => t.sql)), encoding: "utf8" }));

test("tasks: every learning chapter has one or two, static and complete; each solution runs, passes the strict terminal and marks itself solved", () => {
  const bakery = bakerySchema(learnHtml["database.html"]);
  for (const [f] of CHAPTERS) {
    const n = (learnHtml[f].match(/<div class="task"/g) || []).length;
    assert.ok(n >= 1 && n <= 2, f + ": one or two tasks");
    assert.equal([...learnHtml[f].matchAll(TASK_RE)].length, n, f + ": every task in the static shape (question, row count, closed solution)");
  }
  assert.equal(tasks.length, 16);
  tasks.forEach((t, i) => {
    const res = taskRun[i];
    assert.equal(strictCheck(t.sql, bakery), null, t.f + ": " + t.sql);
    assert.equal(res.values.length, t.rows, t.f + ": the expected row count");
    assert.ok(sameResult(t.page, res, t.opts), t.f + ": the printed result is the real one");
    assert.ok(sameResult(res, res, t.opts), t.f + ": the solution marks itself solved");
    assert.equal(sameResult({ ...res, values: res.values.slice(1) }, res, t.opts), false, t.f + ": a missing row");
  });
  const hb = fs.readFileSync("site/learn/handbook.js", "utf8");
  assert.match(hb, /import\("\.\/tasks\.js"\)/, "tasks.js (and sql.js) load only on the first click");
  assert.doesNotMatch(hb, /^import .*tasks\.js/m);
  assert.ok(learnHtml["exercises.html"].includes(`<script src="${SQL_JS}" integrity="${SQL_JS_SRI}" crossorigin="anonymous">`), "the lesson pages load the exercises page's sql.js");
  assert.doesNotMatch(fs.readFileSync("site/learn/tasks.js", "utf8") + fs.readFileSync("site/learn/bakery.js", "utf8"), /[^\n -~]/, "pure ASCII");
});

test("exercises: the level shown first and the question each level button selects", () => {
  const items = [["a", "Warm-up"], ["b", "Warm-up"], ["c", "Practice"], ["d", "Challenge"], ["e", "Challenge"]].map(([slug, level]) => ({ slug, level }));
  assert.equal(startLevel(items, [], null), "Warm-up");
  assert.equal(startLevel(items, ["a", "b"], null), "Practice", "the first level with a question left");
  assert.equal(startLevel(items, [], "d"), "Challenge", "the linked question's level wins");
  assert.equal(startLevel(items, ["a", "b", "c", "d", "e"], null), "Warm-up", "all solved: the first level");
  assert.equal(levelPick(items, "Challenge", ["d"]).slug, "e", "its first unsolved question");
  assert.equal(levelPick(items, "Warm-up", ["a", "b"]).slug, "a", "all solved: its first question");
  const page = learnHtml["exercises.html"];
  const levelHeads = (h) => [...h.matchAll(/<h2 data-level="([\w-]+)">([^<]*)<\/h2>\n<p class="exercise"/g)].map((m) => m.slice(1));
  assert.deepEqual(levelHeads(page), [["warm-up", "Warm-up"], ["practice", "Practice"], ["challenge", "Challenge"]], "each level heading opens its questions");
  // GA's level is the heading's data-level, never its translated text
  for (const l of LANG_DIRS) if (langHtml[l]["exercises.html"]) {
    const heads = levelHeads(langHtml[l]["exercises.html"]);
    assert.deepEqual(heads.map((x) => x[0]), ["warm-up", "practice", "challenge"], l + ": GA's level names stay English");
    for (const [id, text] of heads) assert.equal(levelId(text, id), id);
  }
  assert.equal(levelId("Warm-up"), "warm-up", "without the attribute, the English heading");
  const exJs = fs.readFileSync(LEARN + "exercises.js", "utf8");
  assert.match(exJs, /lid: levelId\(h\.textContent, h\.dataset\.level\)/);
  assert.equal((exJs.match(/level: [^,}]*lid\b|level = cur\.lid/g) || []).length, 3, "every GA level reads the id");
  assert.match(page, /<div id="ex-static">\n<h2 data-level="warm-up">Warm-up<\/h2>/, "the static questions, hidden by the script only");
  assert.match(page, /<details class="howto"><summary class="label">HOW TO USE THIS PAGE<\/summary>/, "closed by default, titled like HISTORY");
  assert.ok(page.indexOf('class="howto"') < page.indexOf('id="workbench"'), "above the workbench in the HTML, read without JavaScript");
  const js = fs.readFileSync(LEARN + "exercises.js", "utf8");
  assert.match(js, /bench\.querySelector\("\.wb-question"\)\.prepend\(howto\)/, "the script moves it above the question choice");
  assert.match(page, /<p id="ex-status" class="ex-status" aria-live="polite" hidden><\/p>/, "no empty frame");
  assert.doesNotMatch(js, /Run a query: the result is checked here|Solved\. Your result matched|Solved\. That is the answer/, "the solved mark says it alone");
  assert.match(page, /<span class="label">SCHEMA<\/span><button type="button" id="btn-erd" class="quiet" title="Enlarge the schema" aria-label="Enlarge the schema"><\/button><span class="erd-legend muted wb-legend">[\s\S]*?<\/span>\n    <\/span><\/div>/);
  assert.match(js, /erdButtonHtml\(large\)/, "the game's Enlarge/Close icon");
  assert.doesNotMatch(page, /class="in-game"/, "no In the game line on the exercises page (owner, 2026-10-20)");
  assert.match(page, /<span id="ex-solved" class="ex-solved" hidden>&#x2713; Solved<\/span>/);
  assert.match(page, /<details class="ex-history"><summary class="label">HISTORY<\/summary><ol id="history"><\/ol><\/details>/);
  // the game's ad box under the bakery schema, the house ad linking the handbook; no other handbook page has one
  const box = (h) => one(h, /(<details id="press-box"[\s\S]*?<\/details>)/, "ad box");
  assert.equal(box(page).replace(/\.\.\/handbook-ad/g, "handbook-ad").replace('href="./"', 'href="learn/" target="_blank" rel="noopener"').replace(/<!--[\s\S]*?-->\s*/g, ""),
    box(fs.readFileSync("site/index.html", "utf8")), "the same box as the game's");
  assert.ok(page.indexOf('id="press-box"') > page.indexOf("<!-- /bakery schema -->") && page.indexOf('id="press-box"') < page.indexOf('<div class="wb-terminal">'), "under the schema");
  for (const f of learnPages) if (f !== "exercises.html") assert.doesNotMatch(learnHtml[f], /press-box|adsbygoogle/, f + " carries no ad");
  assert.match(fs.readFileSync("site/privacy.html", "utf8"), /ritz\.exercises\.history/);
});

// R5-14 (owner, 2026-12-06): the French and Spanish pages show the house ad repainted in their language
test("house ad: the French and Spanish game and exercises pages use their own language's day and night prints", () => {
  for (const lang of ["fr", "es"]) {
    for (const f of ["handbook-ad.jpg", "handbook-ad-night.jpg"]) assert.ok(fs.statSync(`site/${lang}/${f}`).size > 50000, `site/${lang}/${f}`);
    for (const [page, pre] of [[`site/${lang}/index.html`, ""], [`site/learn/${lang}/exercises.html`, `../../${lang}/`]]) {
      const box = one(fs.readFileSync(page, "utf8"), /(<a class="press-notice"[\s\S]*?<\/a>)/, "house ad");
      assert.deepEqual([...box.matchAll(/src="([^"]+)"/g)].map((m) => m[1]), [pre + "handbook-ad.jpg", pre + "handbook-ad-night.jpg"], page);
    }
  }
});

// alephb.uk serves the game at /ritz-affair/ and the handbook at /learn/ (publish.mjs, pushed to alephb-site by
// .github/workflows/publish-alephb.yml); mystery.alephb.uk serves only the bridge (publish.mjs bridge).
const SKIPPED = new Set(["robots.txt", "ads.txt", ".gitkeep", ".DS_Store"]);
test("publish: alephb-site gets every file of site/, every local URL and import resolves across both folders, one versioned URL per module", () => {
  const files = publishFiles("site");
  const want = fs.readdirSync("site", { recursive: true }).filter((f) => !fs.statSync("site/" + f).isDirectory() && !SKIPPED.has(path.basename(f)))
    .map((f) => (f.startsWith("learn/") ? f : "ritz-affair/" + f)).sort();
  assert.deepEqual(Object.keys(files).sort(), want, "every page and asset, the season files the deploy built included");
  for (const f of Object.keys(files)) assert.ok(f.startsWith("ritz-affair/") || f.startsWith("learn/"), f + ": only ritz-affair/ and learn/");
  if (fs.existsSync("site/season-1.sqlite")) assert.ok(files["ritz-affair/season-1.sqlite"] && files["ritz-affair/season-1.json"]);
  const v = "abc1234", out = Object.fromEntries(Object.entries(files).map(([f, t]) => [f, typeof t === "string" ? versionText(f, t, v) : t]));
  const has = (f) => Object.hasOwn(out, f);
  const modules = new Map();   // module path -> the URLs it is reached by
  for (const [f, t] of Object.entries(out)) {
    if (typeof t !== "string") continue;
    if (!/^ritz-affair\/(?:(?:fr|es)\/)?privacy\.html$/.test(f) && f !== "ritz-affair/shared.js") assert.doesNotMatch(t, /mystery\.alephb\.uk/, f + " names the new home");   // privacy tells of the bridge; shared.js OLD_ORIGIN, the only origin boot imports from
    const dir = path.posix.dirname(f);
    if (f.endsWith(".html")) {
      assert.equal(t.split(ADSENSE_META).length, 2, f + " carries the AdSense account tag once");
      for (const [, a, u] of t.matchAll(/\b(src|href)="([^"]+)"/g)) {
        const p = u.split(/[?#]/)[0];
        if (!p || /^([a-z]+:|\/\/|#)/i.test(u)) continue;
        const to = path.posix.normalize(dir + "/" + p + (p.endsWith("/") ? "index.html" : ""));
        assert.ok(has(to), f + " links a missing file: " + u);
        if (/\.(js|css)$/.test(p)) assert.ok(u.endsWith("?v=" + v), f + " versions " + u);
        if (p.endsWith(".js") && a === "src") modules.set(to, new Set([...(modules.get(to) || []), u.split("?")[1]]));
      }
    }
    if (f.endsWith(".js"))
      for (const [, u] of t.matchAll(/(?:\bfrom\s*|\bimport\s*\(?\s*)"(\.\.?\/[^"]+)"/g)) {
        const [p, q] = u.split("?"), to = path.posix.normalize(dir + "/" + p);
        assert.ok(has(to), f + " imports a missing module: " + u);
        assert.equal(q, "v=" + v, f + " versions " + u);
        modules.set(to, new Set([...(modules.get(to) || []), q]));
      }
  }
  for (const [m, qs] of modules) assert.equal(qs.size, 1, m + " has one URL");
  assert.ok(modules.has("ritz-affair/stats.js"), "learn/handbook.js and app.js share the game's stats.js");
  assert.match(out["learn/exercises.js"], /from "\.\.\/ritz-affair\/terminal\.js\?v=abc1234"/);
  assert.match(out["ritz-affair/index.html"], /href="\.\.\/learn\/exercises\.html#meet-the-staff"/);
  assert.match(out["ritz-affair/admin.html"], /src="\.\.\/learn\/theme\.js\?v=abc1234"/);
  assert.match(out["ritz-affair/index.html"], /<link rel="canonical" href="https:\/\/alephb\.uk\/ritz-affair\/">/);
  assert.match(out["learn/like.html"], /<link rel="canonical" href="https:\/\/alephb\.uk\/learn\/like\.html">/);
  assert.equal([...out["learn/sitemap.xml"].matchAll(/<loc>https:\/\/alephb\.uk\/learn\//g)].length, learnPages.length + LANG_DIRS.reduce((n, l) => n + heldPages[l].length, 0), "the /learn/ sitemap lists every page, each language's too");
  assert.doesNotMatch(out["ritz-affair/sitemap.xml"], /\/learn\//, "the game's sitemap lists its own pages only");
  assert.equal(GAME_URL, "https://alephb.uk/ritz-affair/");
  assert.equal(HANDBOOK, "https://alephb.uk/learn/");
});

test("publish: mystery.alephb.uk is named only by the bridge, the docs and test fixtures", () => {
  const named = execFileSync("git", ["grep", "-l", "mystery\\.alephb\\.uk"], { encoding: "utf8" }).split("\n").filter(Boolean);
  const allowed = (f) => f === "publish.mjs" || f === "site/shared.js" || /^site\/(?:(?:fr|es)\/)?privacy\.html$/.test(f) || f === "CLAUDE.md" || f === "README.md" || f.startsWith("docs/") || /^test_\w+\.(mjs|py)$/.test(f) || f.startsWith(".github/workflows/");
  assert.deepEqual(named.filter((f) => !allowed(f)), [], "the site and the scripts name alephb.uk");
});

test("bridge: index.html carries the ritz.* keys in the fragment only, the query kept; every other page redirects to its new URL", () => {
  assert.equal(bridgeTarget("", []), GAME_URL);
  assert.equal(bridgeTarget("?season=s3&board=https%3A%2F%2Fx", [["other", "1"]]), GAME_URL + "?season=s3&board=https%3A%2F%2Fx", "nothing of ours saved: a plain redirect");
  const saved = [["ritz.learn", JSON.stringify({ solved: [1, 2], badges: ["Tourist"], notes: "été" })], ["ritz.theme", "night"],
    ["ritz.exercises", "[\"the-cheap-shelf\"]"], ["ritz.admin.board", "https://script.google.com/macros/s/x/exec"], ["_ga", "no"]];
  const to = bridgeTarget("?season=s3", saved);
  const u = new URL(to);
  assert.equal(u.origin + u.pathname, GAME_URL);
  assert.equal(u.search, "?season=s3", "the query stays a query");
  assert.match(u.hash, /^#import=[A-Za-z0-9_-]+$/, "the keys travel in the fragment, base64url");
  assert.deepEqual(readImport(u.hash), Object.fromEntries(saved.filter(([k]) => k.startsWith("ritz."))), "every ritz.* key, nothing else, UTF-8 intact");
  // the page runs that same function on this origin's localStorage, with no GA or ad tag
  const html = bridgeHtml(), js = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  assert.doesNotMatch(html, /googletagmanager|adsbygoogle|gtag|\.js/);
  assert.ok(html.includes('<meta name="robots" content="noindex">'), "the bridge page is noindex (thin moved page)");
  let went = "";
  const store = new Map(saved);
  const ls = { get length() { return store.size; }, key: (i) => [...store.keys()][i], getItem: (k) => store.get(k) ?? null };
  new Function("localStorage", "location", js)(ls, { search: "?season=s3", replace: (x) => { went = x; } });
  assert.equal(went, to);
  new Function("localStorage", "location", js)({ get length() { throw new Error("blocked"); } }, { search: "?a=1", replace: (x) => { went = x; } });
  assert.equal(went, GAME_URL + "?a=1", "blocked storage: a plain redirect");
  const bridge = bridgeFiles("site");
  const pages = fs.readdirSync("site", { recursive: true }).filter((f) => f.endsWith(".html") && !/^(learn\/)?(fr|es)\//.test(f)).sort();
  assert.deepEqual(Object.keys(bridge).filter((f) => f.endsWith(".html")).sort(), pages, "every old page is served");
  for (const f of pages) {
    if (f === "index.html") continue;
    const want = f === "learn/index.html" ? HANDBOOK : f.startsWith("learn/") ? HANDBOOK + f.slice(6) : GAME_URL + f;
    assert.ok(bridge[f].includes(`location.replace(${JSON.stringify(want)} + location.search + location.hash)`), f + " -> " + want);
    assert.ok(bridge[f].includes(`<link rel="canonical" href="${want}">`), f + " canonical");
  }
  assert.equal(bridge["robots.txt"], "User-agent: *\nAllow: /\n", "crawlers follow the redirects");
  assert.ok(Object.keys(bridge).every((f) => /\.(html|txt)$/.test(f)), "no script, data or ad file on the bridge");
  assert.ok(OLD_ORIGIN.startsWith("https://mystery."));
});

test("bridge import: a key the new origin lacks is written; a held key is kept unless it is a save the import is ahead of", () => {
  const save = (solved, totalQueries) => JSON.stringify({ solved, totalQueries });
  const have = (o) => (k) => (k in o ? o[k] : null);
  const imp = { "ritz.learn": save([1, 2, 3], 40), "ritz.compete": save([1], 5), "ritz.theme": "night", "ritz.consent": "yes",
    "ritz.exercises": "[]", "evil": "x", "ritz.n": 5 };
  assert.deepEqual(importWrites(imp, have({})), { "ritz.learn": imp["ritz.learn"], "ritz.compete": imp["ritz.compete"], "ritz.theme": "night", "ritz.consent": "yes", "ritz.exercises": "[]" },
    "an empty origin takes every ritz.* string, nothing else");
  assert.deepEqual(importWrites(imp, have({ "ritz.learn": save([1], 99), "ritz.compete": save([1, 2], 0), "ritz.theme": "day", "ritz.consent": "no", "ritz.exercises": "[\"a\"]" })),
    { "ritz.learn": imp["ritz.learn"] }, "more chapters solved wins; theme, consent and exercises already here stay");
  assert.deepEqual(importWrites({ "ritz.learn": save([1, 2], 9) }, have({ "ritz.learn": save([1, 2, 3], 1) })), {}, "fewer chapters: kept");
  assert.deepEqual(importWrites({ "ritz.learn": save([1], 9) }, have({ "ritz.learn": save([1], 3) })), { "ritz.learn": save([1], 9) }, "same chapters, more queries");
  assert.deepEqual(importWrites({ "ritz.learn": save([1], 3) }, have({ "ritz.learn": save([1], 3) })), {}, "a tie keeps what is here");
  assert.deepEqual(importWrites({ "ritz.learn": save([1], 3) }, have({ "ritz.learn": "{broken" })), { "ritz.learn": save([1], 3) }, "an unreadable save here loses");
  assert.deepEqual(importWrites({ "ritz.learn": save([], 0) }, have({ "ritz.learn": "{broken" })), { "ritz.learn": save([], 0) }, "even an empty save beats an unreadable one");
  assert.deepEqual(importWrites({ "ritz.compete": save([1, 2], 0) }, have({ "ritz.compete": save([1], 9) })), { "ritz.compete": save([1, 2], 0) }, "a compete save ahead wins too");
  assert.deepEqual(importWrites({ "ritz.exercises": "[\"a\"]" }, have({ "ritz.exercises": "{broken" })), {}, "only the two saves are compared; any other held key stays");
  assert.deepEqual(importWrites({ "x.ritz.theme": "night" }, have({})), {}, "the ritz. prefix starts the key");
  const b64 = (o) => Buffer.from(JSON.stringify(o)).toString("base64url");
  assert.deepEqual(readImport("#import=" + b64({ "ritz.theme": "night" })), { "ritz.theme": "night" });
  for (const h of ["x#import=" + b64({ "ritz.theme": "night" }), "#import=" + b64({ "ritz.theme": "night" }) + "!", "#import=" + b64(5), "#import=" + b64("ritz")])
    assert.equal(readImport(h), null, h + " is no import");
  for (const h of ["", "#", "#import=", "#import=!!", "#the-cheap-shelf", "#import=" + Buffer.from("[1]").toString("base64url"), "#import=" + Buffer.from("nope").toString("base64url")])
    assert.equal(readImport(h), null, h + " is no import");
  // app.js imports before anything reads storage, then drops the fragment
  const app = fs.readFileSync("site/app.js", "utf8");
  assert.match(app, /async function boot\(\) \{\n  importSaves\(\);/);
  assert.match(app, /history\.replaceState\(null, "", location\.pathname \+ location\.search\)/);
});

test("privacy: the notice lives with the game on alephb.uk and says the game and the handbook share their keys", () => {
  const h = fs.readFileSync("site/privacy.html", "utf8");
  assert.match(h, /<link rel="canonical" href="https:\/\/alephb\.uk\/ritz-affair\/privacy\.html">/);
  assert.match(h, /One answer, kept in <code>ritz\.consent<\/code>, covers\s+the game and the handbook/);
  assert.match(h, /the handbook, the Clerk's Desk and the leaderboard read and write the same day\/night choice/);
});

// The French and Spanish notices (P5, 2026-12-06) are legal text copied from privacy.html: same structure, so a change to the
// English notice fails here until both translations follow.
test("privacy in French and Spanish: self canonical, reciprocal hreflang, the language's chrome, the English notice's shape, and each language's pages link its own notice", () => {
  const url = (l) => `https://alephb.uk/ritz-affair/${l === "en" ? "" : l + "/"}privacy.html`;
  const read = (l) => fs.readFileSync(l === "en" ? "site/privacy.html" : `site/${l}/privacy.html`, "utf8");
  const alternates = [["en", "en"], ["fr", "fr"], ["es", "es"], ["x-default", "en"]].map(([h, l]) => `<link rel="alternate" hreflang="${h}" href="${url(l)}">\n`).join("");
  const count = (h, re) => (h.match(re) || []).length;
  const shape = (h) => ({
    ids: [...h.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1]),
    sections: count(h, /<h2\b/g), lists: count(h, /<ul\b/g), items: count(h, /<li\b/g), paragraphs: count(h, /<p\b/g), links: count(h, /<a\b/g),
    code: [...h.matchAll(/<code>([^<]*)<\/code>/g)].map((m) => m[1]),   // storage keys, event names and fixed categories stay as they are sent
    outside: [...h.matchAll(/<a [^>]*href="((?:https?|mailto):[^"]+)"/g)].map((m) => m[1]).filter((u) => !/alephb\.uk\/(ritz-affair|learn)\//.test(u)),
  });
  const en = read("en"), labels = (h) => [...h.matchAll(/<a href="[^"]+"(?: id="[^"]+")?>([^<]*)<\/a>/g)].map((m) => m[1]);
  assert.ok(en.includes(`<link rel="canonical" href="${url("en")}">\n` + alternates), "English: the alternates after the canonical");
  for (const l of ["fr", "es"]) {
    const h = read(l), at = `site/${l}/privacy.html`;
    assert.ok(h.startsWith(`<!DOCTYPE html>\n<html lang="${l}">`), at + " lang");
    assert.ok(h.includes(`<link rel="canonical" href="${url(l)}">\n` + alternates), at + ": self canonical, then en, fr, es and x-default");
    assert.ok((h.match(/<meta name="description" content="([^"]{50,})">/) || [])[1], at + " description");
    assert.deepEqual(shape(h), shape(en), at + " keeps the English notice's ids, sections, lists, paragraphs, links and code");
    assert.doesNotMatch(h, / |&nbsp;|[‘’“”]/, at + ": plain spaces and straight quotes");
    assert.equal(h, h.normalize("NFC"), at + " is NFC");
    // the language's handbook chrome: its header nav (neither section current), its footer without Statistics, the notice or the desk
    const index = fs.readFileSync(`${LEARN}${l}/index.html`, "utf8"), nav = one(h, /<nav class="landing-nav muted">([\s\S]*?)<\/nav>/, at + " nav");
    assert.deepEqual(navItems(nav), navItems(one(index, /<nav class="learn-nav muted">([\s\S]*?)<\/nav>/, l + " index nav")), at + " nav");
    assert.deepEqual(navCurrent(nav), []);
    assert.deepEqual([...nav.matchAll(/href="([^"]+)"/g)].map((m) => m[1]), ["./", `../learn/${l}/`], at + ": its own game and handbook");
    const foot = labels(one(index, /<footer class="learn-foot muted">([\s\S]*?)<\/footer>/, l + " index footer"));
    assert.equal(foot.length, 6, l + " footer: notice, statistics, desk, AlephB, About, Contact");
    assert.deepEqual(labels(one(h, /<p class="muted landing-foot">([\s\S]*?)<\/p>/, at + " footer")), foot.slice(3), at + " footer: AlephB, About, Contact");
    assert.ok(h.includes('<header class="masthead">\n<a class="home-link" href="https://alephb.uk/">&larr; AlephB</a>\n'), at + ": the back link");
    // every page of the language links its own notice, in the footer and in the consent banner
    const game = fs.readFileSync(`site/${l}/index.html`, "utf8");
    assert.equal(count(game, /href="privacy\.html"/g), 2, l + " game: footer and banner");
    assert.doesNotMatch(game, /href="\.\.\/privacy\.html"/, l + " game: never the English notice");
    for (const f of fs.readdirSync(LEARN + l).filter((f) => f.endsWith(".html"))) {
      const page = fs.readFileSync(`${LEARN}${l}/${f}`, "utf8");
      assert.equal(page.split(`href="../../${l}/privacy.html"`).length - 1, 2, `learn/${l}/${f}: footer and banner`);
      assert.ok(!page.includes('href="../../privacy.html"'), `learn/${l}/${f}: never the English notice`);
    }
  }
  for (const f of ["site/index.html", "site/learn/index.html"]) assert.doesNotMatch(fs.readFileSync(f, "utf8"), /(fr|es)\/privacy\.html/, f + ": English pages keep the English notice");
});

// --- The move to alephb.uk: the import rules, the bridge, publish.mjs's guards and the deploys -----------------------

test("bridge import: an imported compete save never replaces this origin's save of another season", async () => {
  const { importWrites } = await import("./site/state.js");
  const c = (season, solved, q) => JSON.stringify({ mode: "compete", season, solved, totalQueries: q });
  const have = (o) => (k) => (k in o ? o[k] : null);
  assert.deepEqual(importWrites({ "ritz.compete": c("s1", [1, 2, 3], 9) }, have({ "ritz.compete": c("s2", [1], 1) })), {}, "another season: kept");
  assert.deepEqual(importWrites({ "ritz.compete": c("s2", [1, 2], 9) }, have({ "ritz.compete": c("s2", [1], 1) })), { "ritz.compete": c("s2", [1, 2], 9) }, "same season, ahead");
  assert.deepEqual(importWrites({ "ritz.compete": c("s1", [1], 1) }, have({})), { "ritz.compete": c("s1", [1], 1) }, "none here: filled");
});

test("bridge: it carries the keys once, then redirects plainly; list keys merge as a union", async () => {
  const { bridgeTarget, bridgeHtml, MOVED } = await import("./publish.mjs");
  const { importWrites } = await import("./site/state.js");
  const saved = [["ritz.theme", "night"]];
  assert.match(bridgeTarget("", saved), /#import=/);
  assert.equal(bridgeTarget("?a=1", [...saved, [MOVED, "2026-10-31T00:00:00Z"]]), GAME_URL + "?a=1", "moved already: plain");
  const js = bridgeHtml().match(/<script>([\s\S]*?)<\/script>/)[1];
  const store = new Map(saved), went = [];
  const ls = { get length() { return store.size; }, key: (i) => [...store.keys()][i], getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
  for (let i = 0; i < 2; i++) new Function("localStorage", "location", js)(ls, { search: "", replace: (x) => went.push(x) });
  assert.match(went[0], /#import=/);
  assert.equal(went[1], GAME_URL, "the second visit redirects without the keys");
  assert.match(store.get(MOVED), /^\d{4}-\d\d-\d\dT/);
  assert.equal(store.get("ritz.theme"), "night", "the old keys stay as a backup");
  const have = (o) => (k) => (k in o ? o[k] : null);
  assert.deepEqual(importWrites({ "ritz.exercises": '["a","b"]' }, have({ "ritz.exercises": '["c","a"]' })), { "ritz.exercises": '["c","a","b"]' });
  assert.deepEqual(importWrites({ "ritz.exercises": '["a"]' }, have({ "ritz.exercises": '["a"]' })), {}, "nothing new: untouched");
  const h = (n, p) => JSON.stringify(Array.from({ length: n }, (_, i) => p + i));
  assert.equal(JSON.parse(importWrites({ "ritz.exercises.history": h(15, "old") }, have({ "ritz.exercises.history": h(10, "new") }))["ritz.exercises.history"]).length, 20, "a history keeps 20");
});

test("bridge import: taken only from the bridge's origin, and never the desk's board URL", async () => {
  const { bridgeImport } = await import("./site/state.js");
  const { bridgeTarget, bridgeHtml } = await import("./publish.mjs");
  const OLD = OLD_ORIGIN + "/";
  const hash = new URL(bridgeTarget("", [["ritz.theme", "night"], ["ritz.consent", "yes"], ["ritz.admin.board", "https://script.google.com/x/exec"]])).hash;
  assert.deepEqual(bridgeImport(hash, OLD), { "ritz.theme": "night", "ritz.consent": "yes" }, "consent kept, the board dropped");
  for (const ref of ["", "https://evil.example/", "https://alephb.uk/ritz-affair/", "https://mystery.alephb.uk.evil.example/", "not a url"])
    assert.equal(bridgeImport(hash, ref), null, ref || "no referrer");
  assert.equal(bridgeImport("#x", OLD), null);
  assert.doesNotMatch(bridgeHtml(), /referrer/i, "the bridge sets no referrer policy, so location.replace sends its origin");
  assert.match(fs.readFileSync("site/app.js", "utf8"), /bridgeImport\(location\.hash, document\.referrer\)/);
});

// --- Parity: a French or Spanish page is its English source translated, nothing else (plan 2026-12-04-french-spanish) ---
// Compared: element ids (h2 ids among them), scripts and stylesheets with every leading ../ dropped, every data-*
// attribute, the number of code blocks, each block's SQL with comments dropped and string literals blanked (owner,
// 2026-12-04: a language's bakery words, so a pattern like LIKE 'B%' may change), and each result table's row count
// and numbers (text cells are translated).
// Result tables are compared by shape only, rows and columns (integrator, 2026-12-04): rows sort by the translated
// words and an adapted LIKE example returns other products, so the cells differ by design; HandbookResults reruns
// every block of every language against its own bakery, which is the check on the values.
const sqlShape = (inner) => plainSql(inner).replace(/--[^\n]*/g, "").replace(/'(?:[^']|'')*'/g, "''").replace(/"(?:[^"]|"")*"/g, '""').replace(/\s+/g, " ").trim();
const tableShape = (t) => (t.match(/<tr\b/g) || []).length + " rows x " + ((t.match(/<tr\b[\s\S]*?<\/tr>/) || [""])[0].match(/<t[dh]\b/g) || []).length + " columns";
function parityProblems(en, other) {
  const pick = (h) => ({
    ids: [...h.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1]),
    assets: [...h.matchAll(/<script[^>]*\bsrc="([^"]+)"|<link rel="stylesheet" href="([^"]+)"/g)].map((m) => (m[1] || m[2]).replace(/^(\.\.\/)+/, "")),
    data: [...h.matchAll(/\b(data-[\w-]+)="([^"]*)"/g)].filter((m) => m[1] !== "data-lang").map((m) => m[1] + "=" + m[2]),   // the language switch names other languages
    blocks: (h.match(/<pre\b/g) || []).length,
    sql: [...h.matchAll(/<pre[^>]*><code>([\s\S]*?)<\/code><\/pre>/g)].map((m) => sqlShape(m[1])),
    tables: [...h.matchAll(/<table\b[\s\S]*?<\/table>/g)].map((m) => tableShape(m[0])),
  });
  const a = pick(en), b = pick(other);
  return Object.keys(a).filter((k) => JSON.stringify(a[k]) !== JSON.stringify(b[k]));
}

test("parity: every French or Spanish page keeps its English source's ids, assets, data-*, SQL and result shapes", () => {
  const pairs = [];
  for (const l of ["fr", "es"]) {
    for (const f of ["index.html", "privacy.html"]) if (fs.existsSync(`site/${l}/${f}`)) pairs.push([`site/${f}`, `site/${l}/${f}`]);
    if (fs.existsSync(`site/learn/${l}`)) for (const f of fs.readdirSync(`site/learn/${l}`).filter((f) => f.endsWith(".html"))) pairs.push([`site/learn/${f}`, `site/learn/${l}/${f}`]);
  }
  for (const [e, o] of pairs) {
    assert.ok(fs.existsSync(e), o + " has no English source");
    assert.deepEqual(parityProblems(fs.readFileSync(e, "utf8"), fs.readFileSync(o, "utf8")), [], o + " differs from " + e);
  }
  // the check itself, on two small pages: translated text and literals pass, a lost id, script, attribute or row fails
  const en = '<link rel="stylesheet" href="../style.css"><script type="module" src="handbook.js"></script>\n<h2 id="wildcards">Wildcards</h2>\n' +
    '<div class="task" data-ordered="1"><pre><code>SELECT name -- the names\nFROM product WHERE name LIKE \'B%\';</code></pre></div>\n' +
    "<table><tr><th>name</th><th>price</th></tr><tr><td>Bread</td><td>2.5</td></tr></table>";
  const fr = '<link rel="stylesheet" href="../../style.css"><script type="module" src="../handbook.js"></script>\n<h2 id="wildcards">Jokers</h2>\n' +
    '<div class="task" data-ordered="1"><pre><code>SELECT name -- les noms\nFROM product WHERE name LIKE \'P%\';</code></pre></div>\n' +
    "<table><tr><th>name</th><th>price</th></tr><tr><td>Pain</td><td>2.5</td></tr></table>";
  assert.deepEqual(parityProblems(en, fr), []);
  assert.deepEqual(parityProblems(en, fr.replace(' id="wildcards"', "").replace(' data-ordered="1"', "").replace("2.5", "3").replace("SELECT name", "SELECT price")),
    ["ids", "data", "sql"], "a cell's value may differ");
  assert.deepEqual(parityProblems(en, fr.replace("<th>price</th>", "")), ["tables"], "a lost column");
  assert.deepEqual(parityProblems(en.replace("'B%'", '"B%"'), fr.replace("'P%'", '"P%"')), [], "double-quoted literals are blanked too");
  assert.deepEqual(parityProblems(en, fr.replace("../handbook.js", "../tasks.js").replace("</table>", "<tr><td>x</td><td>1</td></tr></table>")), ["assets", "tables"]);
  assert.deepEqual(parityProblems(en, fr.replace("</div>", "<pre><code>SELECT 1;</code></pre></div>")), ["blocks", "sql"]);
});

// The French and Spanish games are public since 2026-12-05 (owner): each page (English too) carries its self canonical
// and og:url, reciprocal hreflang en/fr/es + x-default, og:locale and its alternates, JSON-LD inLanguage and the landing's
// language switcher; FR/ES keep the English page's structure.
const GAME_URL_OF = { en: "https://alephb.uk/ritz-affair/", fr: "https://alephb.uk/ritz-affair/fr/", es: "https://alephb.uk/ritz-affair/es/" };
const GAME_LOCALE = { en: "en_GB", fr: "fr_FR", es: "es_ES" };
function gamePageProblems(en, other, l) {
  const out = [], url = GAME_URL_OF[l], get = (re) => (other.match(re) || [])[1];
  const classes = (h) => [...h.replace(/<nav class="lang-switch".*?<\/nav>/, "").matchAll(/\bclass="([^"]*)"/g)].map((m) => m[1]);   // the switch is checked below: its current item moves
  if (!other.includes(`<html lang="${l}"`)) out.push("lang");
  if (other.includes('name="robots"')) out.push("noindex");
  if (get(/<link rel="canonical" href="([^"]+)">/) !== url || get(/<meta property="og:url" content="([^"]+)">/) !== url) out.push("canonical");
  const alts = [...other.matchAll(/<link rel="alternate" hreflang="([\w-]+)" href="([^"]+)">/g)].map((m) => m[1] + " " + m[2]);
  if (JSON.stringify(alts) !== JSON.stringify([...Object.entries(GAME_URL_OF).map(([c, u]) => c + " " + u), "x-default " + GAME_URL_OF.en])) out.push("hreflang");
  const locs = [...other.matchAll(/<meta property="og:locale(?::alternate)?" content="(\w+)">/g)].map((m) => m[1]);
  if (JSON.stringify(locs) !== JSON.stringify([GAME_LOCALE[l], ...Object.values(GAME_LOCALE).filter((v) => v !== GAME_LOCALE[l])])) out.push("og:locale");
  try { if (JSON.parse(get(/<script type="application\/ld\+json">([^<]+)<\/script>/))["@graph"].some((g) => g.inLanguage !== l)) out.push("inLanguage"); } catch { out.push("inLanguage"); }
  const sw = get(/<nav class="lang-switch"[^>]*>(.*?)<\/nav>/);
  const links = sw ? [...sw.matchAll(/<a href="([^"]+)" hreflang="(\w+)"/g)].map((m) => [m[2], new URL(m[1], url).href]) : [];
  if (!sw || !sw.includes(`<span class="current" lang="${l}" aria-current="page">`) || links.length !== 2 || links.some(([c, u]) => u !== GAME_URL_OF[c])) out.push("switcher");
  if (l !== "en" && JSON.stringify(classes(en)) !== JSON.stringify(classes(other))) out.push("classes");
  return l === "en" ? out : out.concat(parityProblems(en, other));
}

test("game in French and Spanish: public (sitemap, reciprocal hreflang, switcher) and the English page's structure", () => {
  const en = fs.readFileSync("site/index.html", "utf8");
  const sitemap = fs.readFileSync("site/sitemap.xml", "utf8");
  assert.deepEqual(gamePageProblems(en, en, "en"), [], "site/index.html");
  for (const l of ["fr", "es"]) {
    const h = fs.readFileSync(`site/${l}/index.html`, "utf8");
    assert.deepEqual(gamePageProblems(en, h, l), [], `site/${l}/index.html`);
    assert.ok(sitemap.includes(`<loc>${GAME_URL_OF[l]}</loc>`), l + " game in the sitemap");
    if (fs.existsSync(`site/${l}/chapters.json`)) {
      const d = JSON.parse(fs.readFileSync(`site/${l}/chapters.json`, "utf8"));
      assert.equal(d.lang, l);
      assert.ok(d.db ? d.db === "../mystery" && !fs.existsSync(`site/${l}/mystery.sqlite`) : fs.existsSync(`site/${l}/mystery.sqlite`), l + ": its own database or the English one");
    }
    // the check itself, on a broken copy
    const bad = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">').replace('class="landing-band"', 'class="band"')
      .replace(/<link rel="alternate" hreflang="es"[^>]*>\n/, "").replace(/<li><a href="[^"]+" hreflang="en" lang="en" data-lang="en">.*?<\/li>/, "");
    assert.deepEqual(gamePageProblems(en, bad, l), ["noindex", "hreflang", "switcher", "classes"]);
  }
});

test("publish: one resolve-and-relativise rule relinks pages and modules at any depth (language folders)", async () => {
  const os = (await import("node:os")).default;
  const dir = fs.mkdtempSync(path.join(fs.realpathSync(os.tmpdir()), "relink-"));
  try {
    fs.cpSync("site", dir, { recursive: true, filter: (f) => !/\.(sqlite|mp4|webm|jpg|png|webp)$/.test(f) });
    const page = (links) => '<!doctype html>\n<html><head><meta charset="utf-8">\n' + links.map((u) => `<a href="${u}">x</a>`).join("\n") + "\n</head></html>\n";
    fs.mkdirSync(path.join(dir, "fr"), { recursive: true });
    fs.writeFileSync(path.join(dir, "fr/index.html"), page(["../style.css", "../learn/like.html#x", "../learn/", "../i18n.js", "privacy.html?q=1", "../", "./", "#top", "https://alephb.uk/"]));
    fs.writeFileSync(path.join(dir, "fr/privacy.html"), page(["index.html"]));
    fs.mkdirSync(path.join(dir, "learn/fr"), { recursive: true });
    fs.writeFileSync(path.join(dir, "learn/fr/x.html"), page(["../../style.css", "../learn.css", "../../fr/", "../../index.html", "../like.html", "./", "../"]));
    fs.writeFileSync(path.join(dir, "learn/fr/x.js"), 'import { t } from "../../i18n.js";\nimport { a } from "../bakery.js";\nconst f = () => import("../../fr/y.js");\n');
    fs.writeFileSync(path.join(dir, "fr/y.js"), 'import { t } from "../i18n.js";\n');
    const out = publishFiles(dir);
    const has = (f) => Object.hasOwn(out, f) || Object.keys(out).some((k) => k.startsWith(f + "/"));
    for (const f of ["ritz-affair/fr/index.html", "ritz-affair/fr/privacy.html", "learn/fr/x.html", "learn/fr/x.js", "ritz-affair/fr/y.js"]) {
      const t = out[f], d = path.posix.dirname(f);
      const urls = f.endsWith(".js") ? [...t.matchAll(/(?:from\s*|import\s*\(?\s*)"([^"]+)"/g)].map((m) => m[1]) : [...t.matchAll(/\b(?:src|href)="([^"]+)"/g)].map((m) => m[1]);
      assert.ok(urls.length, f);
      for (const u of urls) {
        const p = u.split(/[?#]/)[0];
        if (!p || /^([a-z]+:|\/\/)/i.test(u)) continue;
        const to = path.posix.normalize(d + "/" + p).replace(/\/$/, "");
        assert.ok(has(to), f + " links a missing file: " + u + " -> " + to);
      }
    }
    assert.match(out["ritz-affair/fr/index.html"], /href="\.\.\/\.\.\/learn\/like\.html#x"/);
    assert.match(out["ritz-affair/fr/index.html"], /href="\.\.\/style\.css"/, "a link inside ritz-affair/ stays as written");
    assert.match(out["learn/fr/x.html"], /href="\.\.\/\.\.\/ritz-affair\/style\.css"/);
    assert.match(out["learn/fr/x.html"], /href="\.\.\/\.\.\/ritz-affair\/fr\/"/);
    assert.match(out["learn/fr/x.js"], /from "\.\.\/\.\.\/ritz-affair\/i18n\.js"/);
    assert.match(out["learn/fr/x.js"], /from "\.\.\/bakery\.js"/);
    const bridge = bridgeFiles(dir);
    assert.ok(!Object.keys(bridge).some((f) => /^(learn\/)?fr\//.test(f)), "the bridge has no stub for the language folders");
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

test("publish: publish.mjs runs as a CLI from a path with spaces", async () => {
  const os = (await import("node:os")).default;
  const dir = fs.mkdtempSync(path.join(fs.realpathSync(os.tmpdir()), "pub lish "));
  try {
    fs.mkdirSync(path.join(dir, "site"));
    for (const f of ["publish.mjs", "version_site.mjs", "site/shared.js", "site/state.js"]) fs.copyFileSync(f, path.join(dir, f));
    assert.throws(() => execFileSync("node", [path.join(dir, "publish.mjs")], { stdio: "pipe" }), /usage: node publish\.mjs/, "no arguments: the usage error, so the guard ran");
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});

test("publish: publish.mjs refuses a target that is, holds or sits inside the source site/", async () => {
  const { overlaps } = await import("./publish.mjs");
  for (const t of ["site", "./site/", "site/learn", ".", ".."]) assert.ok(overlaps(t, "site"), t);
  for (const t of ["out", "../alephb-site", "sites"]) assert.ok(!overlaps(t, "site"), t);
  const before = fs.readdirSync("site").length;
  assert.throws(() => execFileSync("node", ["publish.mjs", "abc1234", "."], { stdio: "pipe" }), /overlaps the source/);
  assert.throws(() => execFileSync("node", ["publish.mjs", "bridge", "site/learn"], { stdio: "pipe" }), /overlaps the source/);
  assert.equal(fs.readdirSync("site").length, before, "nothing removed");
});

test("deploy: pages.yml deploys the bridge alone (publish-alephb.yml keeps the season build and the tests)", () => {
  const y = fs.readFileSync(".github/workflows/pages.yml", "utf8");
  assert.match(y, /node publish\.mjs bridge out/);
  assert.doesNotMatch(y, /generate_db|node --test|BRIDGE/);
  const p = fs.readFileSync(".github/workflows/publish-alephb.yml", "utf8");
  assert.match(p, /generate_db\.py --seasons/);
  assert.match(p, /node --test test_site\.mjs test_desk\.mjs test_handbook\.mjs test_backend\.mjs/);
});

test("addresses: alephb.uk, the game and the handbook are defined once, in shared.js", async () => {
  const shared = await import("./site/shared.js");
  const pub = await import("./publish.mjs"), cl = await import("./colour_learn.mjs"), end = await import("./site/endings.js");
  assert.equal(shared.GAME_URL, shared.SITE + "ritz-affair/");
  assert.equal(shared.HANDBOOK, shared.SITE + "learn/");
  assert.equal(end.SHARE_URL, shared.GAME_URL);
  for (const [f, m] of [["publish.mjs", pub], ["colour_learn.mjs", cl]]) {
    for (const k of ["SITE", "GAME", "HOME", "OLD", "GAME_URL", "HANDBOOK", "OLD_ORIGIN"]) assert.ok(!(k in m), f + " re-exports no address (" + k + ")");
    assert.doesNotMatch(fs.readFileSync(f, "utf8"), /import \{[^}]*\bas\b[^}]*\} from "\.\/site\/shared\.js"/, f + " imports the addresses under their own names");
  }
  const lit = /"https:\/\/(mystery\.)?alephb\.uk\/[^"]*"/;
  for (const f of ["publish.mjs", "colour_learn.mjs", "site/endings.js", "site/state.js", "site/app.js"])
    assert.doesNotMatch(fs.readFileSync(f, "utf8"), lit, f + " names no alephb.uk URL literal");
  assert.doesNotMatch(fs.readFileSync("colour_learn.mjs", "utf8"), /move_handbook/);
});

test("language switch: a flag dropdown on every page held in three languages (game, handbook, privacy), never on the desk or the board", () => {
  const sw = (h) => (h.match(/<nav class="lang-switch"[^>]*>(.*?)<\/nav>/) || [])[1];
  const resolve = (file, href) => path.normalize(path.join(path.dirname(file), href.endsWith("/") ? href + "index.html" : href));
  const NAMES = { en: "English", fr: "Fran&ccedil;ais", es: "Espa&ntilde;ol" };
  const pages = ["site/index.html", "site/privacy.html", ...fs.readdirSync("site/learn").filter((f) => f.endsWith(".html")).map((f) => "site/learn/" + f)];
  for (const en of pages) {
    const files = { en, fr: en.replace(/^site\/(learn\/)?/, "site/$1fr/"), es: en.replace(/^site\/(learn\/)?/, "site/$1es/") };
    for (const [l, f] of Object.entries(files)) {
      const html = fs.readFileSync(f, "utf8"), s = sw(html);
      assert.ok(s, f + ": a language switch");
      assert.equal((html.match(/class="lang-switch"/g) || []).length, 1, f + ": one switch");
      const flags = [...s.matchAll(/<img class="flag" src="([^"]+)" alt="" width="24" height="16">/g)].map((m) => resolve(f, m[1]));
      assert.deepEqual(flags, [l, "en", "fr", "es"].map((c) => `site/flags/${c}.png`), f + ": the flags, the current one on the button");
      for (const p of flags) assert.ok(fs.existsSync(p), p);
      assert.match(s, new RegExp(`^<details><summary aria-label="${NAMES[l]}" title="[^"]+"><img [^>]+><span class="lang-code" lang="${l}">${l.toUpperCase()}</span></summary><ul>`), f + ": the button");
      assert.match(s, new RegExp(`<li><span class="current" lang="${l}" aria-current="page"><img [^>]+>${NAMES[l]}</span></li>`), f);
      const links = [...s.matchAll(/<li><a href="([^"]+)" hreflang="(\w+)" lang="\2" data-lang="\2"><img [^>]+>([^<]+)<\/a><\/li>/g)];
      assert.deepEqual(links.map((m) => m[2]), ["en", "fr", "es"].filter((c) => c !== l), f + ": the two other languages, in order");
      for (const [, href, c, name] of links) {
        assert.equal(name, NAMES[c]);
        assert.equal(resolve(f, href), files[c], f + " -> " + c);
      }
      assert.equal(/data-keep-query/.test(html), /index\.html$/.test(f) && !f.includes("/learn/"), f + ": only the game keeps the query and hash");
    }
  }
  for (const f of ["admin", "monitor", "monitor-game", "monitor-handbook", "explore", "inbox", "leaderboard"])
    assert.doesNotMatch(fs.readFileSync(`site/${f}.html`, "utf8"), /lang-switch|data-lang=/, f + ".html: no switch (English only)");
  const css = fs.readFileSync("site/style.css", "utf8");
  assert.match(css, /:root\[data-season\] \.lang-switch[^{]*\{ display: none !important; \}/, "hidden with a season link");
  for (const l of ["", "fr/", "es/"]) assert.match(fs.readFileSync(`site/${l}index.html`, "utf8"), /if \(\/\[\?&\]season=\/\.test\(location\.search\)\) document\.documentElement\.dataset\.season = ""/, l + "index.html marks a season link before the first paint");
  assert.equal(keepQuery("https://alephb.uk/ritz-affair/fr/", "?chapter=3", "#x"), "https://alephb.uk/ritz-affair/fr/?chapter=3#x");
  assert.equal(keepQuery("https://alephb.uk/ritz-affair/?a=1#b", "", ""), "https://alephb.uk/ritz-affair/");
});
