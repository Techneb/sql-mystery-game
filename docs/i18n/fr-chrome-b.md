# French handbook: chrome strings and titles (second half, 2026-12-04)

Written by the translator of case-when, ctes, subqueries, set-operations, window-functions, exercises, grammar,
glossary and postgresql-vs-sqlite. Companion of `fr-chrome.md` (first half), whose strings these nine pages use.

## Chrome

Identical to `fr-chrome.md`, string for string: `og:site_name` L'Affaire du Ritz; `og:image:alt` Une carte de visite
signée A. L., posée sur un oreiller de damas blanc à glands dorés; corner buttons Votre avis (title and aria-label
Donner votre avis) and Édition de nuit; masthead LE PETIT JOURNAL / LE MANUEL DU GREFFIER; nav L'Affaire du Ritz
(title "Le jeu", `href="../../"`, the English game) and Le Manuel du greffier (title "Pour apprendre : leçons et
exercices de SQL"); footer Confidentialité, Statistiques, Le Greffe (enseignants), AlephB, À propos, Contact; consent
aria-label Statistiques d'utilisation, question "Aidez à améliorer le cours : acceptez-vous des statistiques
d'utilisation anonymes ?", Oui / Non / Confidentialité. Same path rule (`../X` to `../../X`, files beside the English
pages to `../X`). JSON-LD: `inLanguage` fr, `name` the page's `<h1>`.

Recurring wording also follows the first half (Jeu : chapitre, À vous. / Attendu : N lignes., Solution, Erreurs
fréquentes, Essayez :, Dans le jeu :, Au lieu de / Écrivez, à égalité, parrainé / parrain, clients venus d'eux-mêmes,
the red-edge sentence).

## Strings only the exercises page has

| English | French |
|---|---|
| HOW TO USE THIS PAGE | MODE D'EMPLOI DE CETTE PAGE |
| SCHEMA / TERMINAL / HISTORY / QUESTION / ADVERTISEMENTS | SCHÉMA / TERMINAL / HISTORIQUE / QUESTION / ANNONCES |
| primary key / foreign key / one-to-many | clé primaire / clé étrangère / un à plusieurs |
| Enter run / Tab complete / F format | Entrée exécuter / Tab compléter / F mettre en forme |
| Run / Loading the SQL engine... / Solved | Exécuter / Chargement du moteur SQL... / Résolu |
| Warm-up / Practice / Challenge (h2, read by exercises.js as the level) | Échauffement / Entraînement / Défi |
| Show solution (in the how-to) | Voir la solution |
| dialect link title | Ce terminal suit les règles de PostgreSQL : La grammaire de SQL |
| aria-labels | Terminal d'exercices, Agrandir le schéma, Requête SQL, Niveau |

## Page titles (`<h1>`)

case-when: CASE WHEN. ctes: Les CTE et WITH RECURSIVE. subqueries: Les sous-requêtes. set-operations: UNION, INTERSECT
et EXCEPT. window-functions: Les fonctions de fenêtrage : RANK et LAG. exercises: Exercices SQL avec solutions.
grammar: La grammaire de SQL. glossary: Glossaire SQL. postgresql-vs-sqlite: PostgreSQL et SQLite.

Section linked from the first half: grammar.html#order-of-execution "Ordre d'exécution".

## Exercise names (slug: French)

meet-the-staff (1): Faites connaissance avec l'équipe. the-refunds (2): Les remboursements. the-cakes (3): Les
pâtisseries. the-cheap-shelf: Le rayon des petits prix. early-customers: Les premiers clients. every-croissant: Tous
les croissants. untidy-emails: E-mails en désordre. the-counter-by-category: Le comptoir par catégorie.
orders-by-town: Commandes par ville. takings-per-day: Recettes par jour. the-price-rise: La hausse des prix.
busy-hours: Heures de pointe. referred-from-afar: Parrainés de loin. the-staff-room: La salle du personnel.
morning-people: Les lève-tôt. above-their-category: Au-dessus de leur catégorie. not-on-the-weekend-menu: Pas au menu
du week-end. no-bread-thank-you: Pas de pain, merci. money-back: Argent rendu. best-seller-of-each-category: La
meilleure vente de chaque catégorie. back-again: De retour. shutters-down: Rideau baissé. word-of-mouth: Le
bouche-à-oreille. (Slugs of 1 to 3 are the page's own ids; check them there.)

## Differences from the first half's guesses (for the integrator)

- early-customers: the first half guessed "Clients matinaux"; this page says **Les premiers clients**. The exercise is
  about customers who joined before June 2024, not morning customers, and "matinaux" would collide with exercise 15
  (Les lève-tôt). The "Essayez" line of dates-times.html needs the new name.
- Every other guessed name and title was adopted as written.

## Labels inside queries (translated, results re-pasted)

small / medium / large: petit / moyen / grand. dear / cheap: cher / bon marché. early / morning / afternoon / evening:
tôt / matin / après-midi / soir. referred by Alice / had a refund: parrainage par Alice / a eu un remboursement.
joined / ordered / refunded: inscription / commande / remboursement. no email: sans e-mail.

Pattern adaptations from `bakery_fr.py`: postgresql-vs-sqlite uses `'%Brioche%'` and `'%brioche%'` (prose names la
Brioche and la Petite brioche de Pâques) and `"pâtisserie"` in the double-quote example; the exercise "Tous les
croissants" keeps `ILIKE '%croissant%'`, and its explanation says that `LIKE '%croissant%'` finds neither product in
French (both names start with a capital C).
