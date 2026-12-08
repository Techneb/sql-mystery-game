"""L'Affaire du Ritz : le texte français du mode apprentissage, posé sur plot.py par plot.localised("fr", ...).

UTF-8 NFC, apostrophes droites, espace simple avant : ; ? ! (comme site/i18n/fr.js). Termes : docs/i18n/terms.md.
La base est en français (db_fr.py) : les valeurs que l'on tape dans une requête ('livre', 'bijoutier', 'virement',
Place Vendôme) ont la forme de cette base, et SQL_LABELS, LIKE et DISCOVERY suivent ses mots.
"""

# Les étiquettes du CASE du chapitre VII, puis chaque motif LIKE de plot.py dans les mots de la base française
# (même casse que l'anglais : le rapport du vol commence par « Saphir », donc '%saphir%' le manque comme '%sapphire%').
SQL_LABELS = {"night": "nuit", "morning": "matin", "afternoon": "après-midi", "evening": "soir"}
LIKE = {"%neighbouring%": "%voisine%", "%heard%": "%entendu%", "%know%": "%sait%", "%sapphire%": "%saphir%", "%Blue Star%": "%Larme du ciel%", "%balcony%": "%balcon%", "%porter%": "%portier%",
        "%lift%": "%ascenseur%", "%calling card%": "%carte de visite%", "%pillow%": "%oreiller%", "%thief%": "%voleur%", "%heard the lift%": "%ascenseur est parti%",
        "PAYMENT TO %": "PAIEMENT A %", "PAYMENT%": "PAIEMENT%"}

# Par chapitre, dans l'ordre des listes discovery de plot.py : ce que la requête doit montrer, et sa note.
DISCOVERY = {
 1: [dict(must_contain="18 mai", note="Duroc dit que l'ascenseur est parti à 02:10, passé minuit : le vol est classé au 18, et non au 17.")],
 2: [dict(must_contain="suite voisine", note="Le rapport : le voleur est venu de la suite voisine, la plus chère de l'étage, la nuit du 17.")],
 3: [dict(must_contain=["{plate_prefix}", "pièces anglaises"], note="Ashcombe : la plaque commençait par {plate_prefix}, et l'homme a payé en pièces anglaises."),
     dict(must_contain="livre", note="Le carnet de courses note la monnaie de chaque course : les pièces anglaises s'y écrivent 'livre'.")],
 4: [dict(note="La semaine du taxi, du 13 au 19 : une adresse revient trois fois.")],
 5: [dict(note="L'id de l'adresse."), dict(note="Ses cinq pensionnaires, dont un bijoutier.")],
 6: [dict(note="Le compte du bijoutier : {fence_account}."),
     dict(note="Ce qu'il a payé à chaque compte en mai. Leurres : le plus gros paiement isolé, le plus gros total (quatre paiements à un même compte) et un second compte payé en trois petites fois.")],
 7: [dict(note="Les quatre cases de Ganimard, comptées : la plus calme est l'après-midi (36), et non la nuit."),
     dict(note="La case la plus calme est l'après-midi (les courses à Longchamp) : trente-six télégrammes. La fiche d'Ortega, dans le dossier des Suspects, donne la lettre, R."),
     dict(note="Quatre télégrammes signés R. ce jour-là, un par case ; trois disent la même chose. Seul celui de l'après-midi est dans la case la plus calme.")],
 8: [dict(note="Le télégramme nomme sa première commande avant l'aube : {champagne}.")],
 11: [dict(note="L'ascenseur cette nuit-là : une suite a appelé à 02:05 (bas) et à 03:10 (haut), et rien entre les deux.")],
}

TEXT = {
 1: dict(
  title="La nuit du 17",
  story="*Quatre heures du matin, à la Préfecture.* **Ganimard** revient du Ritz, le col défait et l'humeur pire encore. Il laisse tomber une pile de rapports de police sur votre bureau : *tous les vols, toutes les fraudes et tous les parapluies perdus de Paris ce printemps.*\n\n*« **L'un d'eux est le nôtre**, greffier. **Marcel Duroc**, le portier de nuit, a passé toute la nuit dans le hall. Il ne dort jamais et n'oublie rien. »*",
  objective="Quel rapport est le nôtre, classé à cette date ?",
  answer_form="l'id du rapport",
  telegram="MON CHER GANIMARD STOP VOUS AVEZ TROUVE LE RAPPORT STOP LE BALCON ETAIT CHARMANT STOP J AI LAISSE MA CARTE SUR L OREILLER STOP A L"),
 2: dict(
  title="La suite voisine",
  story="**Ganimard** laisse retomber sur votre bureau le rapport que vous avez trouvé. *« Tout y est, greffier, pour qui le lit comme il faut. On ne me paie pas pour lire deux fois. »*\n\nLe Ritz a fait porter son *registre* : chaque client, chaque suite et chaque prix depuis janvier.",
  objective="Le rapport dit d'où venait le voleur. Qui y dormait cette nuit-là ?",
  answer_form="le nom du client",
  telegram="MON CHER GANIMARD STOP SA SEIGNEURIE RONFLE STOP J AI TRAVERSE DEUX FOIS SON BALCON SANS QU ELLE REMUE STOP SON VALET DORT MOINS STOP PARLEZ LUI DE MON PARDESSUS STOP A L"),
 3: dict(
  title="Une plaque dans le noir",
  story="**Sa Seigneurie**, réveillée à l'aube, est mécontente mais utile. *« Mon valet de chambre a vu l'homme »*, dit le lord, *« et j'ai rapporté à votre inspecteur ce qu'il a vu. Lisez donc, si vous doutez de la mémoire d'un pair d'Angleterre. »*\n\nLa compagnie de taxis tient un carnet de toutes ses courses. **Ganimard** veut **le taxi qui a emmené notre homme**.",
  objective="Lisez ce que le voisin a dit à Ganimard, puis trouvez le taxi.",
  answer_form="la plaque",
  telegram="MON CHER GANIMARD STOP LE TAXI SENTAIT LE CIGARE STOP LE CHAUFFEUR CONNAIT LE CHEMIN STOP IL M Y A DEJA CONDUIT STOP LISEZ SA SEMAINE STOP A L"),
 4: dict(
  title="La semaine du taxi",
  story="**Ganimard** ricane en voyant la plaque. *« Un gentleman-cambrioleur ne hèle pas les taxis, greffier. Il en garde un, avec un chauffeur payé pour oublier où il va. Mais la compagnie paie ce même chauffeur pour tout noter. »*\n\nLe carnet compte une soixantaine de courses pour ce taxi dans la semaine du vol, du 13 au 19 mai. *« Un voleur qui a un plan passe chez son receleur avant le coup. Trouvez-moi **l'adresse où ce taxi n'a cessé de retourner**. Je ne veux pas la liste. Je veux l'adresse. »*",
  objective="Où le taxi du chapitre III n'a-t-il cessé de retourner, la semaine du vol ?",
  answer_form="l'adresse",
  telegram="MON CHER GANIMARD STOP TROIS FOIS A LA MEME PORTE STOP L HABITUDE EST L ENNEMIE DE L ART STOP LA MAISON A CINQ PENSIONNAIRES ET L UN D EUX POSSEDE UNE LOUPE STOP A L"),
 5: dict(
  title="La pension de famille",
  story="L'adresse est une pension de famille : cinq pensionnaires, et une logeuse qui *n'a rien vu depuis 1889*.\n\n**Ganimard** veut le bijoutier du lot. À Paris, tous les receleurs se disent bijoutiers.",
  objective="Qui est le bijoutier à l'adresse du chapitre IV ?",
  answer_form="le nom de la personne",
  telegram="MON CHER GANIMARD STOP GRIMAUD M A PAYE BIEN ET VITE STOP IL A SON COMPTE AU CREDIT LYONNAIS STOP IL PAIE BEAUCOUP DE MONDE STOP A L"),
 6: dict(
  title="Suivez les francs",
  story="Le bijoutier a son compte au *Crédit lyonnais*, et **Ganimard** a un mandat : la banque ne cache rien. Son grand-livre porte une ligne par virement : le compte qui a payé, le compte qui a reçu, la somme et le jour.\n\n*« Un receleur paie un voleur en trois fois, greffier : une avant le coup, une pour le silence, une pour la route. La banque ne sourcille pas devant les petites sommes. Et de tous les hommes qu'il a payés ainsi en mai, **c'est le nôtre qui a touché le plus**. »*",
  objective="Parmi les comptes que le bijoutier du chapitre V a payés en trois fois en mai, lequel a reçu le plus ?",
  answer_form="le numéro du compte",
  telegram="MON CHER GANIMARD STOP EN TROIS FOIS ET LA MEILLEURE PART STOP VOUS APPRENEZ STOP J AI ACCUSE RECEPTION PAR DEPECHE DEPUIS LE BUREAU DU TELEGRAPHE DU RITZ AU PLUS CALME STOP L EMPLOYE N Y LIT RIEN STOP A L"),
 7: dict(
  title="L'heure la plus calme",
  story="Lupin a écrit qu'il avait confirmé le paiement par télégramme depuis le bureau du télégraphe du Ritz, au plus calme. Le bureau a expédié cent soixante-dix et quelques télégrammes le 18, et son employé est *trop fier pour en avoir lu un seul*.\n\n**Ganimard** ne compte pas les heures comme vous. Sa journée tient en quatre cases :\n\n| Case | De | Avant |\n| Nuit | 00:00 | 06:00 |\n| Matin | 06:00 | 12:00 |\n| Après-midi | 12:00 | 18:00 |\n| Soir | 18:00 | minuit |\n\n*« La case la plus calme est celle qui compte le moins de télégrammes, greffier. Le sien s'y trouve. Il signe d'une seule lettre, et c'est une de plus qu'il ne lui en faut. Quelle lettre ? Demandez au **Señor Ortega** : sa fiche est dans le dossier des Suspects, et le bureau entend sa plainte depuis une semaine. »*",
  objective="Trouvez le télégramme qu'il a signé au bureau du télégraphe du Ritz le 18, dans la plus calme des quatre cases de Ganimard.",
  answer_form="l'id du télégramme",
  telegram="MON CHER GANIMARD STOP VOUS AVEZ LU MA DEPECHE STOP COMME TOUJOURS MA PREMIERE COMMANDE AVANT L AUBE STOP UN HOMME D HABITUDES EST UN HOMME QUI A UN NUMERO DE CHAMBRE STOP A L"),
 8: dict(
  title="La première commande avant l'aube",
  story="**Ganimard** lit à voix haute le télégramme que vous avez trouvé au chapitre VII : *« comme toujours ma première commande avant l'aube »*. Il nomme aussi la boisson.\n\n*« Un homme d'habitudes est un homme qui a un numéro de chambre, greffier. Et avant l'aube, à mon âge, cela veut dire avant six heures. »*",
  objective="Le télégramme du chapitre VII décrit une habitude. Qui avait cette habitude, le 18 ?",
  answer_form="le nom du client",
  telegram="MON CHER GANIMARD STOP GARE DU NORD NEUF HEURES QUINZE STOP NE SOYEZ PAS EN RETARD STOP LA LARME DU CIEL ENVOIE SES AMITIES DE LONDRES STOP CHAPITRE IX SI VOUS OSEZ STOP A L"),
 9: dict(
  title="La malle",
  story="**Ganimard** est rentré retrouver son chat : son prisonnier est sorti du *Dépôt* le 21, et le gendarme qui l'avait emmené reste introuvable. *Vous, vous n'êtes pas rentré.*\n\nLa Larme du ciel *« envoie ses amitiés de Londres »*. Le rapide de Calais a quitté la Gare du Nord le 19, et le pair d'Angleterre du chapitre II était à bord avec son valet de chambre, **Bertram Hobbs**, sa femme de chambre, **Ada Pringle**, et ses malles. Chacun des trois avait son billet. La *Compagnie du Nord* inscrit chaque malle sous un nom de propriétaire et un numéro de billet, et personne ne vérifie que les deux concordent.",
  objective="Parmi les malles étiquetées au nom du voisin, trouvez celle qui a voyagé avec le billet de quelqu'un d'étranger à sa maison.",
  answer_form="le numéro de la malle",
  telegram="MON CHER GREFFIER STOP SA SEIGNEURIE A PASSE LA PIERRE A LA DOUANE LA CONSCIENCE TRANQUILLE STOP LE BILLET A ETE ACHETE PAR UN HABITUE STOP VOUS NE NOUS AVEZ JAMAIS VUS ENSEMBLE STOP A L"),
 10: dict(
  title="Jamais vus ensemble",
  construct="Auto-jointure",
  story="Le billet que personne ne détenait dans la maison de Sa Seigneurie a été payé comptant. L'employé du guichet ne se rappelle que *« un habitué, monsieur, anglais, excellent pardessus »*, ce qui décrit la moitié du deuxième étage du Ritz.\n\nParmi les habitués figurent la **Señora de Almagro**, **M. Sernine** et le gentleman du chapitre VIII. Il vous vient *un soupçon digne du théâtre* : **deux noms, un seul homme**. Et un seul homme ne peut pas dormir dans deux suites la même nuit.",
  objective="Trouvez l'habitué (six séjours ou plus) qui n'a jamais dormi au Ritz la même nuit que le gentleman du chapitre VIII.",
  answer_form="le nom du client",
  telegram="MON CHER GREFFIER STOP BLAKENEY LES SEMAINES IMPAIRES GREY LES SEMAINES PAIRES STOP LE CONCIERGE N A RIEN REMARQUE STOP LA NUIT DU 17 MA SUITE A ETE TRES SILENCIEUSE PENDANT UNE HEURE STOP A L"),
 11: dict(
  title="Le silence",
  story="**Ganimard** est de retour à son bureau et veut savoir **qui était hors de sa suite quand le saphir a disparu**. Une suite du Ritz n'est jamais tout à fait silencieuse la nuit : le liftier note chaque appel, le service d'étage chaque commande, et le bureau du télégraphe chaque télégramme porté au compte d'une suite.\n\nMis côte à côte, les trois cahiers montrent une suite du deuxième étage qui se tait pendant une heure, vers le moment où le portier a entendu l'ascenseur, à 02:10. Elle n'est pas la seule suite silencieuse. **M. Velmont** peint la nuit, dans son atelier, et ne rentre souvent au Ritz qu'à l'aube.",
  objective="Quelle suite s'est tue la nuit du vol ?",
  answer_form="le numéro de la suite",
  telegram="MON CHER GREFFIER STOP UNE HEURE ET CINQ MINUTES STOP LE BALCON LA PIERRE LE TAXI LE BIJOUTIER ET RETOUR POUR LE CHAMPAGNE STOP ET LES QUARANTE MILLE FRANCS STOP OU CROYEZ VOUS QU ILS SONT ALLES STOP A L"),
 12: dict(
  title="Suivez l'argent",
  story="Les quarante mille francs ne sont pas restés sur le compte écran du chapitre VI. Ils ont continué, par des comptes écrans dans trois autres banques, jusqu'en juin. Ce que sait **Ganimard** :\n\n| La route | |\n| Départ | du compte écran du chapitre VI, quarante mille francs |\n| Premier mouvement | le 20 mai, puis tous les trois jours environ |\n| À chaque porte | deux pour cent restent : le compte suivant reçoit quatre-vingt-dix-huit |\n| Une porte | a été payée en deux moitiés, le même jour |\n| Portes | sept |\n\nSuivez les quatre-vingt-dix-huit pour cent, et eux seuls, et **lisez le nom sur le dernier compte**. Ganimard n'aimera pas ça.",
  objective="Suivez les quatre-vingt-dix-huit pour cent depuis le compte du chapitre VI, sur sept portes. À qui est le dernier compte ?",
  answer_form="le nom de la personne",
  telegram="MON CHER GANIMARD STOP L ASSURANCE PAIE TROIS CENT MILLE POUR UNE PIERRE QUI EN VAUT QUARANTE MILLE STOP L ARITHMETIQUE EST LE PLUS GRAND DES CRIMES STOP A L"),
}

BOARD = {
 1: "Rapport de police", 2: "Le voisin", 3: "Plaque du taxi", 4: "Adresse du receleur", 5: "Le receleur",
 6: "Compte écran", 7: "Télégramme de Lupin", 8: "Nom d'emprunt de Lupin", 9: "La malle", 10: "Second nom d'emprunt",
 11: "Suite silencieuse", 12: "Où est allé l'argent",
}

STEP1 = dict(
  board="Date du vol", answer_form="la date",
  objective="M. Duroc sait quelle nuit. À quelle date le vol est-il classé ?",
  where="Lisez ce que le portier de nuit a dit à la police dans `interview`. Il dit à quelle heure l'ascenseur est parti. À quelle date cette heure appartient-elle ?")

WHERE = {
 1: "Vous avez la date. Cherchez maintenant dans `police_report` : le lieu, le type de délit et cette date ne laissent qu'un rapport.",
 2: "Relisez le rapport de vol du chapitre I : il décrit la suite d'où venait le voleur. `hotel_register` dit qui a dormi dans chaque suite, quelles nuits et à quel prix. Un client a dormi dans une suite une nuit donnée s'il est arrivé cette nuit-là ou avant, et reparti après.",
 3: "Lisez ce que le voisin a dit à Ganimard dans `interview` : son valet de chambre a vu une partie de la plaque et la façon dont l'homme a payé. `cab_ride` a une colonne pour chacun de ces faits, et une pour la date.",
 4: "Prenez la plaque du chapitre III et listez toutes les courses de ce taxi cette semaine-là. Une adresse de destination revient sans cesse : comptez donc les courses par adresse.",
 5: "L'adresse du chapitre IV a son propre id dans `address`. `person` y renvoie : l'une des personnes qui y habitent exerce un métier qui convient.",
 6: "Partez du compte du bijoutier dans `bank_account`, puis de ses paiements de mai dans `bank_transaction`. « En trois fois » veut dire trois paiements au même compte : groupez donc par le compte qui les a reçus.",
 7: "Avant de choisir une case, comptez les télégrammes du Ritz du 18 dans chacune des quatre cases de Ganimard, avec CASE WHEN dans un GROUP BY. La case la plus calme n'est pas celle que la plupart des gens devinent. La fiche d'un suspect donne la lettre de la signature.",
 8: "Relisez le télégramme du chapitre VII : il nomme une boisson et une habitude. Le télégramme est tout en majuscules, mais `room_service` écrit la boisson en lettres ordinaires. Numérotez les commandes du 18 de chaque suite par heure, et cherchez une suite dont la première commande correspond. Le registre nomme son client.",
 9: "Mettez chaque malle du voisin à côté du billet avec lequel elle a voyagé et du nom du titulaire de ce billet. Demandez-vous ensuite qui fait partie de sa maison et qui n'en fait pas partie.",
 10: "Trouvez d'abord les habitués, les clients qui comptent six séjours ou plus. Deux séjours partagent une nuit quand chacun commence avant que l'autre finisse : joignez donc `hotel_register` à elle-même sur cette condition.",
 11: "Une suite peut faire du bruit dans trois cahiers : l'ascenseur, le service d'étage et les télégrammes. Réunissez les événements de cette nuit-là, pris dans les trois, en une seule liste, puis mesurez avec LAG le temps écoulé, pour chaque suite, depuis son événement précédent.",
 12: "Partez du compte du chapitre VI. À chaque étape, suivez le seul virement qui vaut 98 pour cent du précédent. Certains virements sont payés en plusieurs fois : additionnez-les d'abord par paire de comptes. WITH RECURSIVE répète l'étape.",
}

EXPLAIN = {
 8: "Classez les commandes du 18 de chaque suite par heure : la sienne est la suite dont la PREMIÈRE commande est le champagne, avant six heures (Ortega en a bu aussi cette nuit-là, mais après un café). Le registre nomme le client de cette suite.",
 9: "Mettez chaque malle d'Ashcombe à côté du billet avec lequel elle a voyagé et du nom du titulaire de ce billet, puis gardez celle dont le titulaire n'est ni Sa Seigneurie, ni son valet de chambre, ni sa femme de chambre : le gentleman inconnu qui a payé comptant.",
 10: "Les habitués comptent six séjours ou plus. Deux séjours partagent une nuit quand chacun commence avant que l'autre finisse ; gardez l'habitué qui n'en partage aucune avec Blakeney. Almagro et Sernine en partagent une avec lui (le 11 janvier, et la semaine du vol) : il reste donc un seul nom, le même homme sous deux noms.",
 11: "Fusionnez les trois cahiers de la nuit en une seule liste de (suite, heure) ; LAG donne à chaque événement le précédent de la même suite. La suite silencieuse a un événement à 02:10 au plus tard, quand le portier a entendu l'ascenseur, puis plus rien jusqu'à 03:10 ou après, une heure plus tard. La suite de Velmont reste silencieuse plus longtemps, de 02:30 à 05:55, mais seulement après l'ascenseur que le portier a entendu.",
 12: "Additionnez les virements de chaque compte vers chaque contrepartie après le vol (une étape a été payée en deux moitiés). À partir des {chain_amount} francs du compte écran, ne suivez que le virement qui vaut 98 pour cent du précédent, au franc près (l'autre affaire qu'un compte écran a traitée ce jour-là s'écarte d'elle-même), sur sept étapes, puis lisez le titulaire.",
}

HOWTO = {
 1: ["L'histoire nomme un seul témoin, le portier de nuit Marcel Duroc. Lisez sa déposition dans `interview` avant de toucher aux rapports.",
     "Il a entendu l'ascenseur à deux heures dix. Passé minuit, c'est déjà le lendemain : le vol est donc classé au 18 mai, et non au 17 du titre du chapitre.",
     "Dans `police_report`, filtrez sur trois colonnes à la fois avec WHERE et AND : le lieu (le Ritz), le type (un vol) et cette date. Il reste une ligne, et son id est la réponse.",
     "LIKE sur les mots de l'histoire (saphir, balcon, la carte de visite) est le piège. Chaque mot figure aussi dans d'autres rapports, et même parmi les vols du Ritz chacun en trouve au moins un autre, classé au 17 ou au 19. Seule la date les départage."],
 2: ["Lisez la description du rapport de vol du chapitre I. Elle dit que le voleur est venu par le balcon de la suite voisine, la plus chère de l'étage, et que l'ascenseur est parti à 02:10 : la nuit du 17 au 18.",
     "`hotel_register` a une ligne par séjour. Gardez le deuxième étage et les séjours qui couvrent cette nuit : arrivée le 17 au plus tard, départ après le 17. Il reste sept séjours.",
     "Triez-les par prix, le plus élevé d'abord (ORDER BY price DESC), et gardez la première ligne avec LIMIT 1. Son client est la réponse.",
     "Le piège est de trier par prix sans les dates. Le registre commence en janvier, et les séjours les plus chers de cet étage ont eu lieu d'autres mois, sous d'autres noms."],
 3: ["Sa Seigneurie a raconté à Ganimard ce que son valet de chambre a vu. Sa déposition est dans `interview`, sous son propre nom : le valet a vu le début de la plaque, et l'homme a payé le chauffeur en pièces anglaises.",
     "`cab_ride` a une colonne pour chaque fait : `plate`, `currency` et `date`. SELECT DISTINCT currency montre que les pièces anglaises s'y écrivent 'livre'.",
     "LIKE avec un % après le début connu retient toutes les plaques qui commencent ainsi. Ajoutez le 18 et la monnaie : il reste un taxi.",
     "Chaque condition ferme un piège. Le motif seul correspond à des dizaines de taxis et à quelque quatre mille courses. Sans la date, une centaine de ces courses ont été payées en livres, dont six le 17. Et le 18, un second taxi part de la place que nomme le valet, à 02:30, payé en francs."],
 4: ["Partez de la plaque trouvée au chapitre III et de la semaine que donne l'histoire, du 13 au 19 mai (BETWEEN sur `date`).",
     "Ce taxi a fait une soixantaine de courses cette semaine-là, trop pour les lire une à une. GROUP BY dropoff réunit les courses vers une même adresse, et COUNT(*) les compte.",
     "Gardez les groupes avec HAVING COUNT(*) >= 3 (ou triez par ce nombre, comme la première requête ci-dessous) : une adresse revient trois fois, deux autres deux fois. C'est la porte du receleur.",
     "Le piège est la course de la nuit du vol. Cette nuit-là, le taxi dépose son homme à Montmartre, sans nom de rue. Les trois visites au receleur ont lieu de jour, le 13, le 14 et le 16, avant le coup."],
 5: ["L'adresse du chapitre IV a sa propre ligne dans `address`, séparée en un numéro et une rue. Cette ligne a un id.",
     "`person` ne contient pas de rue, seulement `address_id`. Un JOIN de `person` vers `address` ON person.address_id = address.id liste les cinq pensionnaires promis par l'histoire.",
     "L'un d'eux déclare le métier que Ganimard attend d'un receleur : occupation = 'bijoutier'. Le nom de ce pensionnaire est la réponse.",
     "Une sous-requête fait le même travail : trouvez d'abord l'id de l'adresse, puis les personnes dont address_id lui est égal. Les deux premières requêtes ci-dessous prennent ce chemin."],
 6: ["Le bijoutier du chapitre V a un compte dans `bank_account`, relié à lui par `person_id`.",
     "Ses paiements sont les lignes de `bank_transaction` dont account_id est ce compte ; le compte payé est `counterparty_id`. Gardez mai, du 1er au 31. La solution joint les trois tables en une seule requête ; trouver d'abord son numéro de compte, comme les requêtes ci-dessous, marche aussi.",
     "« En trois fois » veut dire trois paiements au même compte : GROUP BY counterparty_id, puis HAVING COUNT(*) = 3.",
     "Deux comptes ont été payés ainsi. Celui « qui a touché le plus » a le total le plus élevé, d'où ORDER BY SUM(amount) DESC LIMIT 1.",
     "Sans ce décompte de trois, on tombe sur un leurre : le plus gros paiement isolé est un seul virement, et le plus gros total de mai tient en quatre paiements à un autre compte."],
 7: ["Le télégramme de Lupin au chapitre VI dit qu'il a télégraphié depuis le bureau du Ritz « au plus calme ». L'histoire dit ce que calme veut dire : des quatre cases de Ganimard, celle qui compte le moins de télégrammes du Ritz le 18.",
     "L'heure de chaque télégramme est dans `telegram.time`. CASE WHEN transforme une heure en sa case : avant 06:00 la nuit, avant 12:00 le matin, avant 18:00 l'après-midi, sinon le soir. Les WHEN sont essayés dans l'ordre : un télégramme de 09:30 échoue au premier test et tombe dans le matin.",
     "GROUP BY sur cette case et COUNT(*) donnent quatre nombres, un par case. Lisez-les avant de deviner. La nuit est chargée, et c'est l'après-midi qui compte le moins de télégrammes, parce que Paris était aux courses à Longchamp.",
     "La fiche d'Ortega, dans le dossier des Suspects, donne la lettre de Lupin, R. Quatre télégrammes du Ritz ont été signés R. ce jour-là, un dans chaque case, et trois d'entre eux disent la même chose : le texte ne peut donc pas vous dire lequel est le sien.",
     "Gardez le télégramme signé R. qui se trouve dans la case la plus calme, l'après-midi. Son id est la réponse. Parier qu'« un voleur télégraphie la nuit » fait choisir le télégramme R. de la nuit, qui n'est pas le sien."],
 8: ["Le télégramme du chapitre VII dit « comme toujours ma première commande avant l'aube » et nomme un champagne. Ganimard ajoute qu'avant l'aube veut dire avant six heures.",
     "`room_service` contient toutes les commandes du 18 avec leur suite et leur heure. « Première commande » désigne la commande la plus matinale de chaque suite. RANK() OVER (PARTITION BY suite ORDER BY time) numérote les commandes de chaque suite à partir de 1 et repart de 1 pour la suite suivante.",
     "Gardez les lignes de rang 1 dont l'article est ce champagne (le registre l'écrit en lettres ordinaires, pas tout en majuscules comme le télégramme) et dont l'heure précède 06:00. Il reste une suite.",
     "Le service d'étage connaît les suites, pas les noms. `hotel_register` dit qui dormait dans cette suite du deuxième étage la nuit du 18 (arrivée le 18 au plus tard, départ après le 18). Ce client est la réponse.",
     "Le rang ferme deux pièges qui mènent à la même mauvaise suite, celle d'Ortega. Il a bu le même champagne avant l'aube, plus tôt que tout le monde, mais après un café : pour lui c'était la deuxième commande, elle n'a donc pas le rang 1."],
 9: ["`luggage` liste chaque malle avec le nom porté sur son étiquette (`owner_name`) et le billet avec lequel elle a voyagé (`ticket_id`). Gardez les malles étiquetées au nom du voisin du chapitre II : il y en a huit.",
     "Joignez chaque malle à `train_ticket` sur ticket_id, puis le billet à `person` sur person_id, pour lire le nom du titulaire du billet.",
     "Sa maison compte trois personnes : Sa Seigneurie, son valet de chambre et sa femme de chambre, nommés dans l'histoire. NOT IN les écarte, et il reste une malle : elle a voyagé avec le billet d'un étranger à la maison.",
     "Une malle seule sur son billet, ou un titulaire vu une seule fois, cela paraît louche mais ne prouve rien : la malle de la femme de chambre voyage seule sur son propre billet, si bien que chacun de ces raccourcis renvoie deux malles. C'est le nom du titulaire qu'il faut vérifier."],
 10: ["Le télégramme du chapitre IX dit qu'un habitué a acheté le billet. Les habitués comptent six séjours ou plus : GROUP BY guest_name HAVING COUNT(*) >= 6 dans `hotel_register`. Cela fait une centaine de noms.",
      "Deux séjours partagent une nuit quand chacun commence avant que l'autre finisse : a.checkin < b.checkout AND b.checkin < a.checkout. Joindre le registre aux séjours du gentleman du chapitre VIII avec cette règle liste tous ceux qui ont dormi au Ritz une nuit où il y était.",
      "Gardez les habitués absents de cette liste (un LEFT JOIN avec IS NULL, ou NOT IN). Almagro et Sernine l'ont chacun croisé au moins une fois : il reste donc un seul habitué, le même homme sous un second nom.",
      "Sa suite, son prix ou la durée de ses séjours ne mènent nulle part : sa suite a eu d'autres clients avant mai, personne d'autre ne paie son prix, et son rythme de six nuits désigne un inconnu. Le second nom n'apparaît que par des dates qui ne se chevauchent jamais."],
 11: ["Le portier a entendu l'ascenseur à 02:10. L'histoire dit qu'une suite du deuxième étage s'est tue pendant une heure vers ce moment-là, dans tous les cahiers.",
      "Trois cahiers enregistrent le bruit d'une suite la nuit : `lift_log`, `room_service` et `telegram` (les télégrammes portés au compte d'une suite). UNION ALL empile leurs paires (suite, heure) en une seule liste pour le 18 avant 06:00.",
      "LAG(time) OVER (PARTITION BY suite ORDER BY time) place chaque événement à côté du précédent de la même suite. Le temps entre les deux est le silence de cette suite.",
      "Un silence qui se contente de couvrir 02:10 ne suffit pas : l'ascenseur a fait une tournée de l'étage à 01:30 et une autre à 02:20, si bien que chaque suite de l'étage en a un. Gardez le silence qui commence à 02:10 au plus tard et dure jusqu'à 03:10 ou après, une heure après l'ascenseur que le portier a entendu. Il reste une suite ; le cahier de l'ascenseur (la première requête ci-dessous) montre qu'elle a appelé à 02:05 puis à 03:10.",
      "Le plus long silence est un piège : la suite de Velmont se tait plus longtemps, mais son silence commence après le passage de l'ascenseur, pendant qu'il peignait. Compter les appels d'ascenseur en est un autre : une seconde suite n'a appelé que deux fois cette nuit-là, à 01:30 et à 02:20, à cinquante minutes d'écart. Et une suite peut se taire côté ascenseur pendant qu'elle commande un souper ou envoie un télégramme : voilà pourquoi on empile les trois cahiers avant de mesurer."],
 12: ["Partez du compte écran du chapitre VI et de ses quarante mille francs, comme le dit le tableau de l'histoire.",
      "Une porte a été payée en deux moitiés : additionnez donc d'abord les virements par paire de comptes, avec GROUP BY account_id, counterparty_id et SUM(amount), sur les lignes dont le `type` est 'virement', à partir du jour du vol.",
      "WITH RECURSIVE répète une étape. La première ligne est le compte écran ; chaque ligne suivante est le virement sorti du compte courant qui vaut 98 pour cent de la somme courante, à un franc près (ABS(amount - previous * 0.98) <= 1).",
      "Arrêtez-vous à la septième porte (hop = 7), puis joignez ce compte à `bank_account` et à `person` pour lire le nom de son titulaire.",
      "D'autres gros virements circulent pendant les mêmes semaines, et un compte de la route paie quelqu'un d'autre le même jour : suivre le plus gros virement, ou n'importe quel compte au-dessus d'une certaine somme, mène ailleurs. La règle des 98 pour cent, à un franc près, est celle qui reste sur la route."],
}

# Keys are plot.CAST's names; meet, cleared and nationality stay plot.py's.
CAST = {
 "Lord Ashcombe": dict(
  bio="Pair d'Angleterre. Collectionne les pendules et les griefs.",
  notes=[[3, "Était à l'Opéra jusqu'à une heure, endormi au Ritz avant deux heures. Son valet de chambre a vu un homme en pardessus anglais sortir par la porte de service."],
         [9, "Parti pour Londres par le rapide de Calais du 19, avec ses malles."],
         [10, "A passé la Larme du ciel à la douane la conscience tranquille, dans une malle qu'il n'a jamais faite."]]),
 "Paul Sernine": dict(
  bio="Rentier. Personne ne l'a jamais vu payer quoi que ce soit.",
  notes=[[10, "Habitué du Ritz depuis janvier."],
         [11, "A dormi au Ritz la nuit du 11 janvier, comme Mr. Blakeney."]]),
 "Horace Velmont": dict(
  bio="Portraitiste mondain. Peint surtout la nuit.",
  notes=[[11, "Rarement dans sa suite une fois la nuit tombée."],
         [12, "Sorti de 02:30 à 05:55 la nuit du vol, pour peindre la femme du préfet. Le préfet le confirme, deux fois."]]),
 "Raul Ortega": dict(
  bio="Magnat du bétail. Signe tout d'un paraphe et d'un R.",
  notes=[[7, "Se plaint que le bureau du télégraphe du Ritz confonde sans cesse ses télégrammes avec ceux d'un autre client, qui signe aussi R."],
         [8, "A télégraphié à Buenos Aires depuis le bureau du Ritz à 06:20 le 18 : le matin, à l'horloge de Ganimard."],
         [9, "Boit du champagne avant l'aube, mais seulement après son café."]]),
 "Ines de Almagro": dict(
  bio="Veuve. Ne voyage jamais sans sa femme de chambre.",
  notes=[[10, "Habituée du Ritz depuis janvier, jamais sans sa femme de chambre."],
         [11, "A dormi au Ritz la nuit du 11 janvier, comme Mr. Blakeney."]]),
 "Rupert Blakeney": dict(
  bio="Gentleman oisif, de Bath.",
  notes=[[9, "Sa première commande avant l'aube, le 18 : du champagne, comme toujours."],
         [10, "Porte un excellent pardessus, de ceux dont un employé de guichet se souvient."],
         [11, "Au Ritz une semaine sur deux depuis janvier, jamais les mêmes nuits que Mr. Grey."],
         [12, "Sa suite est restée silencieuse de 02:05 à 03:10 la nuit du vol."]]),
}

# Keys stay plot.py's normalised English names.
WRONG_SUSPECTS = {
  "paul sernine": "Une anagramme, Ganimard ? Lupin est vaniteux, pas stupide. Sernine est relâché avec des excuses.",
  "horace velmont": "Velmont est sorti après l'ascenseur que le portier a entendu, pour peindre la femme du préfet jusqu'à l'aube. Le préfet le confirme, deux fois.",
  "raul ortega": "Le Señor Ortega produit un reçu pour le champagne et un avocat pour tout le reste.",
  "ines almagro": "La Señora s'évanouit. Sa femme de chambre, non. Ni l'une ni l'autre n'est Lupin.",
  "ashcombe": "Vous arrêtez le pair d'Angleterre de la suite voisine. C'est le cousin du préfet. Fâcheux.",
  "arsene lupin": "Oui. Sous quel nom ? Toute la question est là.",
  "grey": "Mr. Grey a quitté l'hôtel ce matin. Le concierge en est certain : Mr. Grey lui a laissé un pourboire.",
  "ganimard": "L'inspecteur lit votre note, ôte son chapeau et le remet. « Dehors. »",
}
WRONG_DEFAULT = [
  "Ganimard lit votre note deux fois et allume sa pipe. « Non. »",
  "Le greffier qui vous a précédé a été renvoyé pour moins que cela. Recommencez.",
  "Pas cela, mon petit. Retournez aux données.",
]

ENDINGS = dict(
  part1="Gare du Nord, 20 mai, 09:10. **Ganimard** est en avance : *Lupin l'avait prié de ne pas être en retard.* Sa main s'abat sur l'épaule de **{lupin_alias}, Esq.**\n\n*« Monsieur {lupin_alias}. Vous êtes en état d'arrestation. »*\n\nLe gentleman sourit. *« Enchanté, inspecteur. »* Il laisse l'inspecteur lui prendre des mains le petit écrin de velours. Ganimard l'ouvre. *Il est vide.*\n\nUn gendarme emmène le prisonnier, menottes aux poignets, toujours souriant. Derrière eux, le rapide de Calais s'ébranle, un jour après la Larme du ciel : *elle a traversé hier, dans une malle.*",
  part2="La **Comtesse** reçoit **Ganimard** dans sa suite ; la pierre, lui rappelle-t-elle, était assurée pour trois cent mille francs. Elle propose du thé. Ganimard refuse, *ce qui est une première*, et pose le grand-livre de la banque sur son bureau : vendue quarante mille, assurée pour trois cent mille.\n\n*« De l'arithmétique, inspecteur. »*\n\n*« Madame la Comtesse, vous êtes en état d'arrestation. »* Le bijoutier n'a rien acheté : les quarante mille étaient à elle, envoyés par sept portes pour revenir sous l'apparence d'une vente. Elle demande ses fourrures. On vous donne de l'avancement : un bureau avec une fenêtre. **Lupin**, à Londres, envoie un télégramme.",
)

# Réponses aux mauvaises réponses prévisibles (plot.MISSES) : par question, id -> réplique de Ganimard.
MISSES = {
 "1step": {
  "decoy_date": "Cette date figure sur un rapport qui contient les bons mots, greffier, mais ce n'est pas la bonne nuit. M. Duroc y était : lisez-le.",
  "hour": "C'est une heure, greffier. À quelle date appartient-elle ?"},
 1: {
  "other_day": "Un vol au Ritz, greffier, classé à une autre date. Vous avez la date : tenez-vous-y.",
  "not_theft": "Classé au Ritz à cette date, greffier, et l'on n'y a rien volé. Regardez le type de délit.",
  "elsewhere": "Un vol classé à cette date, greffier, mais ailleurs dans Paris. Le nôtre a eu lieu au Ritz.",
  "date_again": "C'est la date, greffier. Maintenant, le rapport classé à cette date."},
 2: {
  "no_night": "Personne n'a payé plus cher à cet étage, greffier, mais quand ? Le registre remonte à janvier, et il n'a fallu qu'une nuit au voleur.",
  "victim": "Madame est la victime, greffier. Le rapport dit d'où venait le voleur : relisez-le.",
  "same_night": "À cet étage cette nuit-là, greffier, et pas tout seul. Le rapport en dit plus long sur la suite.",
  "wrong_floor": "Le lit le plus cher de la maison cette nuit-là, greffier, et au mauvais étage. Relisez le rapport."},
 3: {
  "other_start": "Payé comme le valet l'a vu, greffier, et pris sur la place. Mais il a lu aussi le début de la plaque.",
  "francs": "La bonne place et le bon début, greffier, et ce n'est toujours pas son taxi. Le valet a remarqué autre chose.",
  "opera": "Ce taxi est parti de l'Opéra, greffier. Relisez où se tenait le valet.",
  "eve": "Payé comme le valet l'a vu, avec le bon début, greffier, mais le mauvais jour. La date est la première fiche de votre tableau.",
  "prefix": "C'est le début de la plaque, greffier. Je veux la suite."},
 4: {
  "night_ride": "C'est là que le taxi est allé cette seule nuit, greffier. J'ai demandé où il n'a cessé de retourner toute la semaine.",
  "twice": "Le taxi y est allé, greffier, mais pas assez souvent pour parler d'habitude. Comptez les courses.",
  "pickup": "C'est là que montaient les clients, greffier. J'ai demandé où l'un d'eux ne cessait de descendre.",
  "plate": "C'est le taxi, greffier. Où n'a-t-il cessé de retourner ?"},
 5: {
  "housemate": "Cette personne loge à la même porte, greffier, mais regardez son métier. J'ai demandé le bijoutier.",
  "trade": "Le métier, je le connais, greffier. Je veux le nom."},
 6: {
  "biggest_one": "Le plus gros paiement d'un seul coup, greffier. J'ai dit en trois fois.",
  "biggest_total": "Le plus d'argent de tous, greffier, mais comptez les paiements.",
  "small_three": "En trois fois, greffier, mais de petites sommes. Parmi ceux qu'il a payés en trois fois, lequel a reçu le plus ?",
  "own": "C'est son propre compte, greffier. J'ai demandé où est allé l'argent.",
  "wires": "Un numéro pris dans un télégramme, greffier ? La banque tient un grand livre. Servez-vous-en."},
 7: {
  "wrong_box": "Vous avez choisi la case avant de compter, greffier. Quatre cases : laquelle est la plus calme ?"},
 8: {
  "not_first": "Il en a bu avant l'aube, greffier. Était-ce sa première commande ? Le télégramme dit la première.",
  "bottle": "C'est la bouteille, greffier. Qui l'a commandée ?"},
 9: {
  "household": "Cette malle a voyagé avec le billet de son propre domestique, greffier. Un valet ou une femme de chambre, c'est sa maison.",
  "own_ticket": "Sa malle avec son propre billet, greffier. Rien d'étrange à cela."},
 10: {
  "himself": "Il ne s'est jamais croisé lui-même dans le couloir, greffier, je vous l'accorde. Je veux l'autre homme.",
  "crossed_once": "Un habitué, greffier, et presque un inconnu pour lui. Mais une fois, ce n'est pas jamais.",
  "six_nights": "Six nuits, greffier ? J'ai dit six séjours."},
 11: {
  "lift_only": "Calme du côté de l'ascenseur, greffier. Mais l'ascenseur n'est qu'un cahier sur trois.",
  "late_silence": "Un long silence, greffier, mais pas à l'heure de notre voleur. Quand le portier a-t-il entendu l'ascenseur ?",
  "robbed": "Le voleur est passé par là, greffier. J'ai demandé quelle suite s'est tue."},
 12: {
  "big_transfer": "Un gros virement, greffier, mais sur la mauvaise route. Suivez les quatre-vingt-dix-huit pour cent, porte après porte.",
  "sender": "Il a envoyé l'argent, greffier. Il ne l'a pas gardé. À qui est le dernier compte ?",
  "jeweller": "Le bijoutier a versé l'argent, greffier. Suivez où il est allé ensuite."},
}
