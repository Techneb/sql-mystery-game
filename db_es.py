"""El caso del Ritz: the Spanish text of the learn database (UTF-8 NFC), applied by generate_db.translate_db to a copy
of the English seed-1912 database. Terms: docs/i18n/terms.md (sections 4 and 5). Paris places keep their French
names and accents; cities take their Spanish names; telegrams are upper-case ASCII (N for the letter ene).

Clue words (zafiro, balcón, portero, ascensor, tarjeta de visita, almohada, Lágrima del cielo) sit only in the lines
whose English has sapphire, balcony, porter, lift, calling card, pillow, Blue Star: a noise line never gains one."""
import re

PLACES = {p: p for p in [
    "Gare du Nord", "Gare Saint-Lazare", "Place de la Concorde", "Les Halles", "Montmartre", "Jardin des Tuileries",
    "Pont Neuf", "Place de la Bastille", "Bois de Boulogne", "Boulevard Saint-Germain", "Gare de Lyon"]}
PLACES.update({"Place Vendome": "Place Vendôme", "Opera": "Opéra", "Champs-Elysees": "Champs-Élysées"})
HOTELS = {"Hotel Ritz": "Hôtel Ritz", "Hotel Meurice": "Hôtel Meurice", "Grand Hotel": "Grand Hôtel"}
STREETS = {s: s for s in [
    "rue des Martyrs", "rue de Rivoli", "boulevard Haussmann", "rue de la Paix", "avenue Montaigne", "rue Cambon",
    "boulevard des Capucines", "rue Royale", "rue de Clichy", "rue Blanche", "rue Pigalle", "boulevard de Clichy",
    "rue de Douai"]}
STREETS.update({"rue Saint-Honore": "rue Saint-Honoré", "rue du Faubourg Saint-Honore": "rue du Faubourg-Saint-Honoré",
                "rue Lafayette": "rue La Fayette"})
# a drop-off is a place or "<number> <street>"
DROPOFFS = dict(PLACES, **{"%d %s" % (n, en): "%d %s" % (n, es) for en, es in STREETS.items() for n in range(1, 1000)})

# Names keep their built form apart from accents (terms.md, People).
ACCENTS = {"Guenievre": "Guenièvre", "Seli": "Séli", "Leodagan": "Léodagan", "Carmelide": "Carmélide",
           "Lumiere": "Lumière", "Melies": "Méliès", "Dantes": "Dantès", "Obelix": "Obélix", "Soze": "Söze",
           "Senor": "Señor", "Pere": "Père", "Rene": "René", "Raul": "Raúl", "Ines": "Inés"}
WHOLE_NAMES = {"Unknown gentleman (paid cash)": "Caballero desconocido (pagó al contado)",
               "a cab driver": "un taxista", "a chambermaid": "una camarera", "a flower seller": "una florista",
               "a passer-by": "un transeúnte", "the night cook": "el cocinero de noche"}


def accented(name):
    return WHOLE_NAMES.get(name) or re.sub(r"[A-Za-z]+", lambda m: ACCENTS.get(m.group(), m.group()), name)


class Names(dict):
    """Every name maps to itself with its accents: the census alone mixes 2,600 of them, so the rule stands for the
    list. items() holds only the whole-cell names, which is all the plot SQL's literals need."""
    def __contains__(self, k):
        return isinstance(k, str)

    def __missing__(self, k):
        return accented(k)


NAMES = Names(WHOLE_NAMES)

RECIPIENTS = Names({
    "Adlon, Berlin": "Adlon, Berlín", "Banque Mirabaud, Geneva": "Banque Mirabaud, Ginebra",
    "Charvet, Place Vendome": "Charvet, Place Vendôme", "Credit Lyonnais, Lyon": "Crédit lyonnais, Lyon",
    "Gare de Lyon, Paris": "Gare de Lyon, París", "Hotel de Paris, Monte Carlo": "Hôtel de Paris, Montecarlo",
    "Lazard Freres, London": "Lazard Frères, Londres", "Le Figaro, Paris": "Le Figaro, París",
    "Maxim's, Paris": "Maxim's, París", "Negresco, Nice": "Negresco, Niza", "Opera, Vienna": "Ópera, Viena",
    "Poste restante, Paris": "Lista de correos, París", "Ritz, London": "Ritz, Londres",
    "Rothschild, Vienna": "Rothschild, Viena", "Savoy, London": "Savoy, Londres",
    "To the curious clerk": "Al escribano curioso", "Waldorf-Astoria, New York": "Waldorf-Astoria, Nueva York"})

REPORTS = {
    "A Welshman painted Pays de Galles independant on the Pont Alexandre III. Twice.":
        "Un galés pintó Pays de Galles indépendant en el pont Alexandre-III. Dos veces.",
    "A baker reports that the cake in his window is a lie. It is plaster. The customer wants his sou back.":
        "Un panadero denuncia que el pastel de su escaparate es mentira. Es de yeso. El cliente quiere que le devuelvan su sou.",
    "A bicycle vanished outside a cafe. The owner keeps asking: where is my mind.":
        "Una bicicleta desapareció delante de un café. El dueño no deja de preguntar: dónde está mi mente.",
    "A black cat crossed the street twice, exactly the same way. Nothing else seemed wrong.":
        "Un gato negro cruzó la calle dos veces, exactamente igual. Nada más parecía fuera de lugar.",
    "A blue hedgehog ran through the Tuileries in a great hurry, collecting gold coins.":
        "Un erizo azul cruzó las Tuileries a toda prisa, recogiendo monedas de oro.",
    "A bottle of Pommery 1906 taken from a room-service trolley on the first floor. Drunk on the spot, by the smell.":
        "Una botella de Pommery 1906 robada de un carrito del servicio de habitaciones en el primer piso. Se la bebieron allí mismo, a juzgar por el olor.",
    "A card case taken from the cloakroom. The calling cards inside were signed A. L. and are worthless.":
        "Un tarjetero robado del guardarropa. Cada tarjeta de visita que había dentro iba firmada A. L. y no vale nada.",
    "A child claims a man made him an offer he could not refuse: a sou for a pear.":
        "Un niño asegura que un hombre le hizo una oferta que no pudo rechazar: un sou por una pera.",
    "A clown was reported for frightening the pigeons. The pigeons have declined to press charges.":
        "Denunciaron a un payaso por asustar a las palomas. Las palomas han preferido no presentar cargos.",
    "A cook swears someone breathed on his compote. Faut pas respirer la compote, ca fait tousser.":
        "Un cocinero jura que alguien respiró sobre su compota. Faut pas respirer la compote, ça fait tousser.",
    "A delivery of snails escaped. The owner reports they were last seen very near.":
        "Se escapó un reparto de caracoles. Según el dueño, la última vez que los vieron estaban muy cerca.",
    "A druid brewed something that turned the concierge's cat green. The cat is proud of it.":
        "Un druida preparó algo que tiñó de verde al gato de la conserje. El gato está orgulloso.",
    "A gentleman in a bowler hat insists this is not a pipe. The pipe was stolen.":
        "Un caballero con bombín insiste en que esto no es una pipa. La pipa fue robada.",
    "A gentleman named Karadoc refused to make a statement before he had eaten. Le gras, c'est la vie.":
        "Un caballero llamado Karadoc se negó a declarar antes de haber comido. Le gras, c'est la vie.",
    "A gentleman paid his bar bill with a cheque drawn on the Bank of Monte Carlo. There is no such bank.":
        "Un caballero pagó su cuenta del bar con un cheque del Banco de Montecarlo. Ese banco no existe.",
    "A gentleman with a lightsabre, he said, cut a baguette in half. It was a cane.":
        "Un caballero con un sable de luz, según dijo, partió una baguette por la mitad. Era un bastón.",
    "A gentleman with a very small moustache stole a bread roll and did a little dance with it.":
        "Un caballero de bigote muy pequeño robó un panecillo y bailó un poco con él.",
    "A goose escaped from Les Halles and has taken over the Pont Neuf. It is winning.":
        "Un ganso se escapó de Les Halles y ha tomado el Pont Neuf. Va ganando.",
    "A guest rang for the lift forty times in one night. The night porter heard the lift each time and wishes to be transferred.":
        "Un huésped llamó al ascensor cuarenta veces en una noche. El portero de noche oyó el ascensor cada vez y pide el traslado.",
    "A guest sang in the bath until the small hours. The guest is a tenor. The complaint is from a baritone.":
        "Un huésped cantó en el baño hasta altas horas. El huésped es tenor. La queja es de un barítono.",
    "A houseboat was lost at sea. It was moored in the Canal Saint-Martin.":
        "Una casa flotante se perdió en el mar. Estaba amarrada en el canal Saint-Martin.",
    "A king complains that his knights say Sire, Sire, and then nothing at all. Filed out of pity.":
        "Un rey se queja de que sus caballeros dicen Sire, Sire, y luego nada más. Archivado por lástima.",
    "A knight named Perceval counted the missing forks: one, two, three, fourteen. C'est pas faux, he says.":
        "Un caballero llamado Perceval contó los tenedores que faltaban: uno, dos, tres, catorce. C'est pas faux, dice.",
    "A lady reports her parrot now says only one thing, which the constable declined to write down.":
        "Una señora denuncia que su loro ya solo dice una cosa, que el agente no quiso poner por escrito.",
    "A lady rose out of the Seine and asked the way to Brittany. The bargeman has taken the pledge.":
        "Una dama salió del Sena y preguntó por el camino a Bretaña. El barquero ha jurado no volver a beber.",
    "A man in a cape asked the doorman for Rosebud, then left without his sledge.":
        "Un hombre con capa preguntó al botones por Rosebud y se fue sin su trineo.",
    "A man in a tin suit asked for oil and a heart. Sent to the Prefecture of Kansas.":
        "Un hombre con traje de hojalata pidió aceite y un corazón. Enviado a la Prefectura de Kansas.",
    "A man in a white jacket shouted Hadouken at a street lamp. The lamp is unharmed.":
        "Un hombre de chaqueta blanca gritó Hadouken a una farola. La farola está intacta.",
    "A man in armour asked every passer-by for the Graal. He was sent to the Bon Marche, second counter on the left.":
        "Un hombre con armadura preguntó por el Graal a todo el que pasaba. Lo mandaron a Le Bon Marché, segundo mostrador a la izquierda.",
    "A man insists he saw a train arrive at the station and that the audience ran away screaming.":
        "Un hombre insiste en que vio llegar un tren a la estación y que el público salió corriendo y gritando.",
    "A man keeps asking the time and replying himself: it is later than you think.":
        "Un hombre pregunta la hora a todo el mundo y se contesta él mismo: es más tarde de lo que usted cree.",
    "A man knocked on every door in the street asking whether anyone had seen Waldo.":
        "Un hombre llamó a todas las puertas de la calle preguntando si alguien había visto a Wally.",
    "A man sells the Blue Star at a tenth of its price. He has sold it three times this week.":
        "Un hombre vende la Lágrima del cielo por la décima parte de su precio. Esta semana la ha vendido tres veces.",
    "A man shouted that he was the king of the world from the bow of a barge on the Seine.":
        "Un hombre gritó que era el rey del mundo desde la proa de una gabarra en el Sena.",
    "A man tried to pay for his soup with a banknote from the year 2000.":
        "Un hombre quiso pagar la sopa con un billete del año 2000.",
    "A man with a cardboard box over his head crept past the guard. The guard saw a box.":
        "Un hombre con una caja de cartón en la cabeza pasó a hurtadillas por delante del guardia. El guardia vio una caja.",
    "A mime was arrested for disturbance. He has refused to say a word in his defence.":
        "Detuvieron a un mimo por alboroto. Se ha negado a decir una palabra en su defensa.",
    "A painter from Malaga complains the police have made his portrait look too much like a person.":
        "Un pintor de Málaga se queja de que la policía ha hecho que su retrato se parezca demasiado a una persona.",
    "A pair of gloves left by the Comtesse de Cagliostro in the Salon d'Ete. Returned with thanks.":
        "Un par de guantes olvidados por la condesa de Cagliostro en el Salon d'Été. Devueltos, con su agradecimiento.",
    "A paste copy of the Blue Star, the sapphire of the Comtesse de Cagliostro, taken from a jeweller's case in the lobby.":
        "Una imitación en vidrio de la Lágrima del cielo, el zafiro de la condesa de Cagliostro, robada de la vitrina de un joyero en el vestíbulo.",
    "A pickpocket returned a wallet, apologised, and took the umbrella instead.":
        "Un carterista devolvió una cartera, pidió disculpas y se llevó el paraguas.",
    "A plumber in red overalls jumped on every mushroom at Les Halles. He says the princess is in another castle.":
        "Un fontanero con mono rojo saltó sobre todas las setas de Les Halles. Dice que la princesa está en otro castillo.",
    "A racehorse named Blue Star was led through the lobby. The owner insists it had a reservation.":
        "A un caballo de carreras llamado Lágrima del cielo lo llevaron de la brida por el vestíbulo. El dueño insiste en que tenía reserva.",
    "A round yellow gentleman ate every cherry at the market and fled from four ghosts.":
        "Un caballero redondo y amarillo se comió todas las cerezas del mercado y huyó de cuatro fantasmas.",
    "A sailor asked for a bigger boat after seeing a fish in the Tuileries pond.":
        "Un marinero pidió un barco más grande después de ver un pez en el estanque de las Tuileries.",
    "A sapphire ring taken from a box at the Opera. The owner suspects her husband.":
        "Un zafiro montado en anillo, robado de un palco de la Opéra. La dueña sospecha de su marido.",
    "A silk glove taken from the lift at ten past two, marked A. L. in red thread. The Comtesse heard nothing from the neighbouring suite, and the staff know nothing.":
        "Un guante de seda robado del ascensor a las dos y diez, marcado A. L. con hilo rojo. La condesa no oyó nada desde la suite vecina, y el personal no sabe nada.",
    "A silver ice bucket taken from one of the two bridal suites, just below the roof. Found the next morning in a cellist's case.":
        "Una cubitera de plata robada de una de las dos suites nupciales, justo debajo del tejado. Apareció a la mañana siguiente en el estuche de un violonchelista.",
    "A soldier shouted Leeroy Jenkins and charged a pastry shop alone. The pastry shop won.":
        "Un soldado gritó Leeroy Jenkins y cargó él solo contra una pastelería. Ganó la pastelería.",
    "A street singer was told this was fine by a dog sitting in a burning cafe.":
        "A un cantante callejero, un perro sentado en un café en llamas le dijo que todo iba bien.",
    "A tall stranger in dark glasses took the hat stand and promised he would be back.":
        "Un desconocido alto con gafas oscuras se llevó el perchero y prometió: volveré.",
    "A tenant has been playing the same four notes on the piano since Tuesday.":
        "Un inquilino toca las mismas cuatro notas al piano desde el martes.",
    "A tourist from Kansas lost her dog and her way. She keeps repeating there is no place like home.":
        "Una turista de Kansas perdió a su perro y el camino. No deja de repetir que se está mejor en casa que en ningún sitio.",
    "A trunk of left boots was found. The right boots are being sought separately.":
        "Apareció un baúl lleno de botas izquierdas. Las derechas se buscan por separado.",
    "A wig was taken off the head of a judge in broad daylight. The judge saw nothing.":
        "A un juez le quitaron la peluca de la cabeza a plena luz del día. El juez no vio nada.",
    "A window forced on the third floor, in the room priced just below the two finest suites. Nothing taken.":
        "Una ventana forzada en el tercer piso, en la habitación cuyo precio va justo por debajo del de las dos mejores suites. No se llevaron nada.",
    "A young woman in glass slippers left one on the stairs at midnight. Kept at the desk.":
        "Una joven con zapatos de cristal dejó uno en la escalera a medianoche. Se guarda en recepción.",
    "An aviator was told to do a barrel roll over the Champ de Mars. He did two.":
        "A un aviador le dijeron que hiciera un tonel sobre el Champ-de-Mars. Hizo dos.",
    "An inventor reports his flying machine flew. The complaint is from the neighbour whose roof it met.":
        "Un inventor informa de que su máquina voladora voló. La queja es del vecino cuyo tejado se encontró con ella.",
    "An old man in a cave gave a boy a sword, saying it is dangerous to go alone. Sword confiscated.":
        "Un anciano en una cueva dio una espada a un muchacho, diciendo que es peligroso ir solo. Espada confiscada.",
    "An umbrella went missing. The owner is certain it will rain as soon as he says so.":
        "Desapareció un paraguas. El dueño está seguro de que lloverá en cuanto lo diga.",
    "Crates fell from a cart in odd shapes and fitted perfectly into a gap. The whole row vanished.":
        "De un carro cayeron cajas de formas raras y encajaron a la perfección en un hueco. La fila entera desapareció.",
    "Madame Curie reports that her notebook glows in the dark. No crime, but the constable was nervous.":
        "Madame Curie informa de que su cuaderno brilla en la oscuridad. No hay delito, pero el agente estaba nervioso.",
    "Mademoiselle Chanel reports a black dress stolen. She says a simple one will do, and has already cut another.":
        "Mademoiselle Chanel denuncia el robo de un vestido negro. Dice que le basta con uno sencillo, y ya ha cortado otro.",
    "Mme Duroc, laundress, reports a pillowcase taken from her cart. A calling card was left in its place.":
        "Mme Duroc, lavandera, denuncia que le quitaron de su carro una funda de almohada. En su lugar dejaron una tarjeta de visita.",
    "Monsieur Eiffel reports that someone has again tried to buy his tower. It is not for sale.":
        "Monsieur Eiffel denuncia que alguien ha intentado otra vez comprarle la torre. No está en venta.",
    "Monsieur Proust reports a madeleine missing from his tea. He is writing seven volumes about it.":
        "Monsieur Proust denuncia que falta una magdalena de su té. Está escribiendo siete volúmenes sobre ella.",
    "Monsieur Verne reports he has been around the world in eighty days and would like his deposit back.":
        "Monsieur Verne informa de que ha dado la vuelta al mundo en ochenta días y querría que le devolvieran la fianza.",
    "No witness. The reporting party asks us to keep calm and carry on.":
        "Sin testigos. El denunciante nos pide que mantengamos la calma y sigamos adelante.",
    "A sapphire known as the Blue Star was taken from the second-floor suite of the Comtesse de Cagliostro. At 02:10 the night porter Marcel Duroc heard the lift. The thief came over the balcony of the neighbouring suite, the most expensive one on the floor. A calling card signed A. L. on the pillow.":
        "Un zafiro llamado la Lágrima del cielo fue robado de la suite del segundo piso de la condesa de Cagliostro. El portero de noche Marcel Duroc oyó el ascensor a las 02:10. El ladrón pasó por el balcón de la suite vecina, la más cara del piso. Una tarjeta de visita firmada A. L. sobre la almohada.",
    "Silver spoon. The guest denies everything and keeps the spoon.":
        "Cuchara de plata. El huésped lo niega todo y se queda con la cuchara.",
    "Six knights held a round table at a brasserie for six hours and ordered one soup between them.":
        "Seis caballeros celebraron una mesa redonda en una brasserie durante seis horas y pidieron una sopa para todos.",
    "Somebody painted a moustache on a portrait of a lady in the Louvre. Again.":
        "Alguien pintó un bigote en el retrato de una dama en el Louvre. Otra vez.",
    "Someone swapped all the numbers on the doors of a staircase. Postmen in despair.":
        "Alguien cambió todos los números de las puertas de una escalera. Los carteros, desesperados.",
    "The Comtesse de Cagliostro reports a lost fan. Found in her own suite, under a calling card.":
        "La condesa de Cagliostro denuncia la pérdida de un abanico. Apareció en su propia suite, debajo de una tarjeta de visita.",
    "The night manager reports a cellist practising in the corridor until dawn. The cellist reports the night manager.":
        "El encargado de noche denuncia a un violonchelista que ensayó en el pasillo hasta el alba. El violonchelista denuncia al encargado de noche.",
    "The night manager reports a ground-floor window forced. Only a hat was taken, returned the next day.":
        "El encargado de noche denuncia una ventana forzada en la planta baja. Solo se llevaron un sombrero, devuelto al día siguiente.",
    "The night manager reports a guest who rang for champagne at four in the morning, then denied it.":
        "El encargado de noche denuncia a un huésped que pidió champán a las cuatro de la madrugada y luego lo negó.",
    "The night manager reports two guests quarrelling over a taxi in the courtyard. Both went home on foot.":
        "El encargado de noche denuncia a dos huéspedes que se disputaban un taxi en el patio. Los dos volvieron a casa a pie.",
    "The night porter, Marcel Duroc, reports a ham taken from a second-floor balcony. The thief is thought to be a cat.":
        "El portero de noche, Marcel Duroc, denuncia el robo de un jamón de un balcón del segundo piso. El ladrón pasó por el tejado: sería un gato.",
    "Three musketeers refused to pay for four meals. One for all, they said.":
        "Tres mosqueteros se negaron a pagar cuatro comidas. Uno para todos, dijeron.",
    "Two gentlemen settled a duel with scissors and paper. Nobody chose rock.":
        "Dos caballeros resolvieron un duelo con tijera y papel. Nadie eligió piedra.",
    "Two knights argued for an hour about the word cuillere. Nobody was hurt, but a fork was bent.":
        "Dos caballeros discutieron una hora por la palabra cuillère. Nadie salió herido, pero un tenedor acabó doblado.",
    "Umbrella, black, with a duck's head. Reported by a Senora.":
        "Paraguas negro, con cabeza de pato. Lo denuncia una señora.",
    "Winter is coming, says the coal merchant, who wants his unpaid bill settled first.":
        "Se acerca el invierno, dice el carbonero, que antes quiere cobrar su factura pendiente.",
}

INTERVIEWS = {
    "All your base are belong to us, the telegram said. My cousin cannot spell.":
        "All your base are belong to us, decía el telegrama. Mi primo no sabe escribir.",
    "Ask my lawyer. My lawyer says ask my wife. My wife says ask my lawyer.":
        "Pregunte a mi abogado. Mi abogado dice que pregunte a mi mujer. Mi mujer dice que pregunte a mi abogado.",
    "At our round table nobody listens, monsieur, so I came here to be ignored professionally.":
        "En nuestra mesa redonda nadie escucha, monsieur, así que he venido aquí a que me ignoren profesionales.",
    "Bond, Jean Bond. I was stirring, not shaking, a very quiet drink at the bar.":
        "Bond, Jean Bond. Estaba mezclando, no agitando, una copa muy tranquila en el bar.",
    "C'est pas faux, monsieur. I did not understand the question, but c'est pas faux.":
        "C'est pas faux, monsieur. No he entendido la pregunta, pero c'est pas faux.",
    "C'est pas moi qui explique mal, monsieur. It is the others who listen badly.":
        "C'est pas moi qui explique mal, monsieur. Son los demás, que escuchan mal.",
    "Elementary, inspector. It was the butler. We do not have a butler.":
        "Elemental, inspector. Fue el mayordomo. No tenemos mayordomo.",
    "Finish him, the crowd shouted at the boxing. I finished my drink instead.":
        "Finish him, gritaba el público en el boxeo. Yo me terminé la copa.",
    "Frankly, my dear inspector, I do not give a damn. I was playing cards.":
        "Francamente, mi querido inspector, me importa un bledo. Estaba jugando a las cartas.",
    "Here is looking at you, monsieur. And no, I did not look at anything else.":
        "Brindo mirándole a usted, monsieur. Y no, no miré nada más.",
    "Hey, listen! Hey! That is all my neighbour's canary says, monsieur, all night long.":
        "¡Hey, listen! ¡Hey! Es todo lo que dice el canario de mi vecino, monsieur, toda la noche.",
    "Houston? Who is Houston? I have a problem, yes: my soup is cold.":
        "¿Houston? ¿Quién es Houston? Tengo un problema, sí: mi sopa está fría.",
    "I am the night manager of the Meurice, monsieur, and I found the damage myself. Write the night of the 11th of June, or a day either side: the Meurice clocks and the Prefecture's have not agreed since the Exposition. And whatever your constables call it, it was no disturbance.":
        "Soy el encargado de noche del Meurice, monsieur, y los daños los encontré yo mismo. Escriba la noche del 11 de junio, o un día antes o después: los relojes del Meurice y los de la Prefectura no se ponen de acuerdo desde la Exposición. Y lo llamen como lo llamen sus agentes, aquello no fue un alboroto.",
    "I asked the cat. The cat looked at me as if I were the suspect.":
        "Le pregunté al gato. El gato me miró como si el sospechoso fuera yo.",
    "I came of my own accord, monsieur. A respectable man has nothing to hide. I mend watches, I pay my rent on the first of the month, and I sleep at night.":
        "He venido por mi propia voluntad, monsieur. Un hombre respetable no tiene nada que esconder. Tengo un taller de relojería, pago el alquiler el primero de mes y de noche duermo.",
    "I do not talk before I eat, monsieur. Come back after the cheese.":
        "No hablo antes de comer, monsieur. Vuelva después del queso.",
    "I had a ticket for the Titanic last month and missed the boat. Best mistake of my life, monsieur.":
        "Tenía pasaje para el Titanic el mes pasado y perdí el barco. El mejor error de mi vida, monsieur.",
    "I had one job, monsieur: to wake the gentleman in the morning. I overslept.":
        "Yo solo tenía un trabajo, monsieur: despertar al caballero por la mañana. Me quedé dormido.",
    "I heard a dog barking. Then a second dog. Then they were both barking at me.":
        "Oí ladrar a un perro. Luego a otro. Luego los dos me ladraban a mí.",
    "I heard someone humming. Very badly. It may have been me.":
        "Oí a alguien tararear. Muy mal. Puede que fuera yo.",
    "I only saw a man eating a very large sandwich. It is not a crime, I hope?":
        "Solo vi a un hombre que se comía un sándwich muy grande. No es delito, espero.",
    "I sat at my desk in the lobby all night, monsieur, from the evening of Friday the 17th of May 1912. At ten past two I heard the lift. That is after midnight, so for your files it was already Saturday, the 18th of May 1912. The inspector likes his dates exact.":
        "Pasé toda la noche en mi mesa del vestíbulo, monsieur, desde la tarde del viernes 17 de mayo de 1912. A las dos y diez oí el ascensor. Eso es pasada la medianoche, así que para sus archivos ya era sábado, 18 de mayo de 1912. Al inspector le gustan las fechas exactas.",
    "I saw a man with a moustache. Then a woman with a moustache. It was a very strange party.":
        "Vi a un hombre con bigote. Luego a una mujer con bigote. Era una fiesta muy rara.",
    "I saw nothing, monsieur. I was asleep, and dreaming of a much better hotel.":
        "No vi nada, monsieur. Dormía, y soñaba con un hotel mucho mejor.",
    "I see dead people, monsieur. Mostly the guests at breakfast.":
        "En ocasiones veo muertos, monsieur. Sobre todo a los huéspedes en el desayuno.",
    "I told the constable everything and the constable told me to go home. So I went home.":
        "Se lo conté todo al agente y el agente me dijo que me fuera a casa. Así que me fui a casa.",
    "I used to be a night porter like you, monsieur. Then I took an arrow to the knee.":
        "Yo era portero de noche como usted, monsieur. Hasta que me hirieron con una flecha en la rodilla.",
    "I was at the Moulin Rouge until the can-can ended. Then I was at the Moulin Rouge until it started again.":
        "Estuve en el Moulin-Rouge hasta que acabó el cancán. Luego estuve en el Moulin-Rouge hasta que volvió a empezar.",
    "I was at the Opera until one, and back at the Ritz and asleep before two. My valet, who sleeps less, had stepped out on the Place Vendome for a cigarette when a man in an English coat came out of the hotel by the service door and took a motor-cab in the square. He says the plate began with 75-2, the rest he could not read. The fellow paid the driver before he climbed in, in English coins.":
        "Estuve en la Opéra hasta la una, y antes de las dos ya estaba dormido en el Ritz. Mi ayuda de cámara, que duerme menos, había salido a la Place Vendôme a fumar un cigarrillo cuando un hombre con abrigo inglés salió del hotel por la puerta de servicio y tomó un taxi en la misma plaza. Dice que la matrícula empezaba por 75-2, y que del resto no distinguió nada. El individuo le pagó al taxista antes de subir, en monedas inglesas.",
    "I was at the cinematograph. A train came straight at us. I have not recovered.":
        "Estaba en el cinematógrafo. Un tren se nos vino encima. Todavía no me he repuesto.",
    "I was counting the stars from the roof with Monsieur Flammarion. We got to eleven.":
        "Estaba contando las estrellas desde el tejado con Monsieur Flammarion. Llegamos a once.",
    "I was dancing the tango with a Brazilian aviator. He says he flew first. The Americans disagree.":
        "Estaba bailando el tango con un aviador brasileño. Dice que él voló primero. Los americanos no están de acuerdo.",
    "I was looking for the Graal all night. I found a very nice cheese instead.":
        "Pasé toda la noche buscando el Graal. Encontré un queso muy bueno.",
    "I was on the telephone all night. Nobody answered. It is a new invention.":
        "Pasé toda la noche al teléfono. No contestó nadie. Es un invento nuevo.",
    "I was reading Monsieur Leroux's new mystery. The yellow room was locked. So was mine.":
        "Estaba leyendo la nueva novela de misterio de Monsieur Leroux. El cuarto amarillo estaba cerrado con llave. El mío también.",
    "I was trying to teach my parrot to say Vive la Republique. It prefers something shorter.":
        "Intentaba enseñar a mi loro a decir Vive la République. Prefiere algo más corto.",
    "I was writing postcards to my aunt in Lyon. Eleven. She never replies.":
        "Estaba escribiendo postales a mi tía de Lyon. Once. Nunca contesta.",
    "I woke up, I checked my watch, I went back to sleep. A perfect night.":
        "Me desperté, miré el reloj y me volví a dormir. Una noche perfecta.",
    "It is not a bug, monsieur, it is a feature of the building. The pipes sing at night.":
        "No es un fallo, monsieur, es una característica del edificio. Las cañerías cantan de noche.",
    "Keep your friends close and your umbrellas closer. Mine was stolen last week.":
        "Tenga cerca a sus amigos y más cerca sus paraguas. El mío me lo robaron la semana pasada.",
    "Le gras, c'est la vie. I was in the kitchen, monsieur, the whole night.":
        "Le gras, c'est la vie. Estuve en la cocina, monsieur, toda la noche.",
    "Life is like a box of bonbons, monsieur. Mine was empty before I arrived.":
        "La vida es como una caja de bombones, monsieur. La mía estaba vacía antes de que yo llegara.",
    "May the force of the law be with you. It was not with me: somebody drank my cognac.":
        "Que la fuerza de la ley le acompañe. A mí no me acompañó: alguien se bebió mi coñac.",
    "Monsieur Houdini stayed in my room last week. I have not found the door since.":
        "Monsieur Houdini se alojó en mi habitación la semana pasada. Desde entonces no encuentro la puerta.",
    "Monsieur Picasso was drawing on the tablecloth again. The waiter wants it framed.":
        "Monsieur Picasso estaba otra vez dibujando en el mantel. El camarero quiere enmarcarlo.",
    "My friend Perceval says it happened at three o'clock or at fourteen. He counts in his own way.":
        "Mi amigo Perceval dice que pasó a las tres o a las catorce. Cuenta a su manera.",
    "Nobody expects a witness to see anything. I did not disappoint.":
        "Nadie espera que un testigo vea algo. No decepcioné.",
    "Nothing to report. I have not been this bored since the Exposition of 1900.":
        "Nada que declarar. No me aburría tanto desde la Exposición de 1900.",
    "On en a gros, inspector. That is the whole of my statement.":
        "On en a gros, inspector. Esa es toda mi declaración.",
    "One does not simply walk into the Ritz after midnight, monsieur. I tried.":
        "No se entra así como así en el Ritz después de medianoche, monsieur. Lo intenté.",
    "One of our cabs took a fare that night, the 18th of May in our book, and its driver has vanished. His night sheet is torn: the plate began with 75-9 and the figure before the last was a 7. The rest is gone.":
        "Uno de nuestros taxis hizo una carrera esa noche, el 18 de mayo en nuestro libro, y su taxista ha desaparecido. Su hoja de noche está rota: la matrícula empezaba por 75-9 y la penúltima cifra era un 7. El resto se ha perdido.",
    "Pays de Galles independant! Pardon, monsieur, it slips out when I am tired.":
        "¡Pays de Galles indépendant! Perdón, monsieur, se me escapa cuando estoy cansado.",
    "Press F to pay respects, the waiter said. I do not know where F is. I paid in francs.":
        "Pulse F para presentar sus respetos, dijo el camarero. No sé dónde está la F. Pagué en francos.",
    "Say hello to my little friend, monsieur. He is a poodle. He saw nothing either.":
        "Salude a mi amiguito, monsieur. Es un caniche. Él tampoco vio nada.",
    "Show me the money and I will show you my memory. No? Then I remember nothing.":
        "Enséñeme el dinero y yo le enseño mi memoria. ¿No? Entonces no recuerdo nada.",
    "Sire, Sire! Oh, pardon, you are an inspector. It is the hat.":
        "¡Sire, Sire! Ah, perdón, es usted inspector. Es por el sombrero.",
    "Snake? Snake?! No, monsieur, it was a garden hose. I screamed anyway.":
        "¿Snake? ¡¿Snake?! No, monsieur, era una manguera de jardín. Grité de todos modos.",
    "Stay a while and listen, inspector. No? Nobody ever stays.":
        "Quédese un rato y escuche, inspector. ¿No? Nadie se queda nunca.",
    "The butler did it, the gardener did it, my mother-in-law did it. Pick one.":
        "Fue el mayordomo, fue el jardinero, fue mi suegra. Elija uno.",
    "The only thing I saw was a very tall hat. The man under it was very short.":
        "Lo único que vi fue un sombrero muy alto. El hombre que iba debajo era muy bajo.",
    "There is no spoon, monsieur. The Ritz has three hundred of them and I counted.":
        "No hay cuchara, monsieur. El Ritz tiene trescientas y las he contado.",
    "To the Opera and beyond, monsieur. I sleep through the second act, always.":
        "Hasta la Opéra y más allá, monsieur. Siempre duermo durante el segundo acto.",
    "Up, up, down, down, left, right, left, right. That is how I climb the stairs after champagne.":
        "Arriba, arriba, abajo, abajo, izquierda, derecha, izquierda, derecha. Así subo la escalera después del champán.",
    "War never changes, monsieur. Neither does the soup here.":
        "La guerra no cambia nunca, monsieur. La sopa de aquí tampoco.",
    "Winter is not coming, monsieur, it is May. I was on the terrace.":
        "El invierno no se acerca, monsieur, estamos en mayo. Yo estaba en la terraza.",
    "Would you kindly stop asking me questions? Ah. That one I cannot refuse.":
        "¿Tendría la bondad de dejar de hacerme preguntas? Ah. A eso no puedo negarme.",
    "You talking to me? You talking to me? Then I was in bed, monsieur.":
        "¿Me habla usted a mí? ¿Me habla a mí? Pues estaba en la cama, monsieur.",
}

CELLS = {
    "police_report": {
        "city": {"Paris": "París"},
        "place": dict(PLACES, **HOTELS),
        "type": {"theft": "robo", "burglary": "allanamiento", "assault": "lesiones", "fraud": "estafa",
                 "lost property": "objeto perdido", "disturbance": "alboroto", "vandalism": "vandalismo"},
        "description": REPORTS,
    },
    "interview": {"person_name": NAMES, "transcript": INTERVIEWS},
    "person": {
        "name": NAMES,
        "nationality": {"French": "francesa", "English": "inglesa", "German": "alemana", "Italian": "italiana",
                        "Spanish": "española", "American": "estadounidense", "Argentine": "argentina"},
        "occupation": {
            "clerk": "oficinista", "seamstress": "costurera", "cab driver": "taxista", "waiter": "camarero",
            "banker": "banquero", "jeweller": "joyero", "actress": "actriz", "student": "estudiante",
            "engineer": "ingeniero", "lawyer": "abogado", "shopkeeper": "tendero", "concierge": "conserje",
            "journalist": "periodista", "painter": "pintor", "gentleman": "caballero", "peer": "par",
            "rentier": "rentista", "cattle baron": "ganadero", "night porter": "portero de noche",
            "inspector": "inspector", "cat": "gato", "valet": "ayuda de cámara", "maid": "doncella",
            "despatcher": "despachador", "night manager": "encargado de noche"},
    },
    "hotel_register": {"guest_name": NAMES},
    "luggage": {"owner_name": NAMES},
    "suite": {"view": {"Place Vendome": "Place Vendôme", "garden": "jardín", "courtyard": "patio"}},
    "bank_account": {"bank": {"Banque de Paris": "Banque de Paris", "Credit Lyonnais": "Crédit lyonnais",
                              "Societe Generale": "Société générale", "Comptoir National": "Comptoir national"}},
    "bank_transaction": {"type": {"deposit": "ingreso", "cheque": "cheque", "transfer": "transferencia"}},
    "train_ticket": {
        "train": {"Boat Train 9:15": "Expreso de Calais 9:15", "Nord Express": "Nord Express",
                  "Orient Express": "Orient Express", "Sud Express": "Sud Express"},
        "destination": {"London": "Londres", "Berlin": "Berlín", "Madrid": "Madrid", "Vienna": "Viena",
                        "Calais": "Calais", "Lille": "Lille"},
    },
    "cab_ride": {
        "pickup": PLACES,
        "dropoff": DROPOFFS,
        "currency": {"franc": "franco", "pound": "libra", "dollar": "dólar", "mark": "marco"},
    },
    "address": {"street": STREETS},
    "telegram": {
        "office": {"Central": "Central", "Bourse": "Bourse", "Ritz": "Ritz", "Gare du Nord": "Gare du Nord",
                   "Opera": "Opéra"},
        "sender": NAMES,
        "recipient": RECIPIENTS,
    },
    "room_service": {"item": {
        "coffee": "café", "tea": "té", "croissants": "cruasanes", "omelette": "tortilla francesa",
        "consomme": "consomé", "sole meuniere": "lenguado a la meunière", "oysters": "ostras",
        "chateaubriand": "chateaubriand", "ice": "hielo", "cognac": "coñac", "Clicquot 1904": "Clicquot 1904",
        "Pommery 1906": "Pommery 1906"}},
    "lift_log": {"direction": {"up": "subida", "down": "bajada"}},
    "guest_card": {
        "favourite_drink": {
            "Byrrh": "Byrrh", "Calvados": "Calvados", "Vichy water": "agua de Vichy", "a Kir": "un Kir",
            "absinthe, louched": "absenta, con su agua", "any Bordeaux": "cualquier Burdeos",
            "barley water": "agua de cebada", "beer from Strasbourg": "cerveza de Estrasburgo",
            "cafe au lait": "café con leche", "green Chartreuse": "Chartreuse verde",
            "hot chocolate": "chocolate caliente", "lemonade on ice": "limonada con hielo",
            "tea with three lumps": "té con tres terrones"},
        "pet": {
            "a canary that sings Offenbach": "un canario que canta Offenbach",
            "a dachshund in a knitted jumper": "un teckel con suéter de punto",
            "a ferret, undeclared": "un hurón, sin declarar",
            "a goldfish in a travelling bowl": "un pez de colores en pecera de viaje",
            "a greyhound afraid of pigeons": "un galgo que teme a las palomas",
            "a hedgehog, for the garden": "un erizo, para el jardín",
            "a parrot that swears in Latin": "un loro que jura en latín",
            "a tortoise named Achille": "una tortuga llamada Achille",
            "none, but asks after yours": "ninguno, pero pregunta por el de usted",
            "two Siamese cats": "dos gatos siameses"},
        "habit": {
            "asks the time and argues with the answer": "pregunta la hora y discute la respuesta",
            "brings his own teaspoon": "trae su propia cucharilla",
            "complains about the soup, then orders more": "se queja de la sopa y luego pide más",
            "counts the stairs out loud": "cuenta los escalones en voz alta",
            "keeps a diary in code": "lleva un diario en clave",
            "naps in the reading room": "duerme la siesta en la sala de lectura",
            "reads the menu like a novel": "lee la carta como una novela",
            "rearranges the furniture": "cambia los muebles de sitio",
            "sleeps with the window open in January": "duerme con la ventana abierta en enero",
            "whistles in the corridors": "silba por los pasillos",
            "writes to the newspapers": "escribe a los periódicos"},
        "desk_remark": {
            "A delight, by all accounts but his own.": "Un encanto, según todos menos él.",
            "Always settles. Eventually.": "Siempre paga. Tarde o temprano.",
            "Charming. Sings in the bath.": "Encantador. Canta en el baño.",
            "Do not seat near the Baroness.": "No sentarlo cerca de la baronesa.",
            "Has asked for the moon. Twice.": "Ha pedido la luna. Dos veces.",
            "Never before noon.": "Nunca antes del mediodía.",
            "No complaints. Suspicious.": "Ninguna queja. Sospechoso.",
            "Prefers the garden side.": "Prefiere el lado del jardín.",
            "Tips the cat, not the staff.": "Da propina al gato, no al personal."},
    },
}

# Applied in order to telegram.text: whole phrases first, then the noise words. "PAGO EN LA " is eleven characters,
# like "PAYMENT TO ", so chapter VI's substr(text, 12, 5) still reads the account number.
NOISE_WORDS = [("TOMORROW", "MANANA"), ("ARRIVE", "LLEGO"), ("SEND", "ENVIE"), ("MONEY", "DINERO"), ("LOVE", "BESOS"),
               ("MOTHER", "MADRE"), ("ILL", "ENFERMA"), ("TRAIN", "TREN"), ("DELAYED", "RETRASADO"),
               ("CONTRACT", "CONTRATO"), ("SIGNED", "FIRMADO"), ("REGARDS", "SALUDOS"), ("WEATHER", "TIEMPO"),
               ("FINE", "BUENO"), ("BUY", "COMPRE"), ("SELL", "VENDA"), ("SHARES", "ACCIONES")]
TELEGRAM = [
    ("READING THE NOISE", "OLVIDE EL RUIDO"),
    ("THE CODE IS THE FIRST FOUR WORDS", "LA CLAVE SON LAS CUATRO PRIMERAS PALABRAS"),
    ("AS ALWAYS MY FIRST ORDER BEFORE DAWN", "COMO SIEMPRE MI PRIMER PEDIDO ANTES DEL ALBA"),
    ("SHARES SOLD STOP PROCEEDS TO FOLLOW", "ACCIONES VENDIDAS STOP EL IMPORTE SEGUIRA"),
    ("STOP TEA LAST THING", "STOP UN TE LAST THING"),
    ("STOP COGNAC LAST THING", "STOP UN CONAC LAST THING"),
    ("STOP CONSOMME LAST THING", "STOP UN CONSOME LAST THING"),
    ("LAST THING BEFORE DAWN AS ALWAYS", "LO ULTIMO ANTES DEL ALBA COMO SIEMPRE"),
    ("SELL THE HERD STOP BUY WHEAT", "VENDA EL GANADO STOP COMPRE TRIGO"),
    ("PAYMENT RECEIVED", "PAGO RECIBIDO"),
    ("PAYMENT TO ", "PAGO EN LA "),
    (" RECEIVED", " RECIBIDO"),
] + NOISE_WORDS

VOCAB = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | {tr for _, tr in NOISE_WORDS} | set(
    "STOP OLVIDE EL RUIDO LA CLAVE SON LAS CUATRO PRIMERAS PALABRAS COMO SIEMPRE MI PRIMER PEDIDO ANTES DEL ALBA "
    "ACCIONES VENDIDAS IMPORTE SEGUIRA UN TE CONAC CONSOME LO ULTIMO VENDA GANADO COMPRE TRIGO PAGO RECIBIDO EN "
    "CLICQUOT POMMERY KRUG".split())

# The eggs' lines as this database quotes them (lowercase fragments, in the order of badges.js FILM_LINES).
FILM_LINES = ["volveré", "rosebud", "oferta que no pudo rechazar", "mejor en casa que en ningún sitio",
              "traje de hojalata", "me importa un bledo", "veo muertos", "houston", "elemental, inspector",
              "que la fuerza", "así como así", "mi amiguito", "me habla a mí", "no hay cuchara", "bond, jean bond"]
