// French interface strings of the game and the handbook, keyed by the English text (site/i18n.js t()).
// Terms: docs/i18n/terms.md. Vous form. UTF-8, NFC, straight apostrophes, a plain space before : ; ? ! (never a
// non-breaking one). SQL keywords, table and column names, {placeholders}, tags and entities stay as they are.
// Keys that map to themselves are SQL or code compared inside a t() call, never shown as prose.
export default {
  // --- account.js
  "Type your email address.": "Tapez votre adresse e-mail.",
  "That email address does not look right.": "Cette adresse e-mail semble incorrecte.",
  "Use a password of at least {n} characters.": "Choisissez un mot de passe d'au moins {n} caractères.",
  "Sign in with Google": "Se connecter avec Google",
  "Saved": "Enregistré",
  "Signed in, progress saved": "Session ouverte, progression enregistrée",
  "Sign in": "Se connecter",
  "Sign in to save your progress across devices": "Connectez-vous pour retrouver votre progression sur tous vos appareils",
  "YOUR SAVED PROGRESS": "VOTRE PROGRESSION ENREGISTRÉE",
  "Close": "Fermer",
  "Sign out": "Se déconnecter",
  "Delete my saved progress": "Supprimer ma progression enregistrée",
  "DELETE YOUR SAVED PROGRESS": "SUPPRIMER VOTRE PROGRESSION ENREGISTRÉE",
  "Cancel": "Annuler",
  "Delete it": "Supprimer",
  "SIGN IN": "CONNEXION",
  "or with your email": "ou avec votre e-mail",
  "Email": "E-mail",
  "Password": "Mot de passe",
  "Create an account": "Créer un compte",
  "Forgot password?": "Mot de passe oublié ?",
  "Code from the email": "Code reçu par e-mail",
  "New password": "Nouveau mot de passe",
  "Confirm": "Confirmer",
  "Back": "Retour",
  "Saving...": "Enregistrement...",
  "Saved. We will write to {email}.": "C'est noté. Nous écrirons à {email}.",
  "Saved. You will get no emails about new games or updates.": "C'est noté. Vous ne recevrez aucun e-mail sur les nouveaux jeux ou les mises à jour.",
  "That did not go through. Try again later.": "L'opération a échoué. Réessayez plus tard.",
  "Sign out?": "Se déconnecter ?",
  "Your saved progress is deleted.": "Votre progression enregistrée est supprimée.",
  "It could not be deleted just now. Try again later.": "La suppression a échoué pour l'instant. Réessayez plus tard.",
  "Signed in, progress saved.": "Session ouverte, progression enregistrée.",
  "Save your progress across devices:": "Retrouvez votre progression sur tous vos appareils :",
  "Google's sign-in did not load (a blocker, or no connection).": "La connexion Google ne s'est pas chargée (un bloqueur, ou pas de réseau).",
  "Signing you in...": "Connexion en cours...",
  "The sign-in did not go through. Try again later.": "La connexion a échoué. Réessayez plus tard.",
  "Sending... this can take ten seconds.": "Envoi en cours... cela peut prendre dix secondes.",
  "We sent a 6-digit code to {email}. It works for 15 minutes.": "Nous avons envoyé un code à 6 chiffres à {email}. Il est valable 15 minutes.",
  "That did not go through. Check the connection and try again.": "L'opération a échoué. Vérifiez la connexion et réessayez.",
  "Type the 6 digits from the email.": "Tapez les 6 chiffres reçus par e-mail.",
  "Signed in. Your progress in the game and on the handbook's exercises page is saved and follows you to any device where you sign in.":
    "Connexion réussie. Votre progression dans le jeu et sur la page d'exercices du manuel est enregistrée et vous suit sur tout appareil où vous vous connectez.",
  "Delete the progress saved with your account? This browser keeps its own copy, and you are signed out.":
    "Supprimer la progression enregistrée avec votre compte ? Ce navigateur garde sa propre copie, et votre session sera fermée.",
  "Sign in to keep your progress in the game and on the exercises page on every device you use.":
    "Connectez-vous pour retrouver votre progression dans le jeu et sur la page d'exercices sur tous vos appareils.",
  "Email me about new games and updates (about once a month at most; unsubscribe anytime)":
    "M'écrire à propos des nouveaux jeux et des mises à jour (une fois par mois environ, au plus ; désinscription à tout moment)",
  "That email and password do not match an account.": "Cet e-mail et ce mot de passe ne correspondent à aucun compte.",
  "That code is not right. Check the email and try again.": "Ce code n'est pas le bon. Vérifiez l'e-mail et réessayez.",
  "That code has expired. Ask for a new one.": "Ce code a expiré. Demandez-en un nouveau.",
  "Too many tries. Wait a few minutes, then try again.": "Trop d'essais. Attendez quelques minutes, puis réessayez.",
  "No more codes can be sent today. Try again tomorrow.": "Plus aucun code ne peut être envoyé aujourd'hui. Réessayez demain.",

  // --- app.js
  "Start a new investigation? Progress, notes and badges are erased.": "Commencer une nouvelle enquête ? La progression, les notes et les médailles seront effacées.",
  "Progress is not being saved in this browser.": "Ce navigateur n'enregistre pas votre progression.",
  "Not saved": "Non enregistré",
  "Next chapter: {n}": "Chapitre suivant : {n}",
  "Your answer:": "Votre réponse :",
  "Part I is closed. Lupin mentioned a Chapter IX. Somewhere in the archives a telegram is addressed to a curious clerk; its code, typed in the answer box...":
    "La première partie est close. Lupin a parlé d'un chapitre IX. Quelque part dans les archives, un télégramme est adressé à un greffier curieux ; son code, tapé dans la case de réponse...",
  "Case closed. Twice.": "Affaire classée. Deux fois.",
  "Badge: {name}": "Médaille : {name}",
  "Suspects": "Suspects",
  "{name}, cleared": "{name}, hors de cause",
  "Nobody yet. Ganimard suspects everyone, which is the same thing.": "Personne pour l'instant. Ganimard soupçonne tout le monde, ce qui revient au même.",
  "NEW SUSPECTS": "NOUVEAUX SUSPECTS",
  "A NEW SUSPECT": "UN NOUVEAU SUSPECT",
  "Badges: {n} of {all}": "Médailles : {n} sur {all}",
  "Not yet earned.": "Pas encore obtenue.",
  "Badges, {n} new": "Médailles, {n} nouvelle(s)",
  "Badges": "Médailles",
  "The code is accepted. Ganimard has gone home. You have not.": "Le code est accepté. Ganimard est rentré chez lui. Pas vous.",
  "That is not the code. Four words, the first of them STOP, in a telegram nobody was meant to read.":
    "Ce n'est pas le code. Quatre mots, dont le premier est STOP, dans un télégramme que personne ne devait lire.",
  "Correct. Ganimard writes the date on the folder. Now find its report.": "Exact. Ganimard inscrit la date sur le dossier. Trouvez maintenant le rapport.",
  "That is the report, clerk, and a good one. First the date it is filed under.": "C'est bien le rapport, greffier, et c'est du bon travail. D'abord la date à laquelle il est classé.",
  "Correct. Ganimard grunts, which is praise.": "Exact. Ganimard grogne, ce qui chez lui est un compliment.",
  "NEW EVIDENCE": "PIÈCES NOUVELLES",
  "Press Next chapter below to go on.": "Appuyez sur Chapitre suivant, ci-dessous, pour continuer.",
  "Rank: {rank}": "Rang : {rank}",
  "Day edition": "Édition de jour",
  "Night edition": "Édition de nuit",
  "The archives are open.": "Les archives sont ouvertes.",
  "Names for the certificate (both of you):": "Noms à inscrire sur le certificat (vous deux) :",
  "MY DEAR CLERK STOP THREE GUESSES STOP GANIMARD GUESSED ONCE IN 1898 AND STILL BLUSHES STOP READ THE OBJECTIVE AGAIN STOP A L":
    "MON CHER GREFFIER STOP TROIS REPONSES AU HASARD STOP GANIMARD A DEVINE UNE FOIS EN 1898 ET EN ROUGIT ENCORE STOP RELISEZ L OBJECTIF STOP A L",
  "MY DEAR CLERK STOP THE DATA DOES NOT CHANGE ITS MIND STOP YOU MIGHT STOP A L":
    "MON CHER GREFFIER STOP LES DONNEES NE CHANGENT PAS D AVIS STOP VOUS LE POUVEZ ENCORE STOP A L",
  "MY DEAR CLERK STOP A QUERY IS CHEAPER THAN A GUESS STOP RUN ONE STOP A L":
    "MON CHER GREFFIER STOP UNE REQUETE COUTE MOINS CHER QU UNE REPONSE AU HASARD STOP EXECUTEZ EN UNE STOP A L",
  "The 17th is when the night began, clerk, not where the police filed it. Mr. Duroc knows the hour: read him.":
    "Le 17, c'est le soir où la nuit a commencé, greffier, pas la date à laquelle la police l'a classée. M. Duroc connaît l'heure : lisez sa déposition.",

  // --- board.js, howto.js, i18n.js
  "Reviewing chapter <b>{n}</b> of {total}": "Relecture du chapitre <b>{n}</b> sur {total}",
  "Chapter <b>{n}</b> of {total}": "Chapitre <b>{n}</b> sur {total}",
  "Chapter {n} of {total}": "Chapitre {n} sur {total}",
  "The query that cracked it:": "La requête qui a donné la réponse :",
  "Hint": "Indice",
  "This chapter's tool:": "L'outil du chapitre :",
  "New evidence:": "Pièces nouvelles :",
  "Where to look": "Où chercher",
  "Answer:": "Réponse :",
  "HOW IT'S DONE": "LA MÉTHODE",
  "REFERENCE SQL": "LE SQL DE RÉFÉRENCE",
  "The answer:": "La réponse :",

  // --- endings.js
  "Play": "Lecture",
  "EXTRA EDITION &mdash; PARIS &mdash; 20 MAY 1912": "ÉDITION SPÉCIALE &mdash; PARIS &mdash; 20 MAI 1912",
  "LUPIN TAKEN AT THE GARE DU NORD": "LUPIN ARRÊTÉ À LA GARE DU NORD",
  "BADGE": "MÉDAILLE",
  "Part I in {n} queries. Rank: {rank}": "Première partie en {n} requêtes. Rang : {rank}",
  "Continue": "Continuer",
  "The Blue Star, re-set as a ring, on dark velvet by a window over London": "La Larme du ciel, remontée en bague, sur un velours sombre près d'une fenêtre donnant sur Londres",
  "Enclosed with the telegram, a photograph. No message. The jeweller has been busy.": "Jointe au télégramme, une photographie. Aucun message. Le bijoutier n'a pas chômé.",
  "EXTRA EDITION &mdash; PARIS &mdash; JUNE 1912": "ÉDITION SPÉCIALE &mdash; PARIS &mdash; JUIN 1912",
  "THE COMTESSE ARRESTED AT THE RITZ": "LA COMTESSE ARRÊTÉE AU RITZ",
  "Part II in {n} queries.": "Deuxième partie en {n} requêtes.",
  "BADGES": "MÉDAILLES",
  "You found {got} of {all} badges. {left} are still hidden in the archives: start a new investigation to hunt for the rest.":
    "Vous avez trouvé {got} médailles sur {all}. Il en reste {left}, cachées dans les archives : commencez une nouvelle enquête pour partir à leur recherche.",
  "You found {got} of {all} badges. {left} is still hidden in the archives: start a new investigation to hunt for the rest.":
    "Vous avez trouvé {got} médailles sur {all}. Il en reste {left}, cachée dans les archives : commencez une nouvelle enquête pour partir à sa recherche.",
  "You found all {all} badges. Ganimard has nothing left to teach you.": "Vous avez trouvé les {all} médailles. Ganimard n'a plus rien à vous apprendre.",
  "New investigation": "Nouvelle enquête",
  "CASE CLOSED, TWICE": "AFFAIRE CLASSÉE, DEUX FOIS",
  "CASE CLOSED": "AFFAIRE CLASSÉE",
  "The Prefecture of Police certifies that <b>{names}</b> unmasked Arsene Lupin in {chapters} chapters, {queries} queries, and is hereby ranked <b>{rank}</b>.":
    "La Préfecture de police certifie qu'Arsène Lupin a été démasqué par <b>{names}</b> en {chapters} chapitres et {queries} requêtes, avec le rang de <b>{rank}</b>.",
  "the clerk": "le greffier",
  " Part II: {chapters} of 4 chapters, {queries} queries.": " Deuxième partie : {chapters} chapitres sur 4, {queries} requêtes.",
  "NOTES": "NOTES",
  "Ganimard's signature is illegible, as always.": "La signature de Ganimard est illisible, comme toujours.",
  "I solved The Ritz Affair, a free SQL detective game, as {rank} in {queries} queries.":
    "J'ai résolu L'Affaire du Ritz, un jeu d'enquête SQL gratuit, avec le rang « {rank} », en {queries} requêtes.",
  "Share on X": "Partager sur X",
  "Share on LinkedIn": "Partager sur LinkedIn",
  "SHARE": "PARTAGER",
  "Share": "Partager",
  "Copy link": "Copier le lien",
  "Link copied.": "Lien copié.",

  // --- feedback.js
  "Write a message first.": "Écrivez d'abord un message.",
  "At most {n} characters, please.": "{n} caractères au plus, s'il vous plaît.",
  "SEND FEEDBACK": "VOTRE AVIS",
  "Your message": "Votre message",
  "Email, if you want an answer": "E-mail, si vous souhaitez une réponse",
  "Send": "Envoyer",
  "The form is not connected yet. Please write to {link}.": "Le formulaire n'est pas encore relié. Écrivez à {link}.",
  "Sending...": "Envoi en cours...",
  "Thanks, sent.": "Merci, c'est envoyé.",
  "Too many messages right now. Try again in a few minutes.": "Trop de messages en ce moment. Réessayez dans quelques minutes.",
  "It could not be sent. Try again later, or write to {email}.": "L'envoi a échoué. Réessayez plus tard, ou écrivez à {email}.",

  // --- onboarding.js, ui.js, stats.js
  "Step {n} of 3": "Étape {n} sur 3",
  "Done": "Terminé",
  "Not quite. Look at the item column of the row you found.": "Pas tout à fait. Regardez la colonne item de la ligne que vous avez trouvée.",
  "The query below asks for every row of the book. Press Run. Each row is one thing a guest left behind.":
    "La requête ci-dessous demande toutes les lignes du registre. Appuyez sur Exécuter. Chaque ligne est un objet oublié par un client.",
  "Well read. Now keep only what was found in the garden: add WHERE found_in = 'Garden' at the end of the query and press Run again.":
    "Bien lu. Gardez maintenant seulement ce qui a été trouvé dans le jardin : ajoutez WHERE found_in = 'Garden' à la fin de la requête et appuyez de nouveau sur Exécuter.",
  "One row is left. What did the guest leave in the garden? Type it in the answer box and press Submit.":
    "Il reste une ligne. Qu'a oublié le client dans le jardin ? Tapez-le dans la case de réponse et appuyez sur Valider.",
  "Correct. That is the job: query, read, answer. The inspector's archives are bigger, and their answers are not on the first page.":
    "Exact. Voilà le métier : interroger, lire, répondre. Les archives de l'inspecteur sont plus vastes, et leurs réponses ne sont pas à la première page.",
  "The schema lists the tables you can query and their columns. More appear as the case goes on.":
    "Le schéma donne les tables que vous pouvez interroger et leurs colonnes. D'autres apparaissent au fil de l'enquête.",
  "Write SQL in the box above and press Run (or Ctrl+Enter). The results appear underneath.":
    "Écrivez du SQL dans la zone ci-dessus et appuyez sur Exécuter (ou Ctrl+Entrée). Les résultats s'affichent en dessous.",
  "Write SQL in the box above and press Run. The results appear underneath.":
    "Écrivez du SQL dans la zone ci-dessus et appuyez sur Exécuter. Les résultats s'affichent en dessous.",
  "The objective says what to find. Your answer goes in the box under the terminal.":
    "L'objectif dit ce qu'il faut trouver. Votre réponse se tape dans la case sous le terminal.",
  "Every answer you find is pinned to the case board.": "Chaque réponse trouvée est épinglée au tableau d'enquête.",
  "Run it": "Exécuter",
  "Close the schema": "Fermer le schéma",
  "Enlarge the schema": "Agrandir le schéma",
  "A quick tour": "Visite rapide",
  "{i} of {n}": "{i} sur {n}",
  "Skip": "Passer",
  "Got it": "Compris",
  "Next": "Suivant",
  "Privacy and cookie settings": "Confidentialité et cookies",

  // --- strict.js: each sentence explains one rule of SQL
  "{f}() is not standard SQL: use {fix} instead.": "{f}() n'est pas du SQL standard : utilisez plutôt {fix}.",
  "SQL quotes a name with double quotes, not backticks or square brackets: write {quoted}, or the bare name.":
    "En SQL, un nom se met entre guillemets doubles, pas entre accents graves ni entre crochets : écrivez {quoted}, ou le nom seul.",
  "{bad} is not standard SQL: write {good} (the row count first, then how many rows to skip).":
    "{bad} n'est pas du SQL standard : écrivez {good} (d'abord le nombre de lignes, puis combien de lignes sauter).",
  "A column alias is a name, not a text value: write {bare}, or {quoted} in double quotes to keep spaces or capitals.":
    "Un alias de colonne est un nom, pas un texte : écrivez {bare}, ou {quoted} entre guillemets doubles pour garder les espaces ou les majuscules.",
  "IS only goes with NULL, TRUE or FALSE: write {eq} to compare with {v}, or {nd} if NULLs must match too.":
    "IS ne s'emploie qu'avec NULL, TRUE ou FALSE : écrivez {eq} pour comparer à {v}, ou {nd} si les NULL doivent aussi correspondre.",
  "{op} is not standard SQL: match patterns with LIKE (case-sensitive, % for any run of characters, _ for one) or ILIKE (the same, ignoring case).":
    "{op} n'est pas du SQL standard : pour comparer à un motif, utilisez LIKE (sensible à la casse, % pour une suite quelconque de caractères, _ pour un seul) ou ILIKE (le même, sans tenir compte de la casse).",
  "nocase": "nocase",
  "{collate} is not standard SQL: to ignore case, compare {lower} with a lower-case value, or use ILIKE.":
    "{collate} n'est pas du SQL standard : pour ignorer la casse, comparez {lower} à une valeur en minuscules, ou utilisez ILIKE.",
  "rtrim": "rtrim",
  "{collate} is not standard SQL: to ignore trailing spaces, use {rtrim} instead.":
    "{collate} n'est pas du SQL standard : pour ignorer les espaces en fin de texte, utilisez plutôt {rtrim}.",
  "{collate} is not standard SQL: text already compares exactly as written, so drop {collate}.":
    "{collate} n'est pas du SQL standard : le texte se compare déjà tel qu'il est écrit, alors retirez {collate}.",
  "Names in double quotes keep their exact case, and {name} matches nothing written that way: drop the quotes, or write the name in lower case.":
    "Un nom entre guillemets doubles garde sa casse exacte, et rien ne s'appelle {name} écrit ainsi : retirez les guillemets, ou écrivez le nom en minuscules.",
  "SELECT": "SELECT",
  "{name} is a name given in SELECT, and one SELECT item cannot use another item's alias: repeat the expression itself, {expr}.":
    "{name} est un nom donné dans SELECT, et un élément du SELECT ne peut pas utiliser l'alias d'un autre : répétez l'expression elle-même, {expr}.",
  "ORDER BY": "ORDER BY",
  "GROUP BY": "GROUP BY",
  "{name} is a name given in SELECT, and {clause} accepts an alias only on its own, not inside an expression: repeat the expression itself, {expr}.":
    "{name} est un nom donné dans SELECT, et {clause} n'accepte un alias que seul, pas à l'intérieur d'une expression : répétez l'expression elle-même, {expr}.",
  "{name} is a name given in SELECT, and {clause} is worked out before SELECT, so the name does not exist there yet: repeat the expression itself, {expr}.":
    "{name} est un nom donné dans SELECT, et {clause} est évalué avant SELECT, donc ce nom n'y existe pas encore : répétez l'expression elle-même, {expr}.",
  "{quoted} in double quotes is the name of a column, and there is none: a text value takes single quotes, {single}.":
    "{quoted} entre guillemets doubles désigne une colonne, et aucune ne porte ce nom : un texte s'écrit entre guillemets simples, {single}.",
  "+": "+",
  "{x} is {type}, and only numbers take a plus sign.": "{x} est de type {type}, et seuls les nombres prennent un signe plus.",
  "{x} is {type}, and only numbers take a minus sign.": "{x} est de type {type}, et seuls les nombres prennent un signe moins.",
  "bool": "bool",
  "{x} is {type}, and {op} works on numbers only: a boolean is not a number in standard SQL, so turn it into one with {fix}.":
    "{x} est de type {type}, et {op} ne s'applique qu'aux nombres : en SQL standard un booléen n'est pas un nombre, alors convertissez-le avec {fix}.",
  "{x} is {type}, and {op} works on numbers only: compare text as text, or convert it with {fix} when it holds digits.":
    "{x} est de type {type}, et {op} ne s'applique qu'aux nombres : comparez le texte comme du texte, ou convertissez-le avec {fix} s'il contient des chiffres.",
  "|| joins text, and {l} and {r} are both numbers: add them with +, or make one of them text first, as in {fix}":
    "|| assemble des textes, et {l} et {r} sont tous deux des nombres : additionnez-les avec +, ou convertissez d'abord l'un des deux en texte, comme dans {fix}",
  "|| joins text, and {l} is {a} and {r} is {b}: make one of them text first, as in {fix}":
    "|| assemble des textes, et {l} est de type {a} et {r} de type {b} : convertissez d'abord l'un des deux en texte, comme dans {fix}",
  "SQL compares with a single equals sign: write {fix}.": "SQL compare avec un seul signe égal : écrivez {fix}.",
  "the subquery's column": "la colonne de la sous-requête",
  "{op} matches text, and {x} is {type}: compare numbers with =, < or BETWEEN instead.":
    "{op} compare un texte à un motif, et {x} est de type {type} : pour des nombres, utilisez plutôt =, < ou BETWEEN.",
  "{num} holds dates as numbers written YYYYMMDD, and {str} is quoted text: drop the quotes and write it as one number, as in {fix}.":
    "{num} contient des dates écrites comme des nombres, au format AAAAMMJJ, et {str} est un texte entre guillemets : retirez les guillemets et écrivez la date comme un seul nombre, comme dans {fix}.",
  "{num} holds numbers and {str} is quoted text: drop the quotes, as in {fix}.":
    "{num} contient des nombres et {str} est un texte entre guillemets : retirez les guillemets, comme dans {fix}.",
  "{num} holds numbers and {str} is quoted text: compare it with a number.":
    "{num} contient des nombres et {str} est un texte entre guillemets : comparez cette colonne à un nombre.",
  "{col} is a text column and {value} is a number: write the value as text in single quotes, in the column's own format.":
    "{col} est une colonne de texte et {value} est un nombre : écrivez la valeur comme un texte, entre guillemets simples, au format de la colonne.",
  "{l} is {a} and {r} is {b}: compare values of the same type, or convert one with CAST(... AS ...).":
    "{l} est de type {a} et {r} de type {b} : comparez des valeurs du même type, ou convertissez l'une des deux avec CAST(... AS ...).",
  "text": "text",
  "{what} needs a condition that is true or false, and {x} is text: compare it with something, as in {eq} or {nn}.":
    "{what} attend une condition, vraie ou fausse, et {x} est un texte : comparez-le à quelque chose, comme dans {eq} ou {nn}.",
  "{what} needs a condition that is true or false, and {x} is a number: compare it with something, as in {eq} or {nn}.":
    "{what} attend une condition, vraie ou fausse, et {x} est un nombre : comparez-le à quelque chose, comme dans {eq} ou {nn}.",
  "{f}() with a modifier is not standard SQL: use {fix} instead.": "{f}() avec un modificateur n'est pas du SQL standard : utilisez plutôt {fix}.",
  "With several arguments {f}() is not standard SQL: write {fix}.": "Avec plusieurs arguments, {f}() n'est pas du SQL standard : écrivez {fix}.",
  "{x} is a condition (true or false), not a number: count where it holds with {fix}.":
    "{x} est une condition (vraie ou fausse), pas un nombre : comptez les lignes où elle est vraie avec {fix}.",
  "{f} works on numbers, and {x} is text: use COUNT, MIN or MAX on text, or convert digits with CAST(... AS INTEGER).":
    "{f} s'applique à des nombres, et {x} est un texte : sur du texte, utilisez COUNT, MIN ou MAX, ou convertissez les chiffres avec CAST(... AS INTEGER).",
  "Names in double quotes keep their exact case: write {name} without quotes.": "Un nom entre guillemets doubles garde sa casse exacte : écrivez {name} sans guillemets.",
  "HAVING without GROUP BY makes the whole table one group, so {name} can only appear inside an aggregate: add {fix}, or move a row condition to WHERE.":
    "HAVING sans GROUP BY fait de toute la table un seul groupe, donc {name} ne peut apparaître que dans une fonction d'agrégation : ajoutez {fix}, ou déplacez dans WHERE une condition qui porte sur les lignes.",
  "{agg} turns all the rows into one, so {name} has no single value to show: add {fix} for one row per {col}, or leave {name} out.":
    "{agg} réduit toutes les lignes à une seule, donc {name} n'a pas de valeur unique à afficher : ajoutez {fix} pour obtenir une ligne par {col}, ou retirez {name}.",
  "After GROUP BY each row is a group, so ORDER BY can only use grouped columns, aggregates or SELECT aliases: sort by {max}, or add {name} to GROUP BY.":
    "Après GROUP BY, chaque ligne est un groupe, donc ORDER BY n'accepte que les colonnes groupées, les agrégats ou les alias du SELECT : triez par {max}, ou ajoutez {name} à GROUP BY.",
  "Each row of the result is one group, and {name} can hold several values inside a group: add {name} to GROUP BY, or wrap it in an aggregate such as {max}.":
    "Chaque ligne du résultat est un groupe, et {name} peut prendre plusieurs valeurs dans un même groupe : ajoutez {name} à GROUP BY, ou placez-le dans une fonction d'agrégation comme {max}.",
  "SELECT * lists every column, but after GROUP BY only the grouped columns and aggregates have one value per group: list those instead of *.":
    "SELECT * demande toutes les colonnes, mais après GROUP BY seules les colonnes groupées et les agrégats ont une valeur par groupe : citez-les à la place de *.",
  "DISTINCT removes repeated rows before sorting, so {x} is gone by then: sort by a column you selected, or use GROUP BY and sort by an aggregate such as {min}.":
    "DISTINCT supprime les lignes répétées avant le tri, donc {x} n'existe plus à ce moment-là : triez par une colonne du SELECT, ou utilisez GROUP BY et triez par un agrégat comme {min}.",
  "column {n} of the {which} SELECT ({name}) is {type}": "la colonne {n} du {which} SELECT ({name}) est de type {type}",
  "column {n} of the {which} SELECT is {type}": "la colonne {n} du {which} SELECT est de type {type}",
  "first": "premier",
  "{a} but {b}: each column must hold the same type in every SELECT, so line the columns up, or convert one with CAST(... AS ...).":
    "{a} mais {b} : chaque colonne doit avoir le même type dans tous les SELECT, alors alignez les colonnes, ou convertissez-en une avec CAST(... AS ...).",
  "second": "deuxième",
  "third": "troisième",
  "fourth": "quatrième",
  "fifth": "cinquième",
  "{n}th": "{n}e",
  "SQL compares with a single equals sign: write = instead of ==.": "SQL compare avec un seul signe égal : écrivez = au lieu de ==.",
  "SQL quotes a name with double quotes, not backticks or square brackets.": "En SQL, un nom se met entre guillemets doubles, pas entre accents graves ni entre crochets.",
  "{op} is not standard SQL: match patterns with LIKE or ILIKE.": "{op} n'est pas du SQL standard : pour comparer à un motif, utilisez LIKE ou ILIKE.",
  // what a refusal offers in place of a SQLite-only function ({fix})
  "COALESCE(a, b)": "COALESCE(a, b)",
  "CASE WHEN ... THEN ... ELSE ... END": "CASE WHEN ... THEN ... ELSE ... END",
  "string_agg(x, ', ')": "string_agg(x, ', ')",
  "text LIKE '%part%'": "texte LIKE '%extrait%'",
  "a comparison of the date text, as in d >= 'YYYY-MM-DD', or substr(d, 1, 7) for its year and month":
    "une comparaison sur le texte de la date, comme d >= 'AAAA-MM-JJ', ou substr(d, 1, 7) pour l'année et le mois",
  "format()": "format()",
  "SUM(x)": "SUM(x)",
  "random()": "random()",
  "nothing like it": "autre chose (le SQL standard n'a rien de semblable)",
  "RETURNING": "RETURNING",
  "the condition alone": "la condition seule",
  // the grammar sections a refusal links ("Grammar: {section}")
  "HAVING without GROUP BY": "HAVING sans GROUP BY",
  "ORDER BY after GROUP BY": "ORDER BY après GROUP BY",
  "string_agg and SUM": "string_agg et SUM",
  "DISTINCT and ORDER BY": "DISTINCT et ORDER BY",
  "LIMIT and OFFSET": "LIMIT et OFFSET",
  "Double quotes": "Guillemets doubles",
  "One equals sign": "Un seul signe égal",
  "Types": "Types",
  "Aliases in WHERE and HAVING": "Alias dans WHERE et HAVING",
  "Conditions": "Conditions",
  "LIKE and ILIKE": "LIKE et ILIKE",
  "COALESCE and IS": "COALESCE et IS",
  "Dates, substr and CAST": "Dates, substr et CAST",
  "CASE, not IIF": "CASE, pas IIF",
  "Other shorthands": "Autres raccourcis",

  // --- terminal.js
  "Suggestions": "Suggestions",
  "No rows.": "Aucune ligne.",
  "{n} more rows not shown.": "Lignes non affichées : {n}.",
  "Type a query in the box, then press Run.": "Tapez une requête dans la zone, puis appuyez sur Exécuter.",
  "Grammar: {section}": "Grammaire : {section}",
  "If {value} is a value, put it in single quotes, as in {example}.": "Si {value} est une valeur, mettez-la entre guillemets simples, comme dans {example}.",
  "Your keyboard typed curly quotes ({curly}). SQL reads only the straight quote ': retype it with the plain ' key, or turn off smart punctuation.":
    "Votre clavier a tapé des guillemets courbes ({curly}). SQL ne lit que l'apostrophe droite ' : retapez-la avec la touche ' ordinaire, ou désactivez la ponctuation intelligente.",
  "or": "ou",
  "A text value opens with ' and never closes: end it with a second ', as in 'Paris'.":
    "Un texte s'ouvre avec ' et ne se referme jamais : terminez-le par un second ', comme dans 'Paris'.",
  "The query ends before it is finished: look for a missing closing bracket or quote, or an unfinished clause.":
    "La requête s'arrête avant d'être complète : cherchez une parenthèse ou un guillemet fermant qui manque, ou une clause inachevée.",
  "The table is called {table}, written with an underscore and no space.": "La table s'appelle {table}, avec un tiret bas et sans espace.",
  "The table is called {table}.": "La table s'appelle {table}.",
  "There is no table called {name}. The tables on the schema are: {tables}.": "Aucune table ne s'appelle {name}. Les tables du schéma sont : {tables}.",
  "{name} is not a column of {tables}.": "{name} n'est pas une colonne de {tables}.",
  "{name} is not a column of {tables}, whose columns are {columns}.": "{name} n'est pas une colonne de {tables}, dont les colonnes sont {columns}.",
  "{name} is not a column of any table in the query.": "{name} n'est une colonne d'aucune table de la requête.",
  "SQL stopped at {word}.": "SQL s'est arrêté à {word}.",
  "There is a comma just before {word}: remove it, or add what was meant to follow it.": "Il y a une virgule juste avant {word} : retirez-la, ou ajoutez ce qui devait la suivre.",
  "SQL stopped reading at {word}. The mistake is there or just before it: often a missing comma or quote, a misspelt keyword, or clauses in the wrong order.":
    "SQL a cessé de lire à {word}. L'erreur est là ou juste avant : souvent une virgule ou un guillemet qui manque, un mot-clé mal orthographié, ou des clauses dans le mauvais ordre.",
  "the end": "la fin",
  "{date} without quotes is arithmetic: {y} minus {m} minus {d}, which is {result}.": "Sans guillemets, {date} est une soustraction : {y} moins {m} moins {d}, soit {result}.",
  "{column} holds dates as numbers written YYYYMMDD, as in {example}.": "{column} contient des dates écrites comme des nombres, au format AAAAMMJJ, comme dans {example}.",
  "Two {tables} side by side with nothing to match them: say what joins them (ON or WHERE).":
    "Deux {tables} côte à côte sans rien pour les relier : dites ce qui les joint (ON ou WHERE).",
  "ledgers": "registres",
  "tables": "tables",
  "error": "erreur",
  "{n} rows": "{n} ligne(s)",

  // --- learn/exercises.js, learn/handbook.js, learn/tasks.js
  "Show solution": "Voir la solution",
  "Tables: {tables}": "Tables : {tables}",
  "Fix the error first, then run it again.": "Corrigez d'abord l'erreur, puis exécutez de nouveau.",
  "Not this one, but that result answers {titles}.": "Pas celle-ci, mais ce résultat répond à {titles}.",
  "Not yet: {rows} rows, the question expects {want}.": "Pas encore : {rows} ligne(s), la question en attend {want}.",
  "Not yet: the right number of rows, but not the same values or not in the order asked.":
    "Pas encore : le bon nombre de lignes, mais pas les mêmes valeurs, ou pas dans l'ordre demandé.",
  "Not yet: the right number of rows, but not the same values.": "Pas encore : le bon nombre de lignes, mais pas les mêmes valeurs.",
  "Bakery database ready.": "La base de la boulangerie est prête.",
  "The SQL engine did not load ({error}): the questions and solutions are still here.":
    "Le moteur SQL ne s'est pas chargé ({error}) : les questions et les solutions restent sur cette page.",
  "Try it here": "Essayer ici",
  "Could not load: try again": "Chargement impossible : réessayez",
  "Not yet: {rows} rows, the task expects {want}.": "Pas encore : {rows} ligne(s), l'exercice en attend {want}.",
  "Your SQL query for this task": "Votre requête SQL pour cet exercice",
  "Run": "Exécuter",
  "Solved": "Résolu",
  "Loading the SQL engine...": "Chargement du moteur SQL...",
  "Ready: write your query, then press Run.": "Prêt : écrivez votre requête, puis appuyez sur Exécuter.",
  "The SQL engine did not load ({error}). The solution is still under the task.":
    "Le moteur SQL ne s'est pas chargé ({error}). La solution reste sous l'exercice.",
  "The schema shows the bakery's tables, their columns and the lines that link them. Enlarge opens it full size.":
    "Le schéma montre les tables de la boulangerie, leurs colonnes et les traits qui les relient. Agrandir l'ouvre en grand.",
  "Write a query in the box above and press Run (or Ctrl+Enter). Tab completes table and column names.":
    "Écrivez une requête dans la zone ci-dessus et appuyez sur Exécuter (ou Ctrl+Entrée). La touche Tab complète les noms de tables et de colonnes.",
  "Pick a level (Warm-up, Practice or Challenge), then a question from this list. If you get stuck, Show solution under the question opens a worked answer.":
    "Choisissez un niveau (Échauffement, Entraînement ou Défi), puis une question dans cette liste. Si vous êtes bloqué, Voir la solution, sous la question, ouvre une réponse expliquée.",
  "A result that matches the question's gets a green Solved mark beside QUESTION and a tick in the list.":
    "Un résultat identique à celui de la question reçoit la mention verte Résolu à côté de QUESTION et une coche dans la liste.",
  "History keeps the queries you ran. Click one to put it back in the box.":
    "L'historique garde les requêtes que vous avez exécutées. Cliquez sur l'une d'elles pour la remettre dans la zone.",

  // --- badges.js: names and how each is earned
  "Tourist": "Touriste",
  "SELECT * over seven columns or more. Ganimard sighs.": "SELECT * sur sept colonnes ou plus. Ganimard soupire.",
  "Needle": "Aiguille",
  "A query that returned exactly one row.": "Une requête qui a renvoyé exactement une ligne.",
  "Haystack": "Botte de foin",
  "A result too long to show. Two hundred rows is the clerk's limit.": "Un résultat trop long pour être affiché. Deux cents lignes, c'est la limite du greffier.",
  "First JOIN": "Premier JOIN",
  "Two ledgers, one question.": "Deux registres, une seule question.",
  "Three's a Crowd": "Ménage à trois",
  "Three tables in one query.": "Trois tables dans une seule requête.",
  "Early HAVING": "HAVING précoce",
  "HAVING before chapter 4. Somebody has been reading ahead.": "HAVING avant le chapitre 4. Quelqu'un a lu la suite.",
  "Aliased": "Nom d'emprunt",
  "AS. Ganimard approves of short names.": "AS. Ganimard approuve les noms courts.",
  "Novelist": "Romancier",
  "A query of more than fifteen lines.": "Une requête de plus de quinze lignes.",
  "Haiku": "Haïku",
  "A chapter solved in three lines or fewer.": "Un chapitre résolu en trois lignes ou moins.",
  "Typo": "Coquille",
  "Five errors in a row. The typewriter is not to blame.": "Cinq erreurs de suite. La machine à écrire n'y est pour rien.",
  "Persistent": "Obstiné",
  "Twenty queries in one chapter.": "Vingt requêtes dans un même chapitre.",
  "Sniper": "Tireur d'élite",
  "A chapter solved on the first query.": "Un chapitre résolu dès la première requête.",
  "Insomniac": "Insomniaque",
  "A query run between midnight and five.": "Une requête exécutée entre minuit et cinq heures.",
  "Trespasser": "Intrus",
  "Queried a table the evidence has not reached yet.": "A interrogé une table que l'enquête n'a pas encore atteinte.",
  "Archivist": "Archiviste",
  "Read sqlite_master. The card catalogue, in other words.": "A lu sqlite_master. Le fichier des archives, autrement dit.",
  "Anagram": "Anagramme",
  "Accused Paul Sernine. Lupin is vain, not stupid.": "A accusé Paul Sernine. Lupin est vaniteux, pas stupide.",
  "Wrong Frenchman": "Erreur sur le Français",
  "Accused Horace Velmont. The Prefect's wife is unamused.": "A accusé Horace Velmont. L'épouse du préfet n'a pas ri.",
  "Gentleman": "Gentleman",
  "Answered 'Arsene Lupin'. Yes. Under which name?": "A répondu « Arsène Lupin ». Oui. Sous quel nom ?",
  "Window Shopper": "Lèche-vitrine",
  "OVER ( before chapter 8.": "OVER ( avant le chapitre 8.",
  "Recursive": "Récursif",
  "WITH RECURSIVE. Ganimard has never seen one and never will.": "WITH RECURSIVE. Ganimard n'en a jamais vu et n'en verra jamais.",
  "Egg Hunter": "Chasseur d'œufs",
  "Found the telegram to the curious clerk.": "A trouvé le télégramme adressé au greffier curieux.",
  "Bouncer": "Videur",
  "DISTINCT. Nobody gets in twice.": "DISTINCT. Personne n'entre deux fois.",
  "Subpoena": "Question subsidiaire",
  "A query inside a query. A question within a question.": "Une requête dans une requête. Une question dans la question.",
  "Null and Void": "Nul et non avenu",
  "IS NULL. The absence of evidence is evidence.": "IS NULL. L'absence de preuve est une preuve.",
  "Wildcard": "Joker",
  "LIKE with a %. Half a name is still a name.": "LIKE avec un %. La moitié d'un nom reste un nom.",
  "Commentator": "Commentateur",
  "A comment in a query. Notes in the margin.": "Un commentaire dans une requête. Des notes dans la marge.",
  "Top of the Class": "Premier de la classe",
  "ORDER BY ... DESC LIMIT 1. Only the best, or the worst.": "ORDER BY ... DESC LIMIT 1. Seulement le meilleur, ou le pire.",
  "Ghost Hunter": "Chasseur de fantômes",
  "A query that found nothing. Lupin was here; the data says otherwise.": "Une requête qui n'a rien trouvé. Lupin est passé par ici ; les données disent le contraire.",
  "Madeleine": "Madeleine",
  "Found Monsieur Proust's report. Seven volumes to follow.": "A trouvé le rapport de monsieur Proust. Sept volumes suivront.",
  "Rosebud": "Rosebud",
  "Found the man in the cape. The sledge was never recovered either.": "A trouvé l'homme à la cape. Le traîneau n'a jamais été retrouvé non plus.",
  "Film Buff": "Cinéphile",
  "Five films quoted in the archives. Cinema was invented in Paris, after all.": "Cinq films cités dans les archives. Après tout, le cinéma a été inventé à Paris.",
  "Time Traveller": "Voyageur du temps",
  "Searched for a date after 1912. The banknote from 2000 was a hint.": "A cherché une date postérieure à 1912. Le billet de banque de l'an 2000 était un indice.",
  "Paparazzo": "Paparazzo",
  "Opened the Suspects gallery. Faces, at last.": "A ouvert la galerie des suspects. Des visages, enfin.",
  "Speed Reader": "Lecture rapide",
  "A chapter solved within two minutes of opening it.": "Un chapitre résolu moins de deux minutes après son ouverture.",
  "Filed Under the 17th": "Classé au 17",
  "Filed the case under the wrong night. Duroc never sleeps, but he does count.": "A classé l'affaire à la mauvaise nuit. Duroc ne dort jamais, mais il sait compter.",
  "Lamplighter": "Allumeur de réverbères",
  "Switched between the day and night editions. Paris has lit its lamps by hand since 1667.":
    "A alterné entre l'édition de jour et l'édition de nuit. Paris allume ses lanternes à la main depuis 1667.",
  "Gare du Nord": "Gare du Nord",
  "Part I closed: Lupin has a name, if not a cell.": "Première partie close : Lupin a un nom, à défaut d'une cellule.",
  "Ganimard": "Ganimard",
  "All twelve chapters. The inspector retires; you take his desk.": "Les douze chapitres. L'inspecteur prend sa retraite ; vous héritez de son bureau.",
  "Ganimard himself": "Ganimard en personne",
  "Chief Inspector": "Inspecteur principal",
  "Inspector": "Inspecteur",
  "Constable": "Gardien de la paix",
};
