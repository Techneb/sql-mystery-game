"""L'Affaire du Ritz : le texte français de la base (generate_db.translate_db), posé sur la base anglaise du seed 1912.

UTF-8 NFC, apostrophes droites, espace simple avant : ; ? ! (pas d'espace insécable dans les données). Termes et
valeurs : docs/i18n/terms.md, sections 4 à 6. Les plaques, heures, numéros de malle, ids et sommes ne changent pas.
Les noms prennent leurs accents (Raúl Ortega, Inés de Almagro) : site/suspects.js replie les accents avant de les
chercher dans les résultats.
"""
import generate_db as g
import plot

# --- noms : accents seulement, mot par mot
ACCENTS = {"Guenievre": "Guenièvre", "Seli": "Séli", "Leodagan": "Léodagan", "Carmelide": "Carmélide", "Pere": "Père",
           "Rene": "René", "Melies": "Méliès", "Lumiere": "Lumière", "Dantes": "Dantès", "Obelix": "Obélix",
           "Soze": "Söze", "Senor": "Señor", "Raul": "Raúl", "Ines": "Inés"}


def accent(name):
    return " ".join(ACCENTS.get(w, w) for w in name.split(" "))


WITNESSES = {"a chambermaid": "une femme de chambre", "a passer-by": "un passant", "the night cook": "le cuisinier de nuit",
             "a flower seller": "une fleuriste", "a cab driver": "un chauffeur de taxi"}
PLANTED = [c[1] for c in g.CAST_PERSONS] + ["Ernest Grimaud", "Bertram Hobbs", "Ada Pringle", "Hippolyte Morand",
           "Firmin Lagarde"] + plot.COMPETE_FENCE_NAMES + plot.COMPETE_TENANT_NAMES
NAMES = {n: accent(n) for n in g.GUESTS + PLANTED + ["%s %s" % (f, l) for f in g.FIRST for l in g.LAST]}
NAMES["Unknown gentleman (paid cash)"] = "Gentleman inconnu (payé comptant)"
INITIALS = {s: s for s in [ch + "." for ch in "BCDEFGHJKLMNPRSTVW"] + ["A. L.", "A. Brissac", "J. Faure", "L. Dumesnil", "P. Lacombe"]}

# --- lieux et rues de Paris
PLACES = {"Place Vendome": "Place Vendôme", "Opera": "Opéra", "Champs-Elysees": "Champs-Élysées",
          "Hotel Ritz": "Hôtel Ritz", "Hotel Meurice": "Hôtel Meurice", "Grand Hotel": "Grand Hôtel"}
PLACES = {p: PLACES.get(p, p) for p in g.PLACES + list(PLACES)}
STREETS = {"rue Saint-Honore": "rue Saint-Honoré", "rue du Faubourg Saint-Honore": "rue du Faubourg-Saint-Honoré",
           "rue Lafayette": "rue La Fayette"}
STREETS = {s: STREETS.get(s, s) for s in g.STREETS}
DROPOFFS = dict(PLACES, **{"%d %s" % (n, en): "%d %s" % (n, fr) for n in range(1, 200) for en, fr in STREETS.items()})
OFFICES = {"Ritz": "Ritz", "Central": "Central", "Bourse": "Bourse", "Gare du Nord": "Gare du Nord", "Opera": "Opéra"}
RECIPIENTS = {
    "Ritz, London": "Ritz, Londres", "Charvet, Place Vendome": "Charvet, Place Vendôme", "Halles, Pavillon 9": "Halles, Pavillon 9",
    "Mme Duroc, Pantin": "Mme Duroc, Pantin", "Hotel de Paris, Monte Carlo": "Hôtel de Paris, Monte-Carlo",
    "Savoy, London": "Savoy, Londres", "Credit Lyonnais, Lyon": "Crédit lyonnais, Lyon", "Gare de Lyon, Paris": "Gare de Lyon, Paris",
    "Negresco, Nice": "Negresco, Nice", "Adlon, Berlin": "Adlon, Berlin", "Waldorf-Astoria, New York": "Waldorf-Astoria, New York",
    "Le Figaro, Paris": "Le Figaro, Paris", "Maxim's, Paris": "Maxim's, Paris", "Opera, Vienna": "Opéra, Vienne",
    "Poste restante, Paris": "Poste restante, Paris", "Estancia Ortega, Buenos Aires": "Estancia Ortega, Buenos Aires",
    "Lazard Freres, London": "Lazard Frères, Londres", "Banque Mirabaud, Geneva": "Banque Mirabaud, Genève",
    "Rothschild, Vienna": "Rothschild, Vienne", "To the curious clerk": "Au greffier curieux"}

REPORTS = {
    # le vol, ses leurres et les rapports du Meurice
    "A sapphire known as the Blue Star was taken from the second-floor suite of the Comtesse de Cagliostro. At 02:10 the night porter Marcel Duroc heard the lift. The thief came over the balcony of the neighbouring suite, the most expensive one on the floor. A calling card signed A. L. on the pillow.":
        "Un saphir dit la Larme du ciel a été dérobé dans la suite de la Comtesse de Cagliostro, au deuxième étage. Le portier de nuit Marcel Duroc dit que l'ascenseur est parti à 02:10. Le voleur est venu par le balcon de la suite voisine, la plus chère de l'étage. Une carte de visite signée A. L. sur l'oreiller.",
    "A bottle of Pommery 1906 taken from a room-service trolley on the first floor. Drunk on the spot, by the smell.":
        "Une bouteille de Pommery 1906 prise sur un chariot du service d'étage, au premier étage. Bue sur place, à en juger par l'odeur.",
    "A card case taken from the cloakroom. The calling cards inside were signed A. L. and are worthless.":
        "Un porte-cartes pris au vestiaire. Chaque carte de visite qu'il contenait était signée A. L. et ne vaut rien.",
    "A gentleman paid his bar bill with a cheque drawn on the Bank of Monte Carlo. There is no such bank.":
        "Un monsieur a réglé sa note de bar avec un chèque tiré sur la Banque de Monte-Carlo. Cette banque n'existe pas.",
    "A guest rang for the lift forty times in one night. The night porter heard the lift each time and wishes to be transferred.":
        "Un client a appelé l'ascenseur quarante fois en une nuit. Le portier de nuit, qui note chaque fois que l'ascenseur est parti, demande sa mutation.",
    "A guest sang in the bath until the small hours. The guest is a tenor. The complaint is from a baritone.":
        "Un client a chanté dans son bain jusqu'au petit matin. Le client est ténor. La plainte vient d'un baryton.",
    "A man sells the Blue Star at a tenth of its price. He has sold it three times this week.":
        "Un homme vend la Larme du ciel au dixième de son prix. Il l'a vendue trois fois cette semaine.",
    "A pair of gloves left by the Comtesse de Cagliostro in the Salon d'Ete. Returned with thanks.":
        "Une paire de gants oubliée par la Comtesse de Cagliostro au Salon d'Été. Rendue avec ses remerciements.",
    "A paste copy of the Blue Star, the sapphire of the Comtesse de Cagliostro, taken from a jeweller's case in the lobby.":
        "Une copie en strass de la Larme du ciel, le saphir de la Comtesse de Cagliostro, prise dans la vitrine d'un bijoutier, dans le hall.",
    "A racehorse named Blue Star was led through the lobby. The owner insists it had a reservation.":
        "Un cheval de course nommé Larme du ciel a traversé le hall. Son propriétaire soutient qu'il avait réservé.",
    "A sapphire ring taken from a box at the Opera. The owner suspects her husband.":
        "Un saphir monté en bague, pris dans une loge de l'Opéra. Sa propriétaire soupçonne son mari.",
    "A silk glove taken from the lift at ten past two, marked A. L. in red thread. The Comtesse heard nothing from the neighbouring suite, and the staff know nothing.":
        "Un gant de soie pris dans l'ascenseur à deux heures dix, marqué A. L. au fil rouge. La Comtesse n'a rien entendu de la suite voisine, et le personnel ne sait rien.",
    "A silver ice bucket taken from one of the two bridal suites, just below the roof. Found the next morning in a cellist's case.":
        "Un seau à glace en argent pris dans l'une des deux suites nuptiales, juste sous le toit. Retrouvé le lendemain matin dans l'étui d'un violoncelliste.",
    "A window forced on the third floor, in the room priced just below the two finest suites. Nothing taken.":
        "Une fenêtre forcée au troisième étage, dans la chambre dont le prix vient juste après celui des deux plus belles suites. Rien n'a été pris.",
    "Mme Duroc, laundress, reports a pillowcase taken from her cart. A calling card was left in its place.":
        "Mme Duroc, blanchisseuse, signale une taie d'oreiller prise sur sa charrette. Une carte de visite a été laissée à la place.",
    "Silver spoon. The guest denies everything and keeps the spoon.":
        "Cuillère en argent. Le client nie tout et garde la cuillère.",
    "The Comtesse de Cagliostro reports a lost fan. Found in her own suite, under a calling card.":
        "La Comtesse de Cagliostro signale la perte d'un éventail. Retrouvé dans sa propre suite, sous une carte de visite.",
    "The night manager reports a cellist practising in the corridor until dawn. The cellist reports the night manager.":
        "Le directeur de nuit signale un violoncelliste qui a répété dans le couloir jusqu'à l'aube. Le violoncelliste signale le directeur de nuit.",
    "The night manager reports a ground-floor window forced. Only a hat was taken, returned the next day.":
        "Le directeur de nuit signale une fenêtre forcée au rez-de-chaussée. Seul un chapeau a été pris, rendu le lendemain.",
    "The night manager reports a guest who rang for champagne at four in the morning, then denied it.":
        "Le directeur de nuit signale un client qui a sonné pour du champagne à quatre heures du matin, puis l'a nié.",
    "The night manager reports two guests quarrelling over a taxi in the courtyard. Both went home on foot.":
        "Le directeur de nuit signale deux clients qui se disputaient un taxi dans la cour. Tous deux sont rentrés à pied.",
    "The night porter, Marcel Duroc, reports a ham taken from a second-floor balcony. The thief is thought to be a cat.":
        "Le portier de nuit, Marcel Duroc, signale un jambon pris sur un balcon du deuxième étage. Le voleur serait un chat.",
    "Umbrella, black, with a duck's head. Reported by a Senora.":
        "Parapluie noir, à tête de canard. Signalé par une Señora.",
    # le bruit de la Préfecture
    "A Welshman painted Pays de Galles independant on the Pont Alexandre III. Twice.":
        "Un Gallois a peint Pays de Galles indépendant sur le pont Alexandre-III. Deux fois.",
    "A baker reports that the cake in his window is a lie. It is plaster. The customer wants his sou back.":
        "Un boulanger signale que le gâteau de sa vitrine est un mensonge. Il est en plâtre. Le client veut qu'on lui rende son sou.",
    "A bicycle vanished outside a cafe. The owner keeps asking: where is my mind.":
        "Une bicyclette a disparu devant un café. Son propriétaire répète : où ai-je la tête.",
    "A black cat crossed the street twice, exactly the same way. Nothing else seemed wrong.":
        "Un chat noir a traversé la rue deux fois, exactement de la même façon. Rien d'autre ne semblait anormal.",
    "A blue hedgehog ran through the Tuileries in a great hurry, collecting gold coins.":
        "Un hérisson bleu a traversé les Tuileries à toute allure en ramassant des pièces d'or.",
    "A child claims a man made him an offer he could not refuse: a sou for a pear.":
        "Un enfant affirme qu'un homme lui a fait une offre qu'il ne pouvait pas refuser : un sou pour une poire.",
    "A clown was reported for frightening the pigeons. The pigeons have declined to press charges.":
        "Un clown a été signalé pour avoir effrayé les pigeons. Les pigeons n'ont pas souhaité porter plainte.",
    "A cook swears someone breathed on his compote. Faut pas respirer la compote, ca fait tousser.":
        "Un cuisinier jure qu'on a respiré sur sa compote. Faut pas respirer la compote, ça fait tousser.",
    "A delivery of snails escaped. The owner reports they were last seen very near.":
        "Une livraison d'escargots s'est échappée. Le propriétaire signale qu'on les a vus pour la dernière fois tout près.",
    "A druid brewed something that turned the concierge's cat green. The cat is proud of it.":
        "Un druide a préparé une potion qui a rendu vert le chat de la concierge. Le chat en est fier.",
    "A gentleman in a bowler hat insists this is not a pipe. The pipe was stolen.":
        "Un monsieur en chapeau melon soutient que ceci n'est pas une pipe. La pipe a été volée.",
    "A gentleman named Karadoc refused to make a statement before he had eaten. Le gras, c'est la vie.":
        "Un monsieur nommé Karadoc a refusé de déposer avant d'avoir mangé. Le gras, c'est la vie.",
    "A gentleman with a lightsabre, he said, cut a baguette in half. It was a cane.":
        "Un monsieur armé, disait-il, d'un sabre laser a coupé une baguette en deux. C'était une canne.",
    "A gentleman with a very small moustache stole a bread roll and did a little dance with it.":
        "Un monsieur à toute petite moustache a volé un petit pain et lui a fait danser quelques pas.",
    "A goose escaped from Les Halles and has taken over the Pont Neuf. It is winning.":
        "Une oie s'est échappée des Halles et occupe le Pont Neuf. Elle gagne.",
    "A houseboat was lost at sea. It was moored in the Canal Saint-Martin.":
        "Une péniche a été perdue en mer. Elle était amarrée dans le canal Saint-Martin.",
    "A king complains that his knights say Sire, Sire, and then nothing at all. Filed out of pity.":
        "Un roi se plaint que ses chevaliers disent Sire, Sire, et puis plus rien. Classé par pitié.",
    "A knight named Perceval counted the missing forks: one, two, three, fourteen. C'est pas faux, he says.":
        "Un chevalier nommé Perceval a compté les fourchettes manquantes : une, deux, trois, quatorze. C'est pas faux, dit-il.",
    "A lady reports her parrot now says only one thing, which the constable declined to write down.":
        "Une dame signale que son perroquet ne dit plus qu'une chose, que l'agent a refusé de consigner.",
    "A lady rose out of the Seine and asked the way to Brittany. The bargeman has taken the pledge.":
        "Une dame est sortie de la Seine et a demandé le chemin de la Bretagne. Le marinier a juré de ne plus boire.",
    "A man in a cape asked the doorman for Rosebud, then left without his sledge.":
        "Un homme en cape a demandé Rosebud au chasseur, puis il est reparti sans sa luge.",
    "A man in a tin suit asked for oil and a heart. Sent to the Prefecture of Kansas.":
        "Un homme en habit de fer-blanc a demandé de l'huile et un cœur. Renvoyé à la préfecture du Kansas.",
    "A man in a white jacket shouted Hadouken at a street lamp. The lamp is unharmed.":
        "Un homme en veste blanche a crié Hadouken à un réverbère. Le réverbère est indemne.",
    "A man in armour asked every passer-by for the Graal. He was sent to the Bon Marche, second counter on the left.":
        "Un homme en armure a demandé le Graal à chaque passant. On l'a envoyé au Bon Marché, deuxième comptoir à gauche.",
    "A man insists he saw a train arrive at the station and that the audience ran away screaming.":
        "Un homme soutient qu'il a vu un train entrer en gare et que le public s'est enfui en hurlant.",
    "A man keeps asking the time and replying himself: it is later than you think.":
        "Un homme ne cesse de demander l'heure et de se répondre : il est plus tard que vous ne pensez.",
    "A man knocked on every door in the street asking whether anyone had seen Waldo.":
        "Un homme a frappé à toutes les portes de la rue pour demander si quelqu'un avait vu Waldo.",
    "A man shouted that he was the king of the world from the bow of a barge on the Seine.":
        "Un homme a crié qu'il était le roi du monde à la proue d'une péniche sur la Seine.",
    "A man tried to pay for his soup with a banknote from the year 2000.":
        "Un homme a voulu payer sa soupe avec un billet de banque de l'an 2000.",
    "A man with a cardboard box over his head crept past the guard. The guard saw a box.":
        "Un homme, un carton sur la tête, s'est glissé devant le garde. Le garde a vu un carton.",
    "A mime was arrested for disturbance. He has refused to say a word in his defence.":
        "Un mime a été arrêté pour tapage. Il a refusé de dire un mot pour sa défense.",
    "A painter from Malaga complains the police have made his portrait look too much like a person.":
        "Un peintre de Malaga se plaint que la police a fait de lui un portrait qui ressemble trop à une personne.",
    "A pickpocket returned a wallet, apologised, and took the umbrella instead.":
        "Un pickpocket a rendu un portefeuille, s'est excusé, et a pris le parapluie à la place.",
    "A plumber in red overalls jumped on every mushroom at Les Halles. He says the princess is in another castle.":
        "Un plombier en salopette rouge a sauté sur tous les champignons des Halles. Il dit que la princesse est dans un autre château.",
    "A round yellow gentleman ate every cherry at the market and fled from four ghosts.":
        "Un monsieur rond et jaune a mangé toutes les cerises du marché et a fui devant quatre fantômes.",
    "A sailor asked for a bigger boat after seeing a fish in the Tuileries pond.":
        "Un marin a demandé un plus gros bateau après avoir vu un poisson dans le bassin des Tuileries.",
    "A soldier shouted Leeroy Jenkins and charged a pastry shop alone. The pastry shop won.":
        "Un soldat a crié Leeroy Jenkins et chargé seul une pâtisserie. La pâtisserie a gagné.",
    "A street singer was told this was fine by a dog sitting in a burning cafe.":
        "Un chien assis dans un café en flammes a dit à un chanteur des rues que tout allait bien.",
    "A tall stranger in dark glasses took the hat stand and promised he would be back.":
        "Un grand inconnu à lunettes noires a emporté le portemanteau et promis qu'il reviendrait.",
    "A tenant has been playing the same four notes on the piano since Tuesday.":
        "Un locataire joue les quatre mêmes notes au piano depuis mardi.",
    "A tourist from Kansas lost her dog and her way. She keeps repeating there is no place like home.":
        "Une touriste du Kansas a perdu son chien et son chemin. Elle répète qu'on n'est jamais si bien que chez soi.",
    "A trunk of left boots was found. The right boots are being sought separately.":
        "On a trouvé une malle de bottes gauches. Les bottes droites sont recherchées séparément.",
    "A wig was taken off the head of a judge in broad daylight. The judge saw nothing.":
        "Une perruque a été enlevée de la tête d'un juge en plein jour. Le juge n'a rien vu.",
    "A young woman in glass slippers left one on the stairs at midnight. Kept at the desk.":
        "Une jeune femme en pantoufles de verre en a laissé une dans l'escalier à minuit. Gardée à la réception.",
    "An aviator was told to do a barrel roll over the Champ de Mars. He did two.":
        "On a dit à un aviateur de faire un tonneau au-dessus du Champ-de-Mars. Il en a fait deux.",
    "An inventor reports his flying machine flew. The complaint is from the neighbour whose roof it met.":
        "Un inventeur signale que sa machine volante a volé. La plainte vient de la voisine dont elle a rencontré le toit.",
    "An old man in a cave gave a boy a sword, saying it is dangerous to go alone. Sword confiscated.":
        "Un vieil homme, dans une grotte, a donné une épée à un garçon en disant qu'il est dangereux d'y aller seul. Épée confisquée.",
    "An umbrella went missing. The owner is certain it will rain as soon as he says so.":
        "Un parapluie a disparu. Son propriétaire est certain qu'il pleuvra dès qu'il le dira.",
    "Crates fell from a cart in odd shapes and fitted perfectly into a gap. The whole row vanished.":
        "Des caisses aux formes bizarres sont tombées d'une charrette et se sont emboîtées dans un trou. Toute la rangée a disparu.",
    "Madame Curie reports that her notebook glows in the dark. No crime, but the constable was nervous.":
        "Madame Curie signale que son carnet luit dans le noir. Aucun délit, mais l'agent était nerveux.",
    "Mademoiselle Chanel reports a black dress stolen. She says a simple one will do, and has already cut another.":
        "Mademoiselle Chanel signale le vol d'une robe noire. Elle dit qu'une robe simple fera l'affaire, et en a déjà coupé une autre.",
    "Monsieur Eiffel reports that someone has again tried to buy his tower. It is not for sale.":
        "Monsieur Eiffel signale qu'on a encore voulu lui acheter sa tour. Elle n'est pas à vendre.",
    "Monsieur Proust reports a madeleine missing from his tea. He is writing seven volumes about it.":
        "Monsieur Proust signale qu'une madeleine manque à son thé. Il en écrit sept volumes.",
    "Monsieur Verne reports he has been around the world in eighty days and would like his deposit back.":
        "Monsieur Verne signale qu'il a fait le tour du monde en quatre-vingts jours et voudrait récupérer sa caution.",
    "No witness. The reporting party asks us to keep calm and carry on.":
        "Aucun témoin. Le plaignant nous prie de garder notre calme et de continuer.",
    "Six knights held a round table at a brasserie for six hours and ordered one soup between them.":
        "Six chevaliers ont tenu table ronde dans une brasserie pendant six heures et commandé une soupe pour six.",
    "Somebody painted a moustache on a portrait of a lady in the Louvre. Again.":
        "Quelqu'un a peint une moustache sur un portrait de dame au Louvre. Encore.",
    "Someone swapped all the numbers on the doors of a staircase. Postmen in despair.":
        "Quelqu'un a interverti tous les numéros des portes d'un escalier. Les facteurs sont au désespoir.",
    "Three musketeers refused to pay for four meals. One for all, they said.":
        "Trois mousquetaires ont refusé de payer quatre repas. Un pour tous, ont-ils dit.",
    "Two gentlemen settled a duel with scissors and paper. Nobody chose rock.":
        "Deux messieurs ont réglé un duel aux ciseaux et à la feuille. Personne n'a choisi la pierre.",
    "Two knights argued for an hour about the word cuillere. Nobody was hurt, but a fork was bent.":
        "Deux chevaliers se sont disputés une heure sur le mot cuillère. Personne n'a été blessé, mais une fourchette a été tordue.",
    "Winter is coming, says the coal merchant, who wants his unpaid bill settled first.":
        "L'hiver vient, dit le marchand de charbon, qui veut d'abord qu'on règle sa facture.",
}

TRANSCRIPTS = {
    # les dépositions de l'affaire
    "I sat at my desk in the lobby all night, monsieur, from the evening of Friday the 17th of May 1912. At ten past two I heard the lift. That is after midnight, so for your files it was already Saturday, the 18th of May 1912. The inspector likes his dates exact.":
        "Je suis resté à mon bureau dans le hall toute la nuit, monsieur, depuis le soir du vendredi 17 mai 1912. À deux heures dix, j'ai entendu l'ascenseur. C'est après minuit : pour vos dossiers, on était donc déjà le samedi 18 mai 1912. L'inspecteur aime les dates exactes.",
    "I was at the Opera until one, and back at the Ritz and asleep before two. My valet, who sleeps less, had stepped out on the Place Vendome for a cigarette when a man in an English coat came out of the hotel by the service door and took a motor-cab in the square. He says the plate began with 75-2, the rest he could not read. The fellow paid the driver before he climbed in, in English coins.":
        "J'étais à l'Opéra jusqu'à une heure, puis rentré au Ritz et endormi avant deux heures. Mon valet de chambre, qui dort moins, était sorti fumer une cigarette sur la Place Vendôme quand un homme en pardessus anglais est sorti de l'hôtel par la porte de service et y a pris un taxi. Il dit que la plaque commençait par 75-2 ; le reste lui a échappé. L'individu a payé le chauffeur avant de monter, en pièces anglaises.",
    "I came of my own accord, monsieur. A respectable man has nothing to hide. I mend watches, I pay my rent on the first of the month, and I sleep at night.":
        "Je suis venu de mon plein gré, monsieur. Un homme respectable n'a rien à cacher. Je répare des montres, je paie mon loyer le premier du mois, et la nuit je dors.",
    "I am the night manager of the Meurice, monsieur, and I found the damage myself. Write the night of the 11th of June, or a day either side: the Meurice clocks and the Prefecture's have not agreed since the Exposition. And whatever your constables call it, it was no disturbance.":
        "Je suis le directeur de nuit du Meurice, monsieur, et j'ai constaté les dégâts moi-même. Écrivez la nuit du 11 juin, ou un jour avant ou après : les horloges du Meurice et celles de la Préfecture ne sont plus d'accord depuis l'Exposition. Et quoi qu'en disent vos agents, ce n'était pas du tapage.",
    "One of our cabs took a fare that night, the 18th of May in our book, and its driver has vanished. His night sheet is torn: the plate began with 75-9 and the figure before the last was a 7. The rest is gone.":
        "Un de nos taxis a pris une course cette nuit-là, le 18 mai dans notre carnet, et son chauffeur a disparu. Sa feuille de nuit est déchirée : la plaque commençait par 75-9 et l'avant-dernier chiffre était un 7. Le reste manque.",
    # le bruit
    "All your base are belong to us, the telegram said. My cousin cannot spell.":
        "All your base are belong to us, disait le télégramme. Mon cousin n'a jamais su l'anglais.",
    "Ask my lawyer. My lawyer says ask my wife. My wife says ask my lawyer.":
        "Demandez à mon avocat. Mon avocat dit de demander à ma femme. Ma femme dit de demander à mon avocat.",
    "At our round table nobody listens, monsieur, so I came here to be ignored professionally.":
        "À notre table ronde personne n'écoute, monsieur, alors je suis venu ici me faire ignorer par des professionnels.",
    "Bond, Jean Bond. I was stirring, not shaking, a very quiet drink at the bar.":
        "Bond, Jean Bond. Je buvais au bar un verre très tranquille, remué, pas secoué.",
    "C'est pas faux, monsieur. I did not understand the question, but c'est pas faux.":
        "C'est pas faux, monsieur. Je n'ai pas compris la question, mais c'est pas faux.",
    "C'est pas moi qui explique mal, monsieur. It is the others who listen badly.":
        "C'est pas moi qui explique mal, monsieur. Ce sont les autres qui écoutent mal.",
    "Elementary, inspector. It was the butler. We do not have a butler.":
        "Élémentaire, inspecteur. C'est le majordome. Nous n'avons pas de majordome.",
    "Finish him, the crowd shouted at the boxing. I finished my drink instead.":
        "Finish him, criait la foule au match de boxe. J'ai plutôt fini mon verre.",
    "Frankly, my dear inspector, I do not give a damn. I was playing cards.":
        "Franchement, mon cher inspecteur, c'est le cadet de mes soucis. Je jouais aux cartes.",
    "Here is looking at you, monsieur. And no, I did not look at anything else.":
        "À vos beaux yeux, monsieur. Et non, je n'ai rien regardé d'autre.",
    "Hey, listen! Hey! That is all my neighbour's canary says, monsieur, all night long.":
        "Hé, écoute ! Hé ! Le canari de mon voisin ne dit rien d'autre, monsieur, toute la nuit.",
    "Houston? Who is Houston? I have a problem, yes: my soup is cold.":
        "Houston ? Qui est Houston ? J'ai un problème, oui : ma soupe est froide.",
    "I asked the cat. The cat looked at me as if I were the suspect.":
        "J'ai interrogé le chat. Le chat m'a regardé comme si le suspect, c'était moi.",
    "I do not talk before I eat, monsieur. Come back after the cheese.":
        "Je ne parle pas avant d'avoir mangé, monsieur. Revenez après le fromage.",
    "I had a ticket for the Titanic last month and missed the boat. Best mistake of my life, monsieur.":
        "J'avais un billet pour le Titanic le mois dernier et j'ai manqué le bateau. La plus belle erreur de ma vie, monsieur.",
    "I had one job, monsieur: to wake the gentleman in the morning. I overslept.":
        "Je n'avais qu'une chose à faire, monsieur : réveiller ce monsieur le matin. Je ne me suis pas réveillé.",
    "I heard a dog barking. Then a second dog. Then they were both barking at me.":
        "J'ai entendu un chien aboyer. Puis un second chien. Puis tous deux aboyaient après moi.",
    "I heard someone humming. Very badly. It may have been me.":
        "J'ai entendu quelqu'un fredonner. Très mal. C'était peut-être moi.",
    "I only saw a man eating a very large sandwich. It is not a crime, I hope?":
        "J'ai seulement vu un homme manger un très gros sandwich. Ce n'est pas un crime, j'espère ?",
    "I saw a man with a moustache. Then a woman with a moustache. It was a very strange party.":
        "J'ai vu un homme à moustache. Puis une femme à moustache. C'était une soirée très étrange.",
    "I saw nothing, monsieur. I was asleep, and dreaming of a much better hotel.":
        "Je n'ai rien vu, monsieur. Je dormais, et je rêvais d'un bien meilleur hôtel.",
    "I see dead people, monsieur. Mostly the guests at breakfast.":
        "Je vois des gens qui sont morts, monsieur. Surtout les clients, au petit déjeuner.",
    "I told the constable everything and the constable told me to go home. So I went home.":
        "J'ai tout dit à l'agent et l'agent m'a dit de rentrer chez moi. Je suis donc rentré chez moi.",
    "I used to be a night porter like you, monsieur. Then I took an arrow to the knee.":
        "J'étais portier de nuit comme vous, monsieur. Et puis j'ai pris une flèche dans le genou.",
    "I was at the Moulin Rouge until the can-can ended. Then I was at the Moulin Rouge until it started again.":
        "J'étais au Moulin-Rouge jusqu'à la fin du cancan. Puis j'étais au Moulin-Rouge jusqu'à ce qu'il reprenne.",
    "I was at the cinematograph. A train came straight at us. I have not recovered.":
        "J'étais au cinématographe. Un train nous a foncé droit dessus. Je ne m'en suis pas remis.",
    "I was counting the stars from the roof with Monsieur Flammarion. We got to eleven.":
        "Je comptais les étoiles sur le toit avec Monsieur Flammarion. Nous sommes arrivés à onze.",
    "I was dancing the tango with a Brazilian aviator. He says he flew first. The Americans disagree.":
        "Je dansais le tango avec un aviateur brésilien. Il dit qu'il a volé le premier. Les Américains ne sont pas d'accord.",
    "I was looking for the Graal all night. I found a very nice cheese instead.":
        "J'ai cherché le Graal toute la nuit. J'ai trouvé un très bon fromage à la place.",
    "I was on the telephone all night. Nobody answered. It is a new invention.":
        "J'ai passé la nuit au téléphone. Personne n'a répondu. C'est une invention nouvelle.",
    "I was reading Monsieur Leroux's new mystery. The yellow room was locked. So was mine.":
        "Je lisais le nouveau mystère de Monsieur Leroux. La chambre jaune était fermée à clé. La mienne aussi.",
    "I was trying to teach my parrot to say Vive la Republique. It prefers something shorter.":
        "J'essayais d'apprendre à mon perroquet à dire Vive la République. Il préfère plus court.",
    "I was writing postcards to my aunt in Lyon. Eleven. She never replies.":
        "J'écrivais des cartes postales à ma tante de Lyon. Onze. Elle ne répond jamais.",
    "I woke up, I checked my watch, I went back to sleep. A perfect night.":
        "Je me suis réveillé, j'ai regardé ma montre, je me suis rendormi. Une nuit parfaite.",
    "It is not a bug, monsieur, it is a feature of the building. The pipes sing at night.":
        "Ce n'est pas un défaut, monsieur, c'est une particularité de l'immeuble. Les tuyaux chantent la nuit.",
    "Keep your friends close and your umbrellas closer. Mine was stolen last week.":
        "Gardez vos amis près de vous et vos parapluies plus près encore. On m'a volé le mien la semaine dernière.",
    "Le gras, c'est la vie. I was in the kitchen, monsieur, the whole night.":
        "Le gras, c'est la vie. J'étais à la cuisine, monsieur, toute la nuit.",
    "Life is like a box of bonbons, monsieur. Mine was empty before I arrived.":
        "La vie, c'est comme une boîte de bonbons, monsieur. La mienne était vide avant mon arrivée.",
    "May the force of the law be with you. It was not with me: somebody drank my cognac.":
        "Que la force de la loi soit avec vous. Elle n'était pas avec moi : quelqu'un a bu mon cognac.",
    "Monsieur Houdini stayed in my room last week. I have not found the door since.":
        "Monsieur Houdini a logé dans ma chambre la semaine dernière. Depuis, je ne retrouve plus la porte.",
    "Monsieur Picasso was drawing on the tablecloth again. The waiter wants it framed.":
        "Monsieur Picasso dessinait encore sur la nappe. Le serveur veut la faire encadrer.",
    "My friend Perceval says it happened at three o'clock or at fourteen. He counts in his own way.":
        "Mon ami Perceval dit que c'est arrivé à trois heures ou à quatorze. Il compte à sa façon.",
    "Nobody expects a witness to see anything. I did not disappoint.":
        "Personne n'attend d'un témoin qu'il ait vu quelque chose. Je n'ai déçu personne.",
    "Nothing to report. I have not been this bored since the Exposition of 1900.":
        "Rien à signaler. Je ne m'étais pas autant ennuyé depuis l'Exposition universelle de 1900.",
    "On en a gros, inspector. That is the whole of my statement.":
        "On en a gros, inspecteur. C'est toute ma déposition.",
    "One does not simply walk into the Ritz after midnight, monsieur. I tried.":
        "On n'entre pas si facilement au Ritz après minuit, monsieur. J'ai essayé.",
    "Pays de Galles independant! Pardon, monsieur, it slips out when I am tired.":
        "Pays de Galles indépendant ! Pardon, monsieur, ça m'échappe quand je suis fatigué.",
    "Press F to pay respects, the waiter said. I do not know where F is. I paid in francs.":
        "Appuyez sur F pour présenter vos respects, a dit le serveur. Je ne sais pas où est F. J'ai payé en francs.",
    "Say hello to my little friend, monsieur. He is a poodle. He saw nothing either.":
        "Dites bonjour à mon petit copain, monsieur. C'est un caniche. Il n'a rien vu non plus.",
    "Show me the money and I will show you my memory. No? Then I remember nothing.":
        "Montrez-moi l'argent et je vous montrerai ma mémoire. Non ? Alors je ne me souviens de rien.",
    "Sire, Sire! Oh, pardon, you are an inspector. It is the hat.":
        "Sire, Sire ! Oh, pardon, vous êtes inspecteur. C'est le chapeau.",
    "Snake? Snake?! No, monsieur, it was a garden hose. I screamed anyway.":
        "Snake ? Snake ?! Non, monsieur, c'était un tuyau d'arrosage. J'ai crié quand même.",
    "Stay a while and listen, inspector. No? Nobody ever stays.":
        "Restez un moment et écoutez, inspecteur. Non ? Personne ne reste jamais.",
    "The butler did it, the gardener did it, my mother-in-law did it. Pick one.":
        "C'est le majordome, c'est le jardinier, c'est ma belle-mère. Choisissez.",
    "The only thing I saw was a very tall hat. The man under it was very short.":
        "Je n'ai vu qu'un très haut chapeau. L'homme en dessous était très petit.",
    "There is no spoon, monsieur. The Ritz has three hundred of them and I counted.":
        "La cuillère n'existe pas, monsieur. Le Ritz en a trois cents et je les ai comptées.",
    "To the Opera and beyond, monsieur. I sleep through the second act, always.":
        "Vers l'Opéra et au-delà, monsieur. Je dors pendant le deuxième acte, toujours.",
    "Up, up, down, down, left, right, left, right. That is how I climb the stairs after champagne.":
        "Haut, haut, bas, bas, gauche, droite, gauche, droite. C'est ainsi que je monte l'escalier après le champagne.",
    "War never changes, monsieur. Neither does the soup here.":
        "La guerre ne change jamais, monsieur. La soupe d'ici non plus.",
    "Winter is not coming, monsieur, it is May. I was on the terrace.":
        "L'hiver ne vient pas, monsieur, nous sommes en mai. J'étais en terrasse.",
    "Would you kindly stop asking me questions? Ah. That one I cannot refuse.":
        "Auriez-vous l'obligeance de ne plus me poser de questions ? Ah. Cela, je ne peux pas le refuser.",
    "You talking to me? You talking to me? Then I was in bed, monsieur.":
        "C'est à moi que tu parles ? C'est à moi que tu parles ? Alors j'étais au lit, monsieur.",
}

CELLS = {
    "police_report": {
        "city": {"Paris": "Paris"},
        "place": PLACES,
        "type": {"theft": "vol", "burglary": "cambriolage", "assault": "agression", "fraud": "fraude",
                 "lost property": "objet perdu", "disturbance": "tapage", "vandalism": "vandalisme"},
        "description": REPORTS},
    "interview": {"person_name": dict(NAMES, **WITNESSES), "transcript": TRANSCRIPTS},
    "person": {
        "name": NAMES,
        "nationality": {"French": "française", "English": "anglaise", "German": "allemande", "Italian": "italienne",
                        "Spanish": "espagnole", "American": "américaine", "Argentine": "argentine"},
        "occupation": {"clerk": "employé", "seamstress": "couturière", "cab driver": "chauffeur", "waiter": "serveur",
                       "banker": "banquier", "jeweller": "bijoutier", "actress": "actrice", "student": "étudiant",
                       "engineer": "ingénieur", "lawyer": "avocat", "shopkeeper": "marchand", "concierge": "concierge",
                       "journalist": "journaliste", "painter": "peintre", "gentleman": "gentleman", "peer": "pair",
                       "rentier": "rentier", "cattle baron": "magnat du bétail", "night porter": "portier de nuit",
                       "inspector": "inspecteur", "cat": "chat", "valet": "valet", "maid": "bonne",
                       "despatcher": "répartiteur", "night manager": "directeur de nuit"}},
    "hotel_register": {"guest_name": NAMES},
    "luggage": {"owner_name": NAMES},
    "suite": {"view": {"Place Vendome": "Place Vendôme", "garden": "jardin", "courtyard": "cour"}},
    "bank_account": {"bank": {"Credit Lyonnais": "Crédit lyonnais", "Societe Generale": "Société générale",
                              "Banque de Paris": "Banque de Paris", "Comptoir National": "Comptoir national"}},
    "bank_transaction": {"type": {"transfer": "virement", "cheque": "chèque", "deposit": "versement"}},
    "train_ticket": {
        "train": {"Boat Train 9:15": "Rapide de Calais 9:15", "Nord Express": "Nord Express", "Sud Express": "Sud Express",
                  "Orient Express": "Orient Express"},
        "destination": {"London": "Londres", "Berlin": "Berlin", "Madrid": "Madrid", "Vienna": "Vienne", "Calais": "Calais",
                        "Lille": "Lille"}},
    "cab_ride": {"pickup": PLACES, "dropoff": DROPOFFS,
                 "currency": {"franc": "franc", "pound": "livre", "dollar": "dollar", "mark": "mark"}},
    "address": {"street": STREETS},
    "telegram": {"office": OFFICES, "sender": dict(NAMES, **INITIALS), "recipient": dict(NAMES, **RECIPIENTS)},
    "room_service": {"item": {"coffee": "café", "tea": "thé", "croissants": "croissants", "omelette": "omelette",
                              "consomme": "consommé", "sole meuniere": "sole meunière", "Clicquot 1904": "Clicquot 1904",
                              "Pommery 1906": "Pommery 1906", "cognac": "cognac", "oysters": "huîtres",
                              "chateaubriand": "chateaubriand", "ice": "glace"}},
    "lift_log": {"direction": {"up": "haut", "down": "bas"}},
    "guest_card": {
        "favourite_drink": {
            "absinthe, louched": "absinthe, bien troublée", "tea with three lumps": "thé, trois sucres",
            "hot chocolate": "chocolat chaud", "Vichy water": "eau de Vichy", "a Kir": "un kir",
            "lemonade on ice": "citronnade glacée", "green Chartreuse": "Chartreuse verte", "Calvados": "calvados",
            "Byrrh": "Byrrh", "cafe au lait": "café au lait", "any Bordeaux": "n'importe quel bordeaux",
            "beer from Strasbourg": "bière de Strasbourg", "barley water": "eau d'orge"},
        "pet": {
            "a parrot that swears in Latin": "un perroquet qui jure en latin", "a tortoise named Achille": "une tortue nommée Achille",
            "a greyhound afraid of pigeons": "un lévrier qui a peur des pigeons", "two Siamese cats": "deux chats siamois",
            "a goldfish in a travelling bowl": "un poisson rouge dans un bocal de voyage",
            "none, but asks after yours": "aucun, mais demande des nouvelles du vôtre", "a ferret, undeclared": "un furet, non déclaré",
            "a canary that sings Offenbach": "un canari qui chante Offenbach", "a dachshund in a knitted jumper": "un teckel en tricot",
            "a hedgehog, for the garden": "un hérisson, pour le jardin"},
        "habit": {
            "counts the stairs out loud": "compte les marches à voix haute",
            "sleeps with the window open in January": "dort la fenêtre ouverte en janvier",
            "complains about the soup, then orders more": "se plaint de la soupe, puis en redemande",
            "writes to the newspapers": "écrit aux journaux", "whistles in the corridors": "siffle dans les couloirs",
            "reads the menu like a novel": "lit la carte comme un roman", "rearranges the furniture": "déplace les meubles",
            "asks the time and argues with the answer": "demande l'heure et conteste la réponse",
            "keeps a diary in code": "tient un journal chiffré", "brings his own teaspoon": "apporte sa propre petite cuillère",
            "naps in the reading room": "fait la sieste au salon de lecture"},
        "desk_remark": {
            "Always settles. Eventually.": "Finit toujours par payer.", "Charming. Sings in the bath.": "Charmant. Chante dans son bain.",
            "Do not seat near the Baroness.": "Ne pas placer près de la baronne.",
            "Tips the cat, not the staff.": "Donne le pourboire au chat, pas au personnel.",
            "Has asked for the moon. Twice.": "A demandé la lune. Deux fois.", "No complaints. Suspicious.": "Aucune plainte. Suspect.",
            "Prefers the garden side.": "Préfère le côté jardin.", "Never before noon.": "Jamais avant midi.",
            "A delight, by all accounts but his own.": "Un délice, de l'avis de tous sauf du sien."}},
}

# --- télégrammes : majuscules ASCII, phrases entières d'abord, puis les mots du bruit
TELEGRAM = [
    ("THE CODE IS THE FIRST FOUR WORDS", "LE CODE EST LES QUATRE PREMIERS MOTS"),
    ("STOP READING THE NOISE", "STOP OUBLIEZ LE BRUIT"),
    ("AS ALWAYS MY FIRST ORDER BEFORE DAWN", "COMME TOUJOURS MA PREMIERE COMMANDE AVANT L AUBE"),
    ("SHARES SOLD STOP PROCEEDS TO FOLLOW", "ACTIONS VENDUES STOP LE PRODUIT SUIT"),
    ("TEA LAST THING BEFORE DAWN AS ALWAYS", "THE DERNIERE CHOSE AVANT L AUBE COMME TOUJOURS"),
    ("LAST THING BEFORE DAWN AS ALWAYS", "DERNIERE CHOSE AVANT L AUBE COMME TOUJOURS"),
    ("SELL THE HERD STOP BUY WHEAT", "VENDEZ LE TROUPEAU STOP ACHETEZ DU BLE"),
    ("PAYMENT TO ", "PAIEMENT A "),   # onze caractères, comme l'anglais : substr(text, 12, 5) lit encore le numéro
    ("PAYMENT", "PAIEMENT"), ("RECEIVED", "RECU"),
    ("TOMORROW", "DEMAIN"), ("CONTRACT", "CONTRAT"), ("DELAYED", "RETARDE"), ("REGARDS", "AMITIES"),
    ("WEATHER", "TEMPS"), ("MOTHER", "MERE"), ("SIGNED", "SIGNE"), ("SHARES", "ACTIONS"), ("MONEY", "ARGENT"),
    ("SEND", "ENVOYEZ"), ("LOVE", "TENDRESSES"), ("FINE", "BEAU"), ("SELL", "VENDEZ"), ("BUY", "ACHETEZ"),
    ("ILL", "SOUFFRANTE"),
]
VOCAB = set("""STOP OUBLIEZ LE BRUIT CODE EST LES QUATRE PREMIERS MOTS COMME TOUJOURS MA PREMIERE COMMANDE AVANT L AUBE
ACTIONS VENDUES PRODUIT SUIT THE DERNIERE CHOSE VENDEZ TROUPEAU ACHETEZ DU BLE PAIEMENT A RECU ARRIVE DEMAIN ENVOYEZ
ARGENT TENDRESSES MERE SOUFFRANTE TRAIN RETARDE CONTRAT SIGNE AMITIES TEMPS BEAU
CLICQUOT POMMERY KRUG COGNAC CONSOMME""".split()) | set("BCDEFGHJKLMNPRSTVW")

# Les répliques de film, telles que la base française les cite (site/badges.js FILM_LINES, même ordre), en minuscules.
FILM_LINES = ["qu'il reviendrait", "rosebud", "offre qu'il ne pouvait pas refuser", "si bien que chez soi", "fer-blanc",
              "le cadet de mes soucis", "je vois des gens qui sont morts", "houston", "élémentaire, inspecteur", "que la force",
              "on n'entre pas si facilement", "mon petit copain", "c'est à moi que tu parles", "la cuillère n'existe pas",
              "bond, jean bond"]
