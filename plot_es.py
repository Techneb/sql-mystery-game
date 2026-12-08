"""El caso del Ritz: the Spanish overlay of plot.py's learn text (UTF-8 NFC). Keys as plot.OVERLAY_KEYS.

P4: the database is Spanish (db_es.py), so values a student types or searches are written as that data holds them
(Place Vendôme, Opéra, libra, joyero, la Lágrima del cielo). SQL_LABELS, LIKE and DISCOVERY put plot.py's SQL and
discovery needles in the data's words. Terms: docs/i18n/terms.md. Telegrams are upper-case ASCII."""

# CASE labels of chapter VII's four boxes, as the story's table names them.
SQL_LABELS = {"night": "madrugada", "morning": "mañana", "afternoon": "tarde", "evening": "noche"}

# Every LIKE pattern of plot.py's learn solutions and traps, in the data's words and the same case (terms.md, 5).
LIKE = {"%neighbouring%": "%vecina%", "%heard%": "%oyó%", "%know%": "%sabe%", "%Comtesse%": "%condesa%", 
  "%sapphire%": "%zafiro%", "%Blue Star%": "%Lágrima del cielo%", "%balcony%": "%balcón%", "%porter%": "%portero%",
  "%lift%": "%ascensor%", "%calling card%": "%tarjeta de visita%", "%pillow%": "%almohada%", "%thief%": "%ladrón%", "%heard the lift%": "%oyó el ascensor%",
  "%Comtesse de Cagliostro%": "%condesa de Cagliostro%", "%de Cagliostro%": "%de Cagliostro%",
  "%Cagliostro%": "%Cagliostro%", "%A. L.%": "%A. L.%", "%Duroc%": "%Duroc%", "%Marcel%": "%Marcel%",
  "PAYMENT TO %": "PAGO EN LA %", "PAYMENT%": "PAGO%",
}

# Each chapter's discovery needles and notes, in plot.py's order.
DISCOVERY = {
  1: [dict(must_contain="18 de mayo", note="Duroc dice que el ascensor se oyó a las 02:10, pasada la medianoche: el robo está archivado el 18, no el 17.")],
  2: [dict(must_contain="suite vecina", note="El informe: el ladrón vino de la suite vecina, la más cara del piso, la noche del 17.")],
  3: [dict(must_contain=["{plate_prefix}", "monedas inglesas"], note="Ashcombe: la placa empezaba por {plate_prefix}, y el hombre pagó en monedas inglesas."),
      dict(must_contain="libra", note="El libro de carreras anota la moneda de cada carrera: las monedas inglesas son 'libra'.")],
  4: [dict(note="La semana del taxi, del 13 al 19: una dirección aparece tres veces.")],
  5: [dict(note="El id de la dirección."),
      dict(note="Sus cinco huéspedes, uno de ellos joyero.")],
  6: [dict(note="La cuenta del joyero: {fence_account}."),
      dict(note="Lo que pagó a cada cuenta en mayo. Señuelos: el pago más grande, el mayor total (cuatro pagos a una cuenta) y una segunda cuenta pagada en tres partes pequeñas.")],
  7: [dict(note="Las cuatro casillas de Ganimard, contadas: la más tranquila es la tarde (36), y no la madrugada."),
      dict(note="La casilla más tranquila es la tarde (las carreras de Longchamp): treinta y seis telegramas. La ficha de Ortega da la letra, la R."),
      dict(note="Cuatro telegramas firmados R. ese día, uno por casilla; tres se leen igual. Solo el de la tarde está en la casilla más tranquila.")],
  8: [dict(note="El telegrama nombra su primer pedido antes del alba: {champagne}.")],
  11: [dict(note="El ascensor esa noche: una suite llamó a las 02:05 (bajada) y a las 03:10 (subida), y nada entre las dos.")],
}

TEXT = {
 1: dict(
  title="La noche del 17",
  story="*Las cuatro de la madrugada, en los archivos de la Prefectura.* **Ganimard** vuelve del Ritz con el cuello desabrochado y el humor todavía peor. Deja caer sobre tu mesa un montón de informes de policía: *todos los robos, estafas y paraguas perdidos de París esta primavera.*\n\n*«**Uno de estos es el nuestro**, escribano. **Marcel Duroc**, el portero de noche, pasó toda la noche en el vestíbulo. No duerme nunca y no olvida nada.»*",
  objective="¿Cuál es nuestro informe, archivado con esa fecha?",
  answer_form="el id del informe",
  telegram="MI QUERIDO GANIMARD STOP ENCONTRO USTED EL INFORME STOP EL BALCON ERA UNA DELICIA STOP DEJE MI TARJETA EN LA ALMOHADA STOP A L"),
 2: dict(
  title="La suite vecina",
  story="**Ganimard** vuelve a dejar sobre tu mesa el informe que encontraste. *«Está todo ahí, escribano, si lo lee como es debido. A mí no me pagan por leer dos veces.»*\n\nEl Ritz ha enviado su *registro*: cada huésped, cada suite y cada precio desde enero.",
  objective="El informe dice de dónde vino el ladrón. ¿Quién dormía allí esa noche?",
  answer_form="el nombre del huésped",
  telegram="MI QUERIDO GANIMARD STOP SU SENORIA RONCA STOP CRUCE SU BALCON DOS VECES Y NI SE MOVIO STOP SU AYUDA DE CAMARA DUERME MENOS STOP PREGUNTELE POR MI ABRIGO STOP A L"),
 3: dict(
  title="Una placa en la oscuridad",
  story="**Su Señoría**, despertado al alba, está disgustado pero resulta útil. *«Mi ayuda de cámara vio al hombre»*, dice, *«y ya le he contado a su inspector lo que vio. Léalo, si duda de la memoria de un par de Inglaterra.»*\n\nLa compañía de taxis apunta cada carrera en su libro de carreras. **Ganimard** quiere **el taxi que se llevó a nuestro hombre**.",
  objective="Lee lo que el vecino le contó a Ganimard y luego encuentra el taxi.",
  answer_form="la placa",
  telegram="MI QUERIDO GANIMARD STOP EL TAXI OLIA A PUROS STOP EL TAXISTA CONOCE EL CAMINO STOP YA ME HA LLEVADO ALLI OTRAS VECES STOP LEA SU SEMANA STOP A L"),
 4: dict(
  title="La semana del taxi",
  story="**Ganimard** resopla al ver la placa. *«Un caballero ladrón no para taxis en la calle, escribano. Tiene uno, con un taxista pagado para olvidar adónde va. Pero la compañía paga al mismo taxista para que lo apunte todo.»*\n\nEl libro recoge unas sesenta carreras de ese taxi en la semana del robo, del 13 al 19 de mayo. *«Un ladrón con un plan visita a su receptador antes del golpe. Encuéntreme **la dirección a la que ese taxi volvía una y otra vez**. No quiero la lista. Quiero la dirección.»*",
  objective="¿Adónde iba una y otra vez el taxi del capítulo III, la semana del robo?",
  answer_form="la dirección",
  telegram="MI QUERIDO GANIMARD STOP TRES VECES A LA MISMA PUERTA STOP LA COSTUMBRE ES ENEMIGA DEL ARTE STOP LA CASA TIENE CINCO HUESPEDES Y UNO DE ELLOS TIENE UNA LUPA STOP A L"),
 5: dict(
  title="La casa de huéspedes",
  story="La dirección es una casa de huéspedes: cinco huéspedes y una patrona que *no ha visto nada desde 1889*.\n\n**Ganimard** quiere al joyero que hay entre ellos. En París, todo receptador dice ser joyero.",
  objective="¿Quién es el joyero de la dirección del capítulo IV?",
  answer_form="el nombre de la persona",
  telegram="MI QUERIDO GANIMARD STOP GRIMAUD ME PAGO BIEN Y SIN DEMORA STOP TIENE CUENTA EN EL CREDIT LYONNAIS STOP PAGA A MUCHISIMA GENTE STOP A L"),
 6: dict(
  title="Sigue los francos",
  story="El joyero tiene cuenta en el *Crédit lyonnais*, y **Ganimard** trae una orden judicial, así que el banco no esconde nada. Su libro mayor tiene una línea por transferencia: la cuenta que pagó, la cuenta que cobró, la suma y el día.\n\n*«Un receptador paga a un ladrón en tres partes, escribano: una antes del golpe, una por el silencio y una para el camino. El banco ni pestañea ante sumas pequeñas. Y de todos los hombres a los que pagó así en mayo, **el nuestro fue el mejor pagado**.»*",
  objective="De las cuentas a las que el joyero del capítulo V pagó en tres partes en mayo, ¿cuál recibió más?",
  answer_form="el número de cuenta",
  telegram="MI QUERIDO GANIMARD STOP TRES PARTES Y LA MEJOR TAJADA STOP VA USTED APRENDIENDO STOP HE CONFIRMADO LA RECEPCION POR CABLE DESDE LA OFICINA DE TELEGRAFOS DEL RITZ EN SU HORA MAS TRANQUILA STOP EL EMPLEADO DE ALLI NO LEE NADA STOP A L"),
 7: dict(
  title="La hora más tranquila",
  story="Lupin escribió que confirmó el pago por telegrama desde la oficina de telégrafos del Ritz, en su hora más tranquila. La oficina envió ciento setenta y tantos telegramas el 18, y su empleado es *demasiado orgulloso para haber leído ninguno*.\n\n**Ganimard** no cuenta las horas como tú. Su día tiene cuatro casillas:\n\n| Casilla | Desde | Antes de |\n| Madrugada | 00:00 | 06:00 |\n| Mañana | 06:00 | 12:00 |\n| Tarde | 12:00 | 18:00 |\n| Noche | 18:00 | medianoche |\n\n*«La casilla más tranquila es la que tiene menos telegramas, escribano. Su telegrama está en ella. Firma con una sola letra, que es una más de las que necesita. ¿Qué letra? Pregúntele al **señor Ortega**: su ficha está en el archivo de Sospechosos, y la oficina lleva toda la semana oyendo su queja.»*",
  objective="Encuentra el telegrama que Lupin firmó en la oficina de telégrafos del Ritz el 18, en la más tranquila de las cuatro casillas de Ganimard.",
  answer_form="el id del telegrama",
  telegram="MI QUERIDO GANIMARD STOP LEYO USTED MI CABLE STOP COMO SIEMPRE MI PRIMER PEDIDO ANTES DEL ALBA STOP UN HOMBRE DE COSTUMBRES ES UN HOMBRE CON NUMERO DE HABITACION STOP A L"),
 8: dict(
  title="El primer pedido antes del alba",
  story="**Ganimard** lee en voz alta el telegrama que encontraste en el capítulo VII: *«como siempre mi primer pedido antes del alba»*. También nombra la bebida.\n\n*«Un hombre de costumbres es un hombre con número de habitación, escribano. Y antes del alba, a mi edad, quiere decir antes de las seis.»*",
  objective="El telegrama del capítulo VII describe una costumbre. ¿De quién era esa costumbre el 18?",
  answer_form="el nombre del huésped",
  telegram="MI QUERIDO GANIMARD STOP GARE DU NORD NUEVE Y QUINCE STOP NO LLEGUE TARDE STOP LA LAGRIMA DEL CIELO MANDA SALUDOS DESDE LONDRES STOP CAPITULO IX SI SE ATREVE STOP A L"),
 9: dict(
  title="El baúl",
  story="**Ganimard** se ha ido a casa con su gato: su preso salió andando del *Depósito de la Prefectura* el 21, y al gendarme que se lo llevó no lo han encontrado. *Tú no te has ido a casa.*\n\nLa Lágrima del cielo *«manda saludos desde Londres»*. El expreso de Calais salió de la Gare du Nord el 19, y en él iba el par de Inglaterra del capítulo II con su ayuda de cámara, **Bertram Hobbs**, su doncella, **Ada Pringle**, y sus baúles. Cada uno de los tres tenía un boleto. La *Compagnie du Nord* anota cada baúl con el nombre de un dueño y un número de boleto, y nadie comprueba que los dos concuerden.",
  objective="Entre los baúles etiquetados a nombre del vecino, encuentra el que viajó con el boleto de alguien ajeno a su casa.",
  answer_form="el número del baúl",
  telegram="MI QUERIDO ESCRIBANO STOP SU SENORIA PASO LA PIEDRA POR LA ADUANA CON LA CONCIENCIA LIMPIA STOP EL BOLETO LO COMPRO UN CLIENTE HABITUAL STOP NUNCA NOS HA VISTO JUNTOS STOP A L"),
 10: dict(
  title="Nunca vistos juntos",
  construct="Autocombinación",
  story="El boleto que no era de nadie de la casa de Su Señoría se pagó al contado. El empleado de la taquilla solo recuerda *«un cliente habitual, monsieur, inglés, un abrigo excelente»*, y esa descripción vale para la mitad del segundo piso del Ritz.\n\nEntre los clientes habituales están la **señora de Almagro**, **M. Sernine** y el caballero del capítulo VIII. Tienes *una sospecha de las de teatro*: **dos nombres, un solo hombre**. Y un solo hombre no puede dormir en dos suites la misma noche.",
  objective="Encuentra al cliente habitual (seis estancias o más) que nunca ha dormido en el Ritz la misma noche que el caballero del capítulo VIII.",
  answer_form="el nombre del huésped",
  telegram="MI QUERIDO ESCRIBANO STOP BLAKENEY LAS SEMANAS IMPARES GREY LAS PARES STOP EL CONSERJE NUNCA SE DIO CUENTA STOP LA NOCHE DEL 17 MI SUITE ESTUVO MUY SILENCIOSA DURANTE UNA HORA STOP A L"),
 11: dict(
  title="El silencio",
  story="**Ganimard** ha vuelto a su mesa y quiere saber **quién estaba fuera de su suite cuando desapareció el zafiro**. Una suite del Ritz nunca está del todo silenciosa de noche: el ascensorista anota cada llamada, el servicio de habitaciones cada pedido, y la oficina de telégrafos cada telegrama cargado a una suite.\n\nPuestos uno al lado del otro, los tres libros muestran una suite del segundo piso que se queda en silencio durante una hora, más o menos cuando el portero oyó el ascensor, a las 02:10. No es la única suite silenciosa. **M. Velmont** pinta de noche, en su estudio, y muchas veces no vuelve al Ritz hasta el alba.",
  objective="¿Qué suite se quedó en silencio la noche del robo?",
  answer_form="el número de la suite",
  telegram="MI QUERIDO ESCRIBANO STOP UNA HORA Y CINCO MINUTOS STOP EL BALCON LA PIEDRA EL TAXI EL JOYERO Y DE VUELTA PARA EL CHAMPAN STOP Y LOS CUARENTA MIL FRANCOS STOP ADONDE CREE USTED QUE FUERON STOP A L"),
 12: dict(
  title="Sigue el dinero",
  story="Los cuarenta mil francos no se quedaron en la cuenta fantasma del capítulo VI. Siguieron adelante, por cuentas fantasma de otros tres bancos, hasta entrado junio. Lo que sabe **Ganimard**:\n\n| El camino | |\n| Empieza | en la cuenta fantasma del capítulo VI, cuarenta mil francos |\n| Primer movimiento | el 20 de mayo, y después cada tres días más o menos |\n| En cada puerta | se queda un dos por ciento: la cuenta siguiente recibe noventa y ocho |\n| Una puerta | se pagó en dos mitades, el mismo día |\n| Puertas | siete |\n\nSigue el noventa y ocho por ciento, y solo el noventa y ocho por ciento, y **lee el nombre de la última cuenta**. A Ganimard no le va a gustar.",
  objective="Sigue el noventa y ocho por ciento desde la cuenta del capítulo VI, siete puertas más allá. ¿De quién es la última cuenta?",
  answer_form="el nombre de la persona",
  telegram="MI QUERIDO GANIMARD STOP EL SEGURO PAGA TRESCIENTOS MIL POR UNA PIEDRA QUE VALE CUARENTA MIL STOP LA ARITMETICA ES EL MAYOR DE LOS CRIMENES STOP A L"),
}

STEP1 = dict(
  board="Fecha del robo",
  answer_form="la fecha",
  objective="El señor Duroc sabe qué noche fue. ¿Con qué fecha está archivado el robo?",
  where="Lee lo que el portero de noche contó a la policía en `interview`. Dice cuándo oyó el ascensor. ¿En qué fecha cae esa hora?",
)

BOARD = {
  1: "Informe de policía", 2: "El vecino", 3: "Placa", 4: "Dirección del receptador", 5: "El receptador",
  6: "Cuenta fantasma", 7: "El telegrama de Lupin", 8: "El alias de Lupin", 9: "El baúl", 10: "Segundo alias",
  11: "Suite silenciosa", 12: "Adónde fue el dinero",
}

EXPLAIN = {
  8: "Numera por hora los pedidos del 18 de cada suite: la suya es la suite cuyo PRIMER pedido es el champán, antes de las seis (Ortega también lo bebió esa noche, pero después de un café). El registro da el nombre del huésped de esa suite.",
  9: "Pon cada baúl de Ashcombe junto al boleto con el que viajó y el nombre del titular de ese boleto, y quédate con aquel cuyo titular no es Su Señoría, ni su ayuda de cámara, ni su doncella: el caballero desconocido que pagó al contado.",
  10: "Los clientes habituales tienen seis estancias o más. Dos estancias comparten una noche cuando cada huésped entra antes de que salga el otro; quédate con el cliente habitual que nunca comparte una con Blakeney. Almagro y Sernine comparten una noche con él (el 11 de enero, y la semana del robo), así que queda un nombre: el mismo hombre, con dos nombres.",
  11: "Reúne los tres libros de la noche en una sola lista de (suite, hora); LAG da a cada suceso el anterior de la misma suite. La suite silenciosa tiene un suceso a las 02:10 o antes, cuando el portero oyó el ascensor, y nada más hasta las 03:10 o después, una hora más tarde. La suite de Velmont pasa más tiempo en silencio, de las 02:30 a las 05:55, pero solo después del ascensor que oyó el portero.",
  12: "Suma las transferencias de cada cuenta a cada contraparte después del robo (un salto se pagó en dos mitades). Desde los {chain_amount} francos de la cuenta fantasma, sigue solo la transferencia que vale el 98 por ciento de la anterior, al franco (la otra operación que una cuenta fantasma hizo ese día queda descartada), siete saltos más allá, y lee el titular.",
}

WHERE = {
  1: "Ya tienes la fecha. Ahora busca en `police_report`: el lugar, el tipo de delito y esa fecha dejan un solo informe.",
  2: "Vuelve a leer el informe del robo del capítulo I: describe la suite de la que vino el ladrón. `hotel_register` dice quién durmió en cada suite, qué noches y a qué precio. Un huésped durmió en una suite una noche dada si llegó esa noche o antes y se fue después.",
  3: "Lee lo que el vecino le contó a Ganimard en `interview`: su ayuda de cámara vio parte de la placa y cómo pagó el hombre. `cab_ride` tiene una columna para cada cosa, y otra para la fecha.",
  4: "Toma la placa del capítulo III y lista todas las carreras que hizo esa semana. Una dirección de destino se repite, así que cuenta las carreras por dirección.",
  5: "La dirección del capítulo IV tiene su propio id en `address`. `person` apunta a él: una de las personas que viven allí tiene un oficio que encaja.",
  6: "Parte de la cuenta del propio joyero en `bank_account` y sigue con sus pagos de mayo en `bank_transaction`. «En tres partes» quiere decir tres pagos a la misma cuenta, así que agrupa por la cuenta que los recibió.",
  7: "Antes de elegir casilla, cuenta los telegramas del Ritz del 18 en cada una de las cuatro casillas de Ganimard, con CASE WHEN dentro de un GROUP BY. La casilla más tranquila no es la que casi todo el mundo supone. La ficha de un sospechoso da la letra de la firma.",
  8: "Vuelve a leer el telegrama del capítulo VII: nombra una bebida y una costumbre. El telegrama va en mayúsculas, pero `room_service` escribe la bebida en letras normales. Numera por hora los pedidos del 18 de cada suite y busca una suite cuyo primer pedido coincida. El registro da el nombre de su huésped.",
  9: "Pon cada baúl del vecino junto al boleto con el que viajó y el nombre del titular de ese boleto. Luego pregúntate quién es de su casa y quién no.",
  10: "Busca primero a los clientes habituales, los huéspedes con seis estancias o más. Dos estancias comparten una noche cuando cada una empieza antes de que termine la otra, así que combina `hotel_register` consigo misma con esa condición.",
  11: "Una suite puede hacer ruido en tres libros: el ascensor, el servicio de habitaciones y los telegramas. Pon los sucesos de esa noche de los tres en una sola lista y usa LAG para medir, en cada suite, el tiempo pasado desde su suceso anterior.",
  12: "Parte de la cuenta del capítulo VI. En cada paso, sigue la única transferencia que vale el 98 por ciento de la anterior. Algunas transferencias se pagan en partes, así que primero súmalas por par de cuentas. WITH RECURSIVE repite el paso.",
}

HOWTO = {
  1: ["El relato nombra a un solo testigo, el portero de noche Marcel Duroc. Lee su declaración en `interview` antes de tocar los informes.",
      "Oyó el ascensor a las dos y diez. Pasada la medianoche ya es el día siguiente, así que el robo está archivado con fecha del 18 de mayo, no del 17 del título del capítulo.",
      "En `police_report`, filtra tres columnas a la vez con WHERE y AND: el lugar (el Ritz), el tipo (un robo) y esa fecha. Queda una fila, y su id es la respuesta.",
      "LIKE con las palabras del caso (zafiro, balcón, tarjeta de visita) es la trampa. Cada palabra aparece también en otros informes, e incluso entre los robos del Ritz cada una coincide con al menos otro más, archivado el 17 o el 19. Solo la fecha los distingue."],
  2: ["Lee la descripción del informe del robo del capítulo I. Dice que el ladrón pasó por el balcón de la suite vecina, la más cara del piso, y que el ascensor se oyó a las 02:10: la noche del 17 al 18.",
      "`hotel_register` tiene una fila por estancia. Quédate con el segundo piso y con las estancias que cubren esa noche: entrada el 17 o antes, salida después. Quedan siete estancias.",
      "Ordénalas por precio, de mayor a menor (ORDER BY price DESC), y quédate con la primera fila con LIMIT 1. Su huésped es la respuesta.",
      "La trampa es ordenar por precio sin las fechas. El registro empieza en enero, y las estancias más caras de ese piso fueron en otros meses, con otros nombres."],
  3: ["Su Señoría le contó a Ganimard lo que vio su ayuda de cámara. Su declaración está en `interview`, a su propio nombre: el ayuda de cámara vio cómo empezaba la placa, y el hombre le pagó al taxista en monedas inglesas.",
      "`cab_ride` tiene una columna para cada dato: `plate`, `currency` y `date`. SELECT DISTINCT currency muestra que las monedas inglesas se escriben 'libra'.",
      "LIKE con un % detrás del comienzo conocido encuentra todas las placas que empiezan así. Añade el 18 y la moneda, y queda un solo taxi.",
      "Cada condición cierra una trampa. El patrón por sí solo coincide con decenas de taxis y unas cuatro mil carreras. Sin la fecha, cien y pico de esas carreras se pagaron en libras, seis de ellas el 17. Y el 18 un segundo taxi sale de la plaza que nombra el ayuda de cámara, a las 02:30, pagado en francos."],
  4: ["Parte de la placa que encontraste en el capítulo III y de la semana que da el relato, del 13 al 19 de mayo (BETWEEN sobre `date`).",
      "Ese taxi hizo unas sesenta carreras esa semana, demasiadas para leerlas una a una. GROUP BY dropoff junta las carreras a cada dirección, y COUNT(*) las cuenta.",
      "Quédate con los grupos con HAVING COUNT(*) >= 3 (u ordena por el recuento, como hace la primera consulta de abajo): una dirección aparece tres veces y otras dos, dos veces. Esa es la puerta del receptador.",
      "La trampa es la carrera de la noche del robo. Esa noche el taxi deja a su hombre en Montmartre, sin calle anotada. Las tres visitas al receptador son de día, el 13, el 14 y el 16, antes del golpe."],
  5: ["La dirección del capítulo IV tiene su propia fila en `address`, separada en un número y una calle. Esa fila tiene un id.",
      "`person` no guarda la calle, solo `address_id`. Un JOIN de `person` con `address` ON person.address_id = address.id lista los cinco huéspedes que prometía el relato.",
      "Uno de ellos declara el oficio que Ganimard espera de un receptador: occupation = 'joyero'. El nombre de ese huésped es la respuesta.",
      "Una subconsulta hace el mismo trabajo: busca primero el id de la dirección y luego las personas cuyo address_id es ese. Las dos primeras consultas de abajo lo hacen así."],
  6: ["El joyero del capítulo V tiene una cuenta en `bank_account`, unida a él por `person_id`.",
      "Sus pagos son las filas de `bank_transaction` cuyo account_id es esa cuenta; la cuenta que cobra es `counterparty_id`. Quédate con mayo, del 1 al 31. La solución combina las tres tablas en una sola consulta; también sirve buscar primero su número de cuenta, como hacen las consultas de abajo.",
      "«En tres partes» quiere decir tres pagos a la misma cuenta: GROUP BY counterparty_id y luego HAVING COUNT(*) = 3.",
      "Dos cuentas cobraron así. «El mejor pagado» es el total más alto, así que ORDER BY SUM(amount) DESC LIMIT 1.",
      "Sin el recuento de tres caes en un señuelo: el pago más grande es una sola transferencia, y el mayor total de mayo son cuatro pagos a otra cuenta."],
  7: ["El telegrama de Lupin del capítulo VI dice que envió su telegrama desde la oficina de telégrafos del Ritz «en su hora más tranquila». El relato explica qué quiere decir «tranquila»: de las cuatro casillas de Ganimard, la que tiene menos telegramas del Ritz el 18.",
      "La hora de cada telegrama está en `telegram.time`. CASE WHEN convierte una hora en su casilla: antes de las 06:00 madrugada, antes de las 12:00 mañana, antes de las 18:00 tarde, y si no noche. Los WHEN se prueban en orden, así que un telegrama de las 09:30 no cumple la primera condición y cae en la mañana.",
      "GROUP BY sobre esa casilla y COUNT(*) dan cuatro números, uno por casilla. Léelos antes de suponer nada. La madrugada está concurrida, y la tarde es la que tiene menos telegramas, porque París estaba en el hipódromo de Longchamp.",
      "La ficha de Ortega en el archivo de Sospechosos da la letra de Lupin, la R. Ese día se firmaron con una R. cuatro telegramas del Ritz, uno en cada casilla, y tres de ellos se leen igual, así que el texto no te dirá cuál es el suyo.",
      "Quédate con el telegrama firmado R. que está en la casilla más tranquila, la tarde. Su id es la respuesta. La suposición «un ladrón envía sus telegramas de madrugada» elige el telegrama R. de la madrugada, que no es el suyo."],
  8: ["El telegrama del capítulo VII dice «como siempre mi primer pedido antes del alba» y nombra un champán. Ganimard añade que antes del alba quiere decir antes de las seis.",
      "`room_service` guarda todos los pedidos del 18 con su suite y su hora. «Primer pedido» es el pedido más temprano de cada suite. RANK() OVER (PARTITION BY suite ORDER BY time) numera los pedidos de cada suite desde 1 y vuelve a empezar en 1 con la suite siguiente.",
      "Quédate con las filas de rango 1 cuyo artículo es ese champán (el libro lo escribe en letras normales, no en las mayúsculas del telegrama) y cuya hora es anterior a las 06:00. Queda una suite.",
      "El servicio de habitaciones conoce suites, no nombres. `hotel_register` dice quién durmió en esa suite del segundo piso la noche del 18 (entrada el 18 o antes, salida después). Ese huésped es la respuesta.",
      "El rango cierra dos trampas que llevan a la misma suite equivocada, la de Ortega. Bebió el mismo champán antes del alba, más temprano que nadie, pero después de un café: para él fue el segundo pedido, así que no tiene rango 1."],
  9: ["`luggage` lista cada baúl con el nombre de su etiqueta (`owner_name`) y el boleto con el que viajó (`ticket_id`). Quédate con los baúles etiquetados a nombre del vecino del capítulo II: son ocho.",
      "Combina cada baúl con `train_ticket` por ticket_id, y el boleto con `person` por person_id, para leer el nombre del titular del boleto.",
      "Su casa son tres personas: Su Señoría, su ayuda de cámara y su doncella, nombrados en el relato. NOT IN los quita y queda un baúl: viajó con el boleto de alguien de fuera.",
      "Un baúl solo en su boleto, o un titular visto una sola vez, llaman la atención pero no prueban nada: el baúl de la doncella viaja solo con el boleto de ella, así que cualquiera de los dos atajos devuelve dos baúles. Lo que hay que comprobar es el nombre del titular."],
  10: ["El telegrama del capítulo IX dice que el boleto lo compró un cliente habitual. Los clientes habituales tienen seis estancias o más: GROUP BY guest_name HAVING COUNT(*) >= 6 en `hotel_register`. Son cien y pico nombres.",
       "Dos estancias comparten una noche cuando cada una empieza antes de que termine la otra: a.checkin < b.checkout AND b.checkin < a.checkout. Combinar el registro con las estancias del caballero del capítulo VIII según esa regla lista a todos los que durmieron en el Ritz una noche en que él estaba.",
       "Quédate con los clientes habituales que faltan en esa lista (un LEFT JOIN con IS NULL, o NOT IN). Almagro y Sernine coincidieron con él al menos una vez cada uno, así que queda un cliente habitual: el mismo hombre con un segundo nombre.",
       "Su suite, su precio o la duración de sus estancias no llevan a ninguna parte: su suite tuvo otros huéspedes antes de mayo, nadie más paga su precio, y su ritmo de seis noches señala a un desconocido. El segundo nombre solo aparece por las fechas que nunca se solapan."],
  11: ["El portero oyó el ascensor a las 02:10. El relato dice que una suite del segundo piso se quedó en silencio durante una hora hacia ese momento, en todos los libros.",
       "Tres libros recogen el ruido de una suite por la noche: `lift_log`, `room_service` y `telegram` (los telegramas cargados a una suite). UNION ALL apila sus pares (suite, hora) en una sola lista para el 18 antes de las 06:00.",
       "LAG(time) OVER (PARTITION BY suite ORDER BY time) pone cada suceso junto al anterior de la misma suite. El tiempo entre los dos es el silencio de esa suite.",
       "Un silencio que solo cubra las 02:10 no basta: el ascensor hizo una ronda por el piso a la 01:30 y otra a las 02:20, así que todas las suites del piso tienen uno. Quédate con el silencio que empieza a las 02:10 o antes y dura hasta las 03:10 o después, una hora después del ascensor que oyó el portero. Queda una suite; el libro del ascensor (la primera consulta de abajo) muestra que llamó a las 02:05 y otra vez a las 03:10.",
       "El silencio más largo es una trampa: la suite de Velmont pasa más tiempo en silencio, pero empieza después de que pasara el ascensor, mientras él pintaba. Contar las llamadas del ascensor es otra: una segunda suite solo llamó dos veces esa noche, a la 01:30 y a las 02:20, con cincuenta minutos entre una y otra. Y una suite puede estar silenciosa en el ascensor mientras pide la cena o envía un telegrama; por eso se apilan los tres libros antes de medir."],
  12: ["Parte de la cuenta fantasma del capítulo VI y de sus cuarenta mil francos, como dice la tabla del relato.",
       "Una puerta se pagó en dos mitades, así que primero suma las transferencias por par de cuentas: GROUP BY account_id, counterparty_id con SUM(amount), sobre las filas cuyo `type` es 'transferencia', desde el día del robo.",
       "WITH RECURSIVE repite un paso. La primera fila es la cuenta fantasma; cada fila siguiente es la transferencia que sale de la cuenta actual y vale el 98 por ciento del importe actual, con un franco de margen (ABS(amount - previous * 0.98) <= 1).",
       "Para en la séptima puerta (hop = 7) y combina esa cuenta con `bank_account` y `person` para leer el nombre de su titular.",
       "En esas mismas semanas corren otras transferencias grandes, y una cuenta del camino paga a otra persona el mismo día, así que seguir la transferencia más grande, o cualquier cuenta por encima de una suma, lleva a otra parte. La regla del 98 por ciento, con un franco de margen, es la que no se sale del camino."],
}

CAST = {
  "Lord Ashcombe": dict(
    bio="Par de Inglaterra. Colecciona relojes y agravios.",
    notes=[[3, "Estuvo en la Opéra hasta la una y dormía en el Ritz antes de las dos. Su ayuda de cámara vio salir por la puerta de servicio a un hombre con abrigo inglés."],
           [9, "Salió hacia Londres en el expreso de Calais del 19, con sus baúles."],
           [10, "Pasó la Lágrima del cielo por la aduana con la conciencia limpia, en un baúl que no había hecho él."]]),
  "Paul Sernine": dict(
    bio="Rentista. Nadie lo ha visto nunca pagar nada.",
    notes=[[10, "Cliente habitual del Ritz desde enero."],
           [11, "Durmió en el Ritz la noche del 11 de enero, la misma que Mr. Blakeney."]]),
  "Horace Velmont": dict(
    bio="Pintor de retratos de sociedad. Pinta sobre todo de noche.",
    notes=[[11, "Rara vez está en su suite después de anochecer."],
           [12, "Estuvo fuera de las 02:30 a las 05:55 la noche del robo, pintando a la mujer del prefecto. El prefecto lo confirma, dos veces."]]),
  "Raul Ortega": dict(
    bio="Ganadero. Lo firma todo con una rúbrica y una R.",
    notes=[[7, "Se queja de que la oficina de telégrafos del Ritz confunde una y otra vez sus telegramas con los de otro huésped, que también firma R."],
           [8, "Envió un telegrama a Buenos Aires desde la oficina de telégrafos del Ritz a las 06:20 del 18: por la mañana, según el reloj de Ganimard."],
           [9, "Bebe champán antes del alba, pero solo después de su café."]]),
  "Ines de Almagro": dict(
    bio="Viuda. Nunca viaja sin su doncella.",
    notes=[[10, "Clienta habitual del Ritz desde enero, nunca sin su doncella."],
           [11, "Durmió en el Ritz la noche del 11 de enero, la misma que Mr. Blakeney."]]),
  "Rupert Blakeney": dict(
    bio="Caballero ocioso, de Bath.",
    notes=[[9, "Su primer pedido antes del alba el 18: champán, como siempre."],
           [10, "Lleva un abrigo excelente, de los que recuerda un empleado de taquilla."],
           [11, "En el Ritz una semana sí y otra no desde enero, nunca las mismas noches que Mr. Grey."],
           [12, "Su suite estuvo en silencio de las 02:05 a las 03:10 la noche del robo."]]),
}

# keys stay plot.py's normalised English names
WRONG_SUSPECTS = {
  "paul sernine": "¿Un anagrama, Ganimard? Lupin es vanidoso, no estúpido. Sernine queda en libertad, con disculpas.",
  "horace velmont": "Velmont salió después del ascensor que oyó el portero, a pintar a la mujer del prefecto hasta el alba. El prefecto lo confirma, dos veces.",
  "raul ortega": "El señor Ortega presenta un recibo por el champán y un abogado para todo lo demás.",
  "ines almagro": "La señora se desmaya. La doncella no. Ninguna de las dos es Lupin.",
  "ashcombe": "Detienes al par de Inglaterra de la suite vecina. Es primo del prefecto. Qué apuro.",
  "arsene lupin": "Sí. ¿Con qué nombre? De eso se trata, precisamente.",
  "grey": "Mr. Grey dejó el hotel esta mañana. El conserje está seguro, porque Mr. Grey le dio propina.",
  "ganimard": "El inspector lee tu nota, se quita el sombrero y se lo vuelve a poner. «Fuera.»",
}
WRONG_DEFAULT = [
  "Ganimard lee tu nota dos veces y enciende la pipa. «No.»",
  "Al escribano anterior lo despidieron por menos. Inténtalo otra vez.",
  "Eso no, mon petit. Vuelve a mirar los datos.",
]

ENDINGS = dict(
  part1="Gare du Nord, 20 de mayo, 09:10. **Ganimard** llega antes de hora: *Lupin le había pedido que no llegara tarde.* Su mano cae sobre el hombro de **{lupin_alias}, Esq.**\n\n*«Monsieur {lupin_alias}. Queda usted detenido.»*\n\nEl caballero sonríe. *«Encantado, inspector.»* Deja que el inspector le quite de la mano el pequeño estuche de terciopelo. Ganimard lo abre. *Está vacío.*\n\nUn gendarme se lleva al preso esposado, que sigue sonriendo. Detrás de ellos sale el expreso de Calais, un día después que la Lágrima del cielo: *cruzó ayer, en un baúl.*",
  part2="La **condesa** recibe a **Ganimard** en su suite; la piedra, le recuerda, estaba asegurada en trescientos mil francos. Le ofrece té. Ganimard lo rechaza, *cosa que no había ocurrido nunca*, y deja sobre el escritorio el libro mayor del banco: vendida por cuarenta mil, asegurada en trescientos mil.\n\n*«Aritmética, inspector.»*\n\n*«Madame la Comtesse, queda usted detenida.»* El joyero no compró nada: los cuarenta mil eran de ella, y pasaron por siete puertas para volver a casa en forma de venta. Ella pide sus pieles. A ti te ascienden a una mesa con ventana. **Lupin**, desde Londres, envía un telegrama.",
)

# Respuestas a las respuestas equivocadas previsibles (plot.MISSES): por pregunta, id -> réplica de Ganimard.
MISSES = {
 "1step": {
  "decoy_date": "Esa fecha está en un informe con las palabras justas, escribano, pero no es la noche. El señor Duroc estaba allí: lea su declaración.",
  "hour": "Eso es una hora, escribano. ¿En qué fecha cae?"},
 1: {
  "other_day": "Un robo en el Ritz, escribano, archivado con otra fecha. Ya tiene la fecha: no se aparte de ella.",
  "not_theft": "Archivado en el Ritz con esa fecha, escribano, y allí no robaron nada. Mire el tipo de delito.",
  "elsewhere": "Un robo archivado con esa fecha, escribano, pero en otro lugar de París. El nuestro fue en el Ritz.",
  "date_again": "Esa es la fecha, escribano. Ahora, el informe archivado con ella."},
 2: {
  "no_night": "Nadie pagó más en esa planta, escribano, pero ¿cuándo? El registro empieza en enero, y al ladrón le bastó una noche.",
  "victim": "Madame es la víctima, escribano. El informe dice de dónde vino el ladrón: vuelva a leerlo.",
  "same_night": "En esa planta esa noche, escribano, y no era el único. El informe dice algo más sobre la suite.",
  "wrong_floor": "La cama más cara de la casa esa noche, escribano, y en otra planta. Vuelva a leer el informe."},
 3: {
  "other_start": "Pagado como lo vio el ayuda de cámara, escribano, y tomado en la plaza. Pero él también leyó cómo empezaba la placa.",
  "francs": "La plaza correcta y el comienzo correcto, escribano, y sigue sin ser su taxi. El ayuda de cámara se fijó en algo más.",
  "opera": "Ese taxi salió de la Ópera, escribano. Lea dónde estaba el ayuda de cámara.",
  "eve": "Pagado como lo vio el ayuda de cámara y con el comienzo correcto, escribano, pero otro día. La fecha es la primera ficha de su tablero.",
  "prefix": "Así empieza la placa, escribano. Quiero el resto."},
 4: {
  "night_ride": "Ahí fue el taxi aquella única noche, escribano. Pregunté adónde iba una y otra vez toda la semana.",
  "twice": "El taxi fue allí, escribano, pero no tantas veces como para llamarlo costumbre. Cuente las carreras.",
  "pickup": "Ahí subían los pasajeros, escribano. Pregunté dónde bajaba uno una y otra vez.",
  "plate": "Ese es el taxi, escribano. ¿Adónde iba una y otra vez?"},
 5: {
  "housemate": "Esa persona vive en la misma puerta, escribano, pero mire su oficio. Pregunté por el joyero.",
  "trade": "El oficio ya lo conozco, escribano. Quiero el nombre."},
 6: {
  "biggest_one": "El pago más gordo de una sola vez, escribano. Dije en tres partes.",
  "biggest_total": "El que más dinero recibió de todos, escribano, pero cuente los pagos.",
  "small_three": "Tres partes, escribano, pero pequeñas. De las cuentas pagadas en tres partes, ¿cuál recibió más?",
  "own": "Esa es su propia cuenta, escribano. Pregunté adónde fue el dinero.",
  "wires": "¿Un número sacado de un telegrama, escribano? El banco lleva un libro mayor. Úselo."},
 7: {
  "wrong_box": "Eligió la casilla antes de contar, escribano. Cuatro casillas: ¿cuál es la más tranquila?"},
 8: {
  "not_first": "Lo bebió antes del alba, escribano. ¿Fue lo primero que pidió? El telegrama dice el primero.",
  "bottle": "Esa es la botella, escribano. ¿Quién la pidió?"},
 9: {
  "household": "Ese baúl viajó con el boleto de su propio criado, escribano. Un ayuda de cámara o una doncella son de su casa.",
  "own_ticket": "Su baúl con su propio boleto, escribano. Nada raro en eso."},
 10: {
  "himself": "Nunca se cruzó consigo mismo en el pasillo, escribano, se lo concedo. Quiero al otro hombre.",
  "crossed_once": "Un cliente habitual, escribano, y casi un desconocido para él. Pero una vez no es nunca.",
  "six_nights": "¿Seis noches, escribano? Dije seis estancias."},
 11: {
  "lift_only": "Tranquila en el ascensor, escribano. Pero el ascensor es un libro de tres.",
  "late_silence": "Un silencio largo, escribano, pero no a la hora de nuestro ladrón. ¿Cuándo oyó el portero el ascensor?",
  "robbed": "El ladrón pasó por ahí, escribano. Pregunté qué suite se quedó en silencio."},
 12: {
  "big_transfer": "Una transferencia gorda, escribano, pero por otro camino. Siga el noventa y ocho por ciento, puerta a puerta.",
  "sender": "Él envió el dinero, escribano. No se lo quedó. ¿De quién es la última cuenta?",
  "jeweller": "El joyero pagó, escribano. Siga adónde fue el dinero después."},
}
