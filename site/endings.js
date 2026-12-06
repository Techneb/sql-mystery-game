// site/endings.js -- the ends of the two parts (learn mode): the extra editions with their films, the Part II ending,
// the certificate, the share line. Each takes the state and data it shows plus hooks into the game
// ({ save, chapter, reset }) instead of reading the game's globals. Side-effect free at import.
import { BADGES, rank } from "./badges.js";
import { part1Done, partStats } from "./state.js";
import { portraitSrc } from "./suspects.js";
import { esc, richText, ICON_ATTRS, asset } from "./ui.js";
import { t, lang } from "./i18n.js";
import { useFeature } from "./stats.js";
import { GAME_URL } from "./shared.js";

const $ = id => document.getElementById(id);

// A closing film (site/video/<name>.*) waits on its poster: browsers only allow sound after a click, so the student
// starts it with Play; then the browser's own controls (play/pause, timeline, sound, full screen) take over.
// dir: chapters.json's films_dir ("video/" in English; a language without its own films reads "../video/"). A
// French or Spanish film is MP4 only (owner, 2026-12-04), so the webm source is English's alone.
function filmHtml(name, dir = "video/") {
  return '<div class="film-wrap"><video class="film" playsinline preload="metadata" poster="' + dir + name + '.jpg">' +
    (lang() === "en" || dir !== "video/" ? '<source src="' + dir + name + '.webm" type="video/webm">' : "") + '<source src="' + dir + name + '.mp4" type="video/mp4"></video>' +
    '<button class="film-play">&#9654; ' + t("Play") + '</button></div>';
}
function wireFilm(root, part, chapter) {
  const film = root.querySelector(".film"), btn = root.querySelector(".film-play");
  btn.onclick = () => { btn.hidden = true; film.controls = true; film.currentTime = 0; film.play(); useFeature("film_play", { chapter: chapter(), part }, "film_play" + part); };
  film.addEventListener("ended", () => useFeature("film_end", { chapter: chapter(), part }, "film_end" + part));
  return film;
}

// A closing film again, from its badge in the Badges panel (replayPart): #replay, a native <dialog> (Escape; focus
// back to the badge's button), the film paused on close.
export function replayFilm(part, data, chapter, opener) {
  const d = $("replay"), label = t(part === 1 ? "Watch the Part I film again" : "Watch the Part II film again");
  d.setAttribute("aria-label", label);
  d.innerHTML = filmHtml("part" + part, data.films_dir) + '<form method="dialog"><button value="">' + t("Close") + "</button></form>";
  const film = wireFilm(d, part, chapter);
  d.onclose = () => { film.pause(); opener?.focus(); };   // Safari does not focus a clicked button: hand focus back by hand
  d.showModal();
}

// Chapter VIII solved (learn mode): a one-off extra edition, the capture, the badge and rank; Continue then opens
// the Part II pop-up with the new objective.
// Shown once (state.extraSeen), on the solve or, if the page was closed first, on the next visit.
export function showExtra(state, data, { save, chapter }) {
  const el = $("extra"), p1 = partStats(state, 1, 8);
  const badge = BADGES.find(([name]) => name === "Gare du Nord");
  el.innerHTML = '<div class="extra-card">' +
    '<div class="mast-title">LE PETIT JOURNAL</div><div class="mast-sub">' + t("EXTRA EDITION &mdash; PARIS &mdash; 20 MAY 1912") + '</div>' +
    filmHtml("part1", data.films_dir) +
    "<h1>" + t("LUPIN TAKEN AT THE GARE DU NORD") + "</h1>" +
    '<img class="portrait" src="' + portraitSrc("Rupert Blakeney") + '" alt="">' + '<div class="story">' + richText(data.endings.part1) + "</div>" +
    '<div class="extra-badge"><div class="label">' + t("BADGE") + '</div><b>' + esc(t(badge[0])) + "</b> " + esc(t(badge[1])) +
    '<div class="muted">' + t("Part I in {n} queries. Rank: {rank}", { n: p1.queries, rank: esc(t(rank(p1.queries))) }) + "</div></div>" +
    '<button id="btn-extra">' + t("Continue") + '</button></div>';
  el.hidden = false; el.scrollTop = 0;   // #extra is shared: Part II opened where Part I was left, past its film (R5-3)
  const film = wireFilm(el, 1, chapter);
  // Continue closes the edition and announces Part II in a modal (#part2, a native <dialog>: Escape closes it too).
  $("btn-extra").onclick = () => { film.pause(); el.hidden = true; state.extraSeen = true; save(); $("part2").showModal(); };
}

// The Blue Star is never recovered: Lupin's telegram from London comes with a photograph of it, re-set as a ring.
export const part2Ending = data => '<img class="portrait" src="' + portraitSrc("Comtesse de Cagliostro") + '" alt="">' + richText(data.endings.part2) +
  '<figure class="ending-photo"><img src="' + asset("blue-star.jpg") + '" alt="' + t("The Blue Star, re-set as a ring, on dark velvet by a window over London") + '">' +
  "<figcaption>" + t("Enclosed with the telegram, a photograph. No message. The jeweller has been busy.") + "</figcaption></figure>";

// Chapter XII solved (learn mode): the Part II extra edition, Part I's in the night palette: the film, the arrest,
// the Ganimard badge, then an invitation to replay while badges are missing (reset: New investigation's question).
// Shown once (state.extraSeen2), on the solve or, if the page was closed first, on the next visit.
export function showExtra2(state, data, { save, chapter, reset }) {
  const el = $("extra"), p2 = partStats(state, 9, 12);
  const badge = BADGES.find(([name]) => name === "Ganimard");
  const got = BADGES.filter(([name]) => state.badges.includes(name)).length, left = BADGES.length - got;
  el.innerHTML = '<div class="extra-card">' +
    '<div class="mast-title">LE PETIT JOURNAL</div><div class="mast-sub">' + t("EXTRA EDITION &mdash; PARIS &mdash; JUNE 1912") + '</div>' +
    filmHtml("part2", data.films_dir) +
    "<h1>" + t("THE COMTESSE ARRESTED AT THE RITZ") + "</h1>" +
    '<div class="story">' + part2Ending(data) + "</div>" +
    '<div class="extra-badge"><div class="label">' + t("BADGE") + '</div><b>' + esc(t(badge[0])) + "</b> " + esc(t(badge[1])) +
    '<div class="muted">' + t("Part II in {n} queries.", { n: p2.queries }) + "</div></div>" +
    '<div class="extra-badge"><div class="label">' + t("BADGES") + '</div>' + (left
      ? t(left > 1 ? "You found {got} of {all} badges. {left} are still hidden in the archives: start a new investigation to hunt for the rest."
        : "You found {got} of {all} badges. {left} is still hidden in the archives: start a new investigation to hunt for the rest.", { got, all: BADGES.length, left })
      : t("You found all {all} badges. Ganimard has nothing left to teach you.", { all: BADGES.length })) + "</div>" +
    shareHtml(shareText(t(rank(partStats(state, 1, 8).queries)), partStats(state, 1, 12).queries)) +
    (left ? '<button id="btn-replay">' + t("New investigation") + '</button> ' : "") + '<button id="btn-extra2">' + t("Close") + '</button></div>';
  el.hidden = false; el.scrollTop = 0;   // #extra is shared: Part II opened where Part I was left, past its film (R5-3)
  const film = wireFilm(el, 2, chapter);
  wireShare(el, chapter);
  const close = () => { film.pause(); el.hidden = true; state.extraSeen2 = true; save(); };
  $("btn-extra2").onclick = close;
  if (left) $("btn-replay").onclick = () => { close(); reset(); };   // the same question, then the reset
}

// The printed certificate (#certificate, Print).
export function certificateHtml(state) {
  const p1 = partStats(state, 1, 8), p2 = partStats(state, 9, 12);
  const r1 = part1Done(state) ? t(rank(p1.queries)) : "";
  return '<div class="mast-title">LE PETIT JOURNAL</div><div class="mast-sub">PARIS &mdash; ' + new Date().toLocaleDateString(lang() === "en" ? "en-GB" : lang()) + "</div>" +
    "<h1>" + t(state.solved.includes(12) ? "CASE CLOSED, TWICE" : "CASE CLOSED") + "</h1>" +
    "<p>" + t("The Prefecture of Police certifies that <b>{names}</b> unmasked Arsene Lupin in {chapters} chapters, {queries} queries, and is hereby ranked <b>{rank}</b>.",
      { names: esc(state.names || t("the clerk")), chapters: state.solved.filter(n => n <= 8).length, queries: p1.queries, rank: esc(r1) }) +
    (state.part2 ? t(" Part II: {chapters} of 4 chapters, {queries} queries.", { chapters: state.solved.filter(n => n > 8).length, queries: p2.queries }) + "</p>" : "</p>") +
    '<p class="label">' + t("BADGES") + '</p><ul class="badges">' + state.badges.map(b => "<li>" + esc(t(b)) + "</li>").join("") + "</ul>" +
    (state.notes ? '<p class="label">' + t("NOTES") + '</p><pre>' + esc(state.notes) + "</pre>" : "") +
    '<p class="muted">' + t("Ganimard's signature is illegible, as always.") + "</p>";
}

// --- Share, at the end of the game only (owner, 2026-10-25): never a clue or an answer, only the rank and the count.
// The rank is Part I's (RANKS are tuned on it, as on the certificate); the count is the whole game's.
export const SHARE_URL = GAME_URL;
export const shareText = (rankName, queries) => t("I solved The Ritz Affair, a free SQL detective game, as {rank} in {queries} queries.", { rank: rankName, queries });
export function shareLinks(text, url = SHARE_URL) {
  return { x: "https://x.com/intent/post?text=" + encodeURIComponent(text) + "&url=" + encodeURIComponent(url),
           linkedin: "https://www.linkedin.com/sharing/share-offsite/?url=" + encodeURIComponent(url) };
}
// Logos from Simple Icons (CC0); X in the ink colour, LinkedIn in its own blue. Copy and the device's Share keep the
// game's stroked 16 px icons with their words.
const LOGO = 'width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"';
const X_LOGO = `<svg class="logo" ${LOGO} fill="currentColor"><path d="M18.24 2.25h3.31l-7.23 8.26 8.5 11.24h-6.65l-5.21-6.82-5.97 6.82H1.68l7.73-8.84L1.25 2.25h6.83l4.71 6.23zm-1.16 17.52h1.83L7.08 4.13H5.12z"/></svg>`;
const LINKEDIN_LOGO = `<svg class="logo" ${LOGO} fill="#0A66C2"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.83 3.37-1.83 3.6 0 4.27 2.37 4.27 5.46v6.26zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>`;
const LINK_ICON = `<svg class="icon" ${ICON_ATTRS}><path d="M6.5 9.5a3 3 0 0 0 4.2 0l2.3-2.3a3 3 0 0 0-4.2-4.2l-.8.8M9.5 6.5a3 3 0 0 0-4.2 0L3 8.8a3 3 0 0 0 4.2 4.2l.8-.8"/></svg>`;
const SHARE_ICON = `<svg class="icon" ${ICON_ATTRS}><path d="M8 10V2M5 5l3-3 3 3M3 9v4h10V9"/></svg>`;
export function shareHtml(text) {
  const l = shareLinks(text);
  const onX = t("Share on X"), onIn = t("Share on LinkedIn");
  return '<div class="extra-badge share"><div class="label">' + t("SHARE") + '</div><p class="share-text">' + esc(text) + "</p>" +
    '<div class="share-row"><button class="quiet" data-net="native" hidden>' + SHARE_ICON + " " + t("Share") + "</button>" +
    '<a class="btn quiet logo-btn" data-net="x" href="' + l.x.replace(/&/g, "&amp;") + '" target="_blank" rel="noopener" title="' + onX + '" aria-label="' + onX + '">' + X_LOGO + "</a>" +
    '<a class="btn quiet logo-btn" data-net="linkedin" href="' + l.linkedin + '" target="_blank" rel="noopener" title="' + onIn + '" aria-label="' + onIn + '">' + LINKEDIN_LOGO + "</a>" +
    '<button class="quiet" data-net="copy">' + LINK_ICON + " " + t("Copy link") + '</button> <span class="muted share-done" aria-live="polite"></span></div></div>';
}
function wireShare(root, chapter) {
  const box = root.querySelector(".share"); if (!box) return;
  const text = box.querySelector(".share-text").textContent, done = box.querySelector(".share-done");
  if (navigator.share) box.querySelector('[data-net="native"]').hidden = false;
  box.querySelectorAll("[data-net]").forEach(b => b.addEventListener("click", () => {
    const net = b.dataset.net;
    useFeature("share", { chapter: chapter(), network: net }, "share_" + net);
    if (net === "native") navigator.share({ title: "The Ritz Affair", text, url: SHARE_URL }).catch(() => {});
    if (net === "copy") (navigator.clipboard ? navigator.clipboard.writeText(SHARE_URL) : Promise.reject())
      .then(() => { done.textContent = t("Link copied."); }, () => { done.textContent = SHARE_URL; });
  }));
}
