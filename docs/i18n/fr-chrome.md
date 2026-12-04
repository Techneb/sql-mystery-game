# French handbook: chrome strings and guessed titles (first half, 2026-12-04)

Written by the translator of index, database, schema, select-where, order-by-limit, like, nulls, group-by-having,
joins and dates-times, so the two French halves can be unified. Paths are as written in `site/learn/fr/`.

## Chrome (identical on the ten pages)

| Where | English | French used |
|---|---|---|
| `og:site_name` | The Ritz Affair | L'Affaire du Ritz |
| `og:image:alt` | A calling card signed A. L., lying on a white damask pillow with gold tassels | Une carte de visite signée A. L., posée sur un oreiller de damas blanc à glands dorés |
| JSON-LD | `"inLanguage":"en"` | `"inLanguage":"fr"`; `name` is the page's `<h1>`, `description` the meta description |
| `#btn-feedback` title and aria-label | Send feedback | Donner votre avis |
| `#btn-feedback` text | Feedback | Votre avis |
| `#btn-theme` title, aria-label and text | Night edition | Édition de nuit |
| `.mast-title` | LE PETIT JOURNAL | LE PETIT JOURNAL |
| `.mast-sub` | THE CLERK'S HANDBOOK | LE MANUEL DU GREFFIER |
| nav, game link (`href="../../"`) | The Ritz Affair, title "The game" | L'Affaire du Ritz, title "Le jeu" |
| nav, current span | The Clerk's Handbook, title "Training content: SQL lessons and exercises" | Le Manuel du greffier, title "Pour apprendre : leçons et exercices de SQL" |
| footer (`../../privacy.html`) | Privacy notice | Confidentialité |
| footer `#btn-stats` | Statistics | Statistiques |
| footer (`../../admin.html`) | The Clerk's Desk (teachers) | Le Greffe (enseignants) |
| footer | AlephB / About / Contact | AlephB / À propos / Contact |
| `#consent` aria-label | Usage statistics | Statistiques d'utilisation |
| `#consent` question | Help improve the course: allow anonymous usage statistics? | Aidez à améliorer le cours : acceptez-vous des statistiques d'utilisation anonymes ? |
| `#consent` buttons and link | Yes / No / Privacy notice | Oui / Non / Confidentialité |

Paths: `../X` became `../../X` (style.css, favicon.svg, the game `../../`, privacy.html, admin.html); files beside the
English pages became `../X` (learn.css, theme.js, handbook.js, handbook-book.webp); links between handbook pages stay
`page.html`, the index `./`. The game link points at the English game (`../../`), since `site/fr/` does not exist yet.

## Recurring page wording

| English | French used |
|---|---|
| Game: chapter I / chapters X and XI | Jeu : chapitre I / Jeu : chapitres X et XI |
| Your turn. ... Expected: 6 rows. | À vous. ... Attendu : 6 lignes. (Attendu : 1 ligne.) |
| Solution (summary) | Solution |
| Common mistakes | Erreurs fréquentes |
| Try it: ..., on the exercises page. | Essayez : ..., sur la page d'exercices. |
| In the game: Chapter I, *title*, practises ... | Dans le jeu : le chapitre I, *titre*, fait pratiquer ... |
| Grammar: double quotes (h2) | Grammaire : guillemets doubles (the fr.js section label, lower-cased as in English) |
| Grammar: grouped or aggregated | Grammaire : regroupé ou agrégé |
| A query with a red edge is one the game's terminal refuses: the answer under it is the terminal's own, and the query after it is the correct version. | Une requête bordée de rouge est une requête que le terminal du jeu refuse : la réponse placée dessous est celle du terminal, et la requête qui suit est la version correcte. |
| Instead of / Write (table heads) | Au lieu de / Écrivez |
| the bakery database page | la page de la base de la boulangerie |
| aggregate (function) / an aggregate (the figure) | fonction d'agrégation / agrégat |
| tie, tied | à égalité |
| walk-ins (customers with no referrer) / referred / referrer | clients venus d'eux-mêmes / parrainé / parrain |
| stamp (date and time) / half-open range | horodatage / intervalle semi-ouvert |
| YYYY-MM-DD, YYYYMMDD | AAAA-MM-JJ, AAAAMMJJ |

## Page titles (`<h1>`) of the ten pages

index: Le Manuel du greffier. database: La base de la boulangerie. schema: Tables, clés et schéma. select-where:
SELECT et WHERE. order-by-limit: ORDER BY et LIMIT. like: LIKE et les motifs de texte. dates-times: Dates et heures
enregistrées en texte ou en nombres. group-by-having: GROUP BY, fonctions d'agrégation et HAVING. joins: JOIN, LEFT
JOIN et auto-jointures. nulls: NULL et les valeurs manquantes.

## Titles guessed for the other half's pages

Index cards and links in prose (the generated table of contents takes each page's real `<h1>`):

| Page | English | French guessed | Used on |
|---|---|---|---|
| exercises.html | SQL exercises with solutions | Exercices SQL avec solutions | index card |
| grammar.html | The Grammar of SQL | La grammaire de SQL | index lede and card |
| glossary.html | SQL glossary | Glossaire SQL | index card |
| postgresql-vs-sqlite.html | PostgreSQL vs SQLite | PostgreSQL et SQLite | index card |
| grammar.html#order-of-execution | Order of execution | Ordre d'exécution | select-where, order-by-limit, group-by-having |
| subqueries.html | Subqueries | Sous-requêtes | nulls |
| ctes.html | CTEs | CTE | joins |
| case-when.html | CASE | CASE | dates-times |

Sections of my own pages that the other half may link: order-by-limit.html#keeping-the-first-rows-limit "Garder les
premières lignes : LIMIT"; group-by-having.html#aggregate-functions "Fonctions d'agrégation";
select-where.html#types "Types"; dates-times.html#taking-apart "Découper une date"; joins.html#left-join "LEFT JOIN".

Index, Where to start: S'échauffer / Lire / S'entraîner / Jouer; headings "Par où commencer", "Leçons",
"Exercices et références".

Exercise names in the "Essayez" lines:

| Slug | English | French guessed | Used on |
|---|---|---|---|
| the-cheap-shelf | The cheap shelf | Le rayon des petits prix | select-where, order-by-limit |
| every-croissant | Every croissant | Tous les croissants | like |
| untidy-emails | Untidy emails | E-mails en désordre | like, nulls |
| back-again | Back again | De retour | nulls |
| money-back | Money back | Argent rendu | nulls |
| the-counter-by-category | The counter by category | Le comptoir par catégorie | group-by-having |
| orders-by-town | Orders by town | Commandes par ville | group-by-having, joins |
| takings-per-day | Takings per day | Recettes par jour | group-by-having, joins, dates-times |
| busy-hours | Busy hours | Heures de pointe | group-by-having, dates-times |
| referred-from-afar | Referred from afar | Parrainés de loin | joins |
| the-price-rise | The price rise | La hausse des prix | joins |
| the-staff-room | The staff room | La salle du personnel | joins |
| early-customers | Early customers | Clients matinaux | dates-times |

Chapter titles in the "Dans le jeu" lines are those of `docs/i18n/terms.md` section 3.
