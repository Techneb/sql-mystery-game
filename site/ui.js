// site/ui.js -- small page widgets shared by the game and the handbook's exercises page: escaping, button-like
// elements, the icon buttons, the callout tour, the stories' markup. Side-effect free at import.
import { t, lang } from "./i18n.js";

// A shared asset (portraits/, icons/, blue-star.jpg, schema.svg, the house ad...) from the game root: a French or
// Spanish page sits one folder down (site/fr/, site/es/).
export const asset = p => (lang() === "en" ? "" : "../") + p;

// HTML text of a value; null reads NULL (a result cell), so a missing value is never an empty cell.
export const esc = s => String(s === null || s === undefined ? "NULL" : s).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

// Click or keyboard (Enter, Space) on an element that is not a <button>.
export function btnLike(el, fn) {
  el.tabIndex = 0; el.setAttribute("role", "button");
  el.onclick = fn;
  el.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fn(e); } };
}

// Icon buttons: a 16 px glyph stroked in currentColor (admin.js draws its own in the same style).
export const ICON_ATTRS = 'width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"';
// The Day/Night button: a sun offers the day edition, a crescent moon the night edition (icon-only under 900px).
export function themeButtonHtml(mood) {
  const svg = mood === "night"
    ? `<svg class="icon sun" ${ICON_ATTRS}><circle cx="8" cy="8" r="3"/><path d="M8 1.5V3M8 13V14.5M1.5 8H3M13 8H14.5M3.4 3.4L4.5 4.5M11.5 11.5L12.6 12.6M3.4 12.6L4.5 11.5M11.5 4.5L12.6 3.4"/></svg>`
    : `<svg class="icon moon" ${ICON_ATTRS}><path d="M14 8.53A6 6 0 1 1 7.47 2A4.67 4.67 0 0 0 14 8.53Z"/></svg>`;
  return `${svg}<span class="btn-text">${mood === "night" ? t("Day edition") : t("Night edition")}</span>`;
}
// The Send feedback button beside the Day/Night button on every page that has it (static HTML, a test checks): an
// envelope. feedback.js wireFeedback opens its form.
export const feedbackButtonHtml = `<button id="btn-feedback" class="quiet feedback-corner" title="Send feedback" aria-label="Send feedback">`
  + `<svg class="icon mail" ${ICON_ATTRS}><rect x="1.5" y="3.5" width="13" height="9" rx="1.5"/><path d="M2 4.5L8 9L14 4.5"/></svg><span class="btn-text">Feedback</span></button>`;
// The schema's Enlarge/Close button is icon-only: two arrows out to the corners, or an X once enlarged.
export function erdButtonHtml(large) {
  return large
    ? { label: t("Close the schema"), html: `<svg class="icon close" ${ICON_ATTRS}><path d="M3.5 3.5L12.5 12.5M12.5 3.5L3.5 12.5"/></svg>` }
    : { label: t("Enlarge the schema"), html: `<svg class="icon enlarge" ${ICON_ATTRS}><path d="M9.5 2.5H13.5V6.5M13.5 2.5L9 7M6.5 13.5H2.5V9.5M2.5 13.5L7 9"/></svg>` };
}
// An icon button's content and its name (title, aria-label): named when the phone shows the icon alone.
export function setIconButton(btn, { html, label }) {
  btn.innerHTML = html; btn.title = label; btn.setAttribute("aria-label", label);
}

// The callout's left edge under a target rect, kept inside a viewport of width vw.
export const calloutLeft = (rect, w, vw) => Math.max(8, Math.min(rect.left, vw - w - 8));
// Phones (style.css's 900 px breakpoint): bring what changed into view, but only when it is off screen (pure part
// tested); never on desktop, smooth unless reduced motion is asked for.
export const NARROW = "(max-width: 900px)";
// a phone: narrow, or a touch screen of any width (the 16 px SQL boxes in style.css use the same query)
export const PHONE = NARROW + ", (pointer: coarse)";
export const offScreen = (rect, h) => rect.top < 0 || rect.bottom > h;
export function revealOnPhone(el) {
  if (!el || !matchMedia(NARROW).matches) return;
  if (!offScreen(el.getBoundingClientRect(), window.visualViewport ? visualViewport.height : innerHeight)) return;
  el.scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}

// Callouts in turn under each step's target ([selector, text]); done("done") after Got it, done("skip") on Skip or
// Escape; the texts are English keys, translated here. The game's chapter I tour (onboarding.js CALLOUTS) and the exercises page's (learn/exercises.js).
export function showCallouts(steps, done) {
  let i = 0;
  const el = document.createElement("div");
  el.className = "callout"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", t("A quick tour"));
  document.body.appendChild(el);
  const place = () => {
    const t = document.querySelector(steps[i][0]); if (!t) return;
    const r = t.getBoundingClientRect();
    el.style.left = calloutLeft(r, el.offsetWidth, document.documentElement.clientWidth) + scrollX + "px";
    el.style.top = Math.min(r.bottom, r.top + 200) + scrollY + 8 + "px";   // under the target, or inside a tall one
  };
  const end = how => { el.remove(); removeEventListener("resize", place); done(how); };
  const step = () => {
    const last = i === steps.length - 1, act = last && steps[i][2];   // a last step's third element: its button, ending with "run"
    el.innerHTML = "<p>" + esc(t(steps[i][1])) + '</p><div class="row"><span class="muted">' + t("{i} of {n}", { i: i + 1, n: steps.length }) + "</span>" +
      (last && !act ? "" : '<button class="quiet callout-skip">' + t("Skip") + '</button>') + '<button class="callout-next">' + esc(act ? t(act) : (last ? t("Got it") : t("Next"))) + "</button></div>";
    el.querySelector(".callout-skip")?.addEventListener("click", () => end("skip"));
    el.querySelector(".callout-next").onclick = () => { if (last) end(act ? "run" : "done"); else { i++; step(); } };
    document.querySelector(steps[i][0])?.scrollIntoView({ block: "center", behavior: "smooth" });
    place(); setTimeout(place, 500);   // again once the smooth scroll has settled
    el.querySelector(".callout-next").focus({ preventScroll: true });
  };
  addEventListener("resize", place);
  el.addEventListener("keydown", e => { if (e.key === "Escape") end("skip"); });
  step();
}

// The game's full-window panels that are not <dialog>s (R5-7): Suspects, Badges and the enlarged schema close on
// Escape, take the focus to their Close (given back to the opener after) and keep Tab inside; and while the landing
// card covers the game, the game under it is inert, out of the Tab order (R5-8). Called once by app.js boot.
const FOCUSABLE = 'a[href], button:not([disabled]), input, textarea, select, summary, [tabindex]:not([tabindex="-1"])';
export function overlayPanels(doc) {
  const $ = id => doc.getElementById(id);
  const panel = id => ({ open: () => !$(id).hidden, boxes: () => [$(id)], close: () => $(id).querySelector(".suspects-close"), button: () => $("btn-" + id) });
  return [panel("suspects"), panel("badges"),
    { open: () => $("erd").classList.contains("large"), boxes: () => [$("btn-erd"), $("erd")], close: () => $("btn-erd"), button: () => $("btn-erd") }];
}
// Where Tab goes inside an open panel: null when the browser's own move stays inside (i = the focused item's index, -1 outside)
export const trapTarget = (i, n, back) => !n ? null : back ? (i <= 0 ? n - 1 : null) : (i < 0 || i === n - 1 ? 0 : null);
export function wireOverlays(doc = document) {
  const panels = overlayPanels(doc), current = () => panels.find(p => p.open()) || null;
  let shown = null, opener = null;
  const sync = () => {
    const landing = doc.getElementById("landing"), cover = !!landing && !landing.hidden;
    for (const el of doc.querySelectorAll("header.masthead, main.columns")) el.inert = cover;
    const p = current();
    if (p === shown) return;
    if (p) { if (!shown) opener = doc.activeElement && doc.activeElement !== doc.body ? doc.activeElement : p.button(); p.close()?.focus(); }
    else if (opener?.isConnected) opener.focus();
    shown = p;
  };
  const watch = new MutationObserver(sync);
  for (const id of ["landing", "suspects", "badges", "erd"]) {
    const el = doc.getElementById(id);
    if (el) watch.observe(el, { attributes: true, attributeFilter: ["hidden", "class"] });
  }
  doc.addEventListener("keydown", e => {
    const p = current();
    if (!p || doc.querySelector("dialog[open]")) return;   // a native dialog over it handles its own keys
    if (e.key === "Escape") { e.preventDefault(); p.close()?.click(); return; }
    if (e.key !== "Tab") return;
    const items = p.boxes().flatMap(b => [...(b.matches(FOCUSABLE) ? [b] : []), ...b.querySelectorAll(FOCUSABLE)]).filter(x => x.getClientRects().length);
    const to = trapTarget(items.indexOf(doc.activeElement), items.length, e.shiftKey);
    if (to !== null) { e.preventDefault(); items[to].focus(); }
  });
  sync();
}

// The language dropdown (.lang-switch, a native <details>): a click on a language remembers it (ritz.lang); on a game
// page ([data-keep-query]) the link carries the page's query and hash along. Escape or a click outside closes the
// menu. Called by app.js and learn/handbook.js.
export const LANG_KEY = "ritz.lang";
export const keepQuery = (href, search, hash) => href.split(/[?#]/)[0] + search + hash;
export function wireLangSwitch(doc = document) {
  const menu = () => doc.querySelector(".lang-switch details[open]");
  doc.addEventListener("click", e => {
    const m = menu();
    if (m && !m.contains(e.target)) m.open = false;
    const a = e.target.closest?.("a[data-lang]");
    if (!a) return;
    try { localStorage.setItem(LANG_KEY, a.dataset.lang); } catch {}
    if (a.closest("[data-keep-query]")) a.href = keepQuery(a.href, location.search, location.hash);
  });
  doc.addEventListener("keydown", e => {
    const m = menu();
    if (e.key !== "Escape" || !m) return;
    m.open = false;
    m.querySelector("summary").focus();
  });
}

// Stories and endings carry **bold** and *italic* (plot.py); escaped first, so nothing else becomes markup.
export function richText(s) {
  const inline = t => esc(t).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\*(.+?)\*/g, "<i>$1</i>");
  const blocks = String(s).split(/\n\s*\n/).map(b => b.trim()).filter(Boolean);
  const html = blocks.map(block => {
    const lines = block.split("\n").map(l => l.trim());
    if (!lines.every(l => l.startsWith("|"))) return blocks.length > 1 ? "<p>" + inline(lines.join(" ")) + "</p>" : inline(lines.join(" "));
    // a table: lines of | cells |, the first one the header
    const [head, ...rows] = lines.map(l => l.replace(/^\||\|$/g, "").split("|").map(c => inline(c.trim())));
    return "<table><thead><tr>" + head.map(c => "<th>" + c + "</th>").join("") + "</tr></thead><tbody>" +
      rows.map(r => "<tr>" + r.map(c => "<td>" + c + "</td>").join("") + "</tr>").join("") + "</tbody></table>";
  });
  return html.join("");
}
