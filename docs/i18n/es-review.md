# Spanish review: El manual del escribano (2026-12-04)

Reviewed: the 19 pages of `site/learn/es/` against `site/learn/`, plus `site/i18n/es.js` and `bakery_es.py`, in worktree `agent-a4d57bfa59af8d3b7` (head 3b2f031). Criteria: meaning, SQL correctness, examples against their result tables, terminology (`docs/i18n/terms.md`, es.js), natural neutral Spanish, humanizer rules, spelling and punctuation.

Overall: the translation is faithful and reads well. Every adapted bakery example I checked still matches its result table (LIKE '%tarta de%', 'P%', the CASE order in ORDER BY, the bare-column answer in the PostgreSQL article, exercise 6). Tú is used throughout, there are no dashes, no added closers or triads, ¿ ¡ and accents are right, headings are in sentence case. What follows is what is left.

Tags: [error] meaning or SQL wrong, [unclear], [style].

## Across pages

1. [style] Placeholders inside inline code are translated on some pages and left in English on others. Translated: `columna LIKE 'patrón'`, `COUNT(columna)`, `substr(texto, inicio, longitud)`, `FROM a JOIN b ON condición`, `INSTR(texto, parte)`. Left in English:
   - case-when, "CASE en ORDER BY": `CASE column WHEN value THEN ...` -> `CASE columna WHEN valor THEN ...`
   - case-when, "Gramática: CASE, no IIF", and the article, "IIF y CASE": `IIF(condition, a, b)` -> `IIF(condición, a, b)`
   - subqueries: `x IN (subquery)`, `EXISTS (subquery)` -> `x IN (subconsulta)`, `EXISTS (subconsulta)`
   - window-functions: `LAG(column)`, `LEAD(column)` -> `LAG(columna)`, `LEAD(columna)`
   - ctes: `WITH name AS (...)` -> `WITH nombre AS (...)`
   - grammar and glossary: `'text'` y `"name"` -> `'texto'` y `"nombre"`; select-where and the article: `AS 'text'` is fine only if the grammar entry keeps `'text'`; pick one.
   - article: `LEFT(text, n)`, `RIGHT(text, n)`, `x::type` -> `LEFT(texto, n)`, `RIGHT(texto, n)`, `x::tipo`
2. [style] "range" is "intervalo" everywhere (select-where, dates-times, es.js) except two places: case-when "No puede probar rangos" -> "No puede comprobar intervalos"; glossary, BETWEEN: "Verdadero dentro de un rango" -> "Verdadero dentro de un intervalo".
3. [style] Staff: "persona del personal" / "personas del personal" (database, schema, select-where, nulls), "miembro del personal" (exercises 14, glossary), "empleado" (nulls). "Persona del personal" repeats itself. Use "miembro del personal" everywhere, or "empleado": e.g. select-where task "de cada persona del personal" -> "de cada miembro del personal"; nulls "¿Qué personas del personal no tienen a nadie a su cargo?" -> "¿Qué miembros del personal no tienen a nadie a su cargo?"; database "seis personas en el personal" -> "seis empleados".
4. [style] Plural of id: "Los id enlazan las tablas" (database) but "los ids" (subqueries, set-operations, exercises 17). Pick one; "los id" is the safer written form.
5. [style] The link to the database page reads "la página de la base de la panadería" on seven pages and "descrita en la página de la base de datos" on case-when, subqueries, set-operations, window-functions, ctes and exercises. The page is called "La base de la panadería": use "descrita en la página de la base de la panadería" on those six.
6. [style] Backticks are "acentos graves" (select-where "Gramática: comillas dobles"; the article "Comillas simples y dobles"; es.js, two strict messages). A learner looks for a quote key, and Spanish SQL docs say "comillas invertidas". Proposed: "no con comillas invertidas (`) ni con corchetes"; es.js: "En SQL un nombre se pone entre comillas dobles, no entre comillas invertidas ni corchetes".
7. [style] "Logically" is rendered "En teoría" (subqueries "Subconsultas correlacionadas"; grammar "Orden de ejecución"). "En teoría" suggests it may not really happen. Proposed: "Conceptualmente" in both.
8. [style] Left and inner join names drift: "combinación izquierda" (joins, nulls), "El left join conserva..." (ctes, last example), "El JOIN interno" as heading with "combinación interna" in the text (joins), "JOIN interno" (joins meta description). Proposed: ctes "La combinación izquierda conserva todos los días del calendario"; keep the heading "El JOIN interno" only if the first sentence under it says "combinación interna (INNER JOIN)".
9. [style] In the article, links to rule sections are capitalised after the colon ("Gramática: Tipos", "Gramática: Fechas, substr y CAST", "Gramática: Comillas dobles", "Gramática: Condiciones") while the headings they point to are "Gramática: tipos", "Gramática: fechas, substr y CAST", "Gramática: comillas dobles", "Gramática: condiciones". Lower-case them to match the headings (the terminal's own "Gramática: {section}" label has the same mismatch with es.js "Tipos", "Comillas dobles"; decide once).
10. [style] Section links whose text is a page title drop the article in grammar's h3s: "LIKE y patrones de texto", "NULL y valores ausentes" against the page titles "LIKE y los patrones de texto", "NULL y los valores ausentes". Use the page titles.

## index.html

- [style] "Where to start", first step: "Calienta" is not what the level is called (Calentamiento). Proposed: "Entra en calor".
- No other finding.

## database.html

- [style] Second paragraph: "como una hoja de una hoja de cálculo" repeats "hoja". Proposed: "como una pestaña de una hoja de cálculo".
- [style] "una lista de órdenes SQL" and "la línea de órdenes `sqlite3`": the handbook's own word is "sentencia" (select-where, schema) and the article says "línea de comandos". Proposed: "una lista de sentencias SQL" and "la línea de comandos `sqlite3`".

## schema.html

- [style] "Claves foráneas y relaciones": "La tabla apuntada es la *madre* ... la *hija*". Spanish database texts say "tabla padre" and "tabla hija"; a student who searches will find those. Proposed: "La tabla a la que se apunta es la tabla *padre* (el cliente) y la tabla que apunta es la tabla *hija* (el pedido) ... marcada con un 1 en el extremo de la tabla padre y una N (o una pata de gallo) en el de la hija."
- Note, not the translator's: "usan tres piezas de SQL" follows the English "three pieces" although the sentence then names two groups (SELECT ... FROM ... WHERE, ORDER BY). Fine if read as SELECT/FROM/WHERE plus ORDER BY; no change needed.

## select-where.html

- No finding beyond items 3 and 6 above.

## order-by-limit.html

- [error] "Gramática: DISTINCT y ORDER BY", last paragraph: "permite ordenar las categorías por una *función de agregación*, una cifra calculada sobre todas las filas de un grupo". This defines a function as a figure, and contradicts the glossary. The English "aggregate" here is the value. Proposed: "y permite ordenar las categorías por un *agregado*, una cifra que una función de agregación calcula sobre todas las filas de un grupo, aquí el precio de su producto más barato (consulta GROUP BY)."
- [style] Meta description: "principiantes de SQL" -> "principiantes en SQL".
- [style] "Errores frecuentes": "no siempre es el hecho más reciente" -> "no siempre es el suceso más reciente".

## like.html

- [error] "Errores frecuentes": "Olvidar el `%` inicial, de modo que `'Tarta%'` se deja «Porción de tarta de queso»." With the capital T the row is missed even when the `%` is added (`'%Tarta%'` still fails, LIKE is case-sensitive), so the example no longer shows the mistake it names. The English `'croissant%'` fails only for want of the `%`. Proposed: "Olvidar el `%` inicial, de modo que `'tarta%'` no encuentra «Porción de tarta de queso»." (Also update the note in `bakery_es.py`, which gives 'Tarta%'.)
- [style] "Combinar un patrón con otras condiciones", last paragraph: "A un patrón que termina sin `%` también lo derrota un espacio suelto" is a calque of "defeated by a stray space"; the database page says "un espacio de más". Proposed: "Un patrón que termina sin `%` también falla por un espacio de más: el correo de Emma Novak termina con uno, ..."
- [style] "Gramática: LIKE e ILIKE" says "búsquedas por patrón", the grammar page "búsquedas de patrones", the article "búsqueda de patrones". Use "búsqueda por patrón" in all three.

## dates-times.html

- [unclear] "Desmontar una fecha: substr": "en una hora, la hora son el 1 y el 2, y los minutos el 4 y el 5". "Hora" is both the time and the hour, so the sentence reads as a tautology. Proposed: "en una hora de reloj, las horas son los caracteres 1 y 2, y los minutos el 4 y el 5".
- [unclear] "Por qué el orden del texto es el del calendario": "para las marcas `'AAAA-MM-DD HH:MM'`" and later "una sola marca", "una marca completa", "todas las marcas de ese día". "Marca" alone is not a known term; the article uses "marca de tiempo". Proposed first mention: "para las marcas de fecha y hora `'AAAA-MM-DD HH:MM'`", then "marca" is fine.
- [style] "prefiere un *intervalo semiabierto*" is an imperative calque. Proposed: "es mejor usar un *intervalo semiabierto*, que incluye su comienzo y se detiene justo antes de su final".
- Note, not the translator's: "Tres maneras de escribir un momento" heads a table of four shapes, as in English.

## group-by-having.html

- No finding. (The four ties at 58, the 17/16 cut and the ORDER BY MAX(price) result all match the prose.)

## joins.html

- No finding beyond item 8.

## nulls.html

- [error] "Las funciones de agregación se saltan los NULL": "(solo Chloe Martin recomendó a seis)". This says only Chloe referred six; the English says she referred six by herself. Proposed: "(Chloe Martin, ella sola, recomendó a seis)".
- [style] "Un CASE deja a la vista los tres desenlaces" -> "Un CASE deja a la vista los tres casos posibles" ("desenlace" is for stories).
- [style] "Sustituir NULL: COALESCE": "`COALESCE` informa de 0 piezas" -> "`COALESCE` muestra 0 piezas".

## case-when.html

- [style] "Tramos y GROUP BY", the labels 'temprano', 'mañana', 'tarde', 'noche': 'noche' for orders from 17:00 in a shop that closes before seven reads oddly, since Spanish "tarde" runs to eight or nine. If the labels can change without breaking the row order (ORDER BY orders DESC, part_of_day), 'mediodía' for the 12:00-17:00 band and 'tarde' for the last would be more natural; the prose ("pertenece a la tarde", "los dos tramos marcarían 86") would then need "al mediodía". Low priority.
- [style] "Errores frecuentes": "Probar NULL en la forma corta" -> "Comprobar si hay NULL con la forma corta".
- [style] `bakery_es.py`, header comment: "case-when.html block 6 (the CASE keeps 'bollería' 1, 'pan' 2)" is out of date. The page (rightly, since alphabetical order already puts bollería first) uses 'pan' 1, 'bollería' 2 and says "enseña primero el pan". Update the comment.

## subqueries.html

- [unclear] "Un valor: la subconsulta escalar": "porque `WHERE` se ejecuta antes de que exista ninguna función de agregación". The function exists; its value does not. Proposed: "porque `WHERE` se ejecuta antes de que se haya calculado ningún agregado".
- No other finding beyond items 1, 4 and 7.

## set-operations.html

- No finding beyond items 4 and 5. (The UNION / UNION ALL counts for Chloe Martin and Vera Bianchi, the two Zoe Garcia and the label column all match.)

## window-functions.html

- No finding beyond item 1. "Puesto" for rank is used consistently here and in the glossary.

## ctes.html

- [unclear] "Varios pasos, y combinar una CTE": "calcula un rango o un valor anterior en una CTE". The window page calls a rank "puesto", and "rango" elsewhere stands for a range. Proposed: "calcula un puesto o un valor anterior en una CTE y filtra por él fuera".
- [unclear] "WITH RECURSIVE: seguir una cadena": "`c.referred_by = ch.id` añade, en cada ronda, a los clientes que trajeron los anteriores". The relative clause reads both ways (who brought whom), and the direction is the whole point. Proposed: "añade, en cada ronda, a los clientes traídos por los anteriores".
- [unclear] "Cada paso suma una tabla por cliente" can be read as "adds one table for each customer". Proposed: "Cada paso suma los datos de una tabla, cliente por cliente: lo que pagó, ...".
- [style] "El ancla es Wen sola." assumes Wen Petrov is a woman; nothing says so. Proposed: "El ancla es solo Wen."
- [style] "y cuánto le quedó gastado?" is awkward for "and keep". Proposed: "¿Cuánto pagó en las cuatro semanas cada cliente que tuvo un reembolso, cuánto recuperó y cuál fue su gasto neto?"
- [style] "cuyas filas tienen mala pinta" is colloquial Spain. Proposed: "cuyas filas no parecen correctas".

## exercises.html

- [unclear] Exercise 12: "Toma como hora de un pedido los dos primeros caracteres de su hora". Same hora/hora problem as on the dates page. Proposed: "Toma como hora de un pedido los dos primeros caracteres de su columna `time` ('07' para 07:20)."
- [style] "Cómo usar esta página": "Ctrl+F ordena la presentación". "Ordena" here will be read as sorting. Proposed: "Ctrl+F arregla el formato".
- [style] Exercise 7, explanation: "esas filas se caen sin que se pida" -> "esas filas quedan fuera sin que lo pidas".
- [style] Exercise 10, explanation: "El dinero de una línea" -> "El importe de una línea".
- [style] Exercise 18, explanation: "La respuesta que tienta combina todo" -> "La respuesta tentadora lo combina todo".
- Checked and right: exercise 6's rewritten explanation (LIKE '%cruasán%' finds neither, the trailing wildcard finds the almond one) is correct for the Spanish names.

## grammar.html

- No finding beyond items 1, 7 and 10.

## glossary.html

- [style] Comparison operators: "Igual, distinto, menor que, como mucho, mayor que, al menos." The usual Spanish readings of `<=` and `>=` are clearer. Proposed: "Igual, distinto, menor que, menor o igual que, mayor que, mayor o igual que."
- No other finding beyond items 1 and 2.

## postgresql-vs-sqlite.html

- [unclear] "Cambiar datos: RETURNING y los upserts": "conviene conocer dos funciones para cambiar datos". RETURNING and upsert are not functions, and "función" means SQL function on every other page. Proposed: "Aun así conviene conocer dos recursos para cambiar datos, porque las dos bases de datos los comparten ya, con la misma sintaxis."
- [style] "Comillas simples y dobles": "cuenta esto entre sus rarezas, mantenida para que los programas antiguos sigan funcionando". "Mantenida" has nothing to agree with. Proposed: "cuenta esto entre sus rarezas, y lo mantiene para que los programas antiguos sigan funcionando".
- [style] "Muchos usuarios a la vez": "es de sobra" is not idiomatic. Proposed: "con eso basta y sobra". Next sentence, "Si mucha gente escribe en el mismo momento, hacen cola" -> "Si muchas personas escriben en el mismo momento, hacen cola".
- [style] Last paragraph: "SQLite a secas ejecutará algunos errores que PostgreSQL habría detectado" -> "SQLite a secas ejecutará sin protestar algunas consultas erróneas que PostgreSQL habría detectado".
- [style] Gender of "the two": the lede and "Cuándo usar cuál" say "en ambos", "en los dos" (PostgreSQL y SQLite), later sections and two headings say "en las dos", "iguales en las dos", "de una a otra" (bases de datos). Either is right; one choice through the page reads better. Proposed: "las dos" throughout, i.e. lede "se ejecutan igual en las dos", "es el mismo en las dos", h2 "Cuándo usar cuál" -> "Cuándo usar cada una".

## site/i18n/es.js

- [style] Backticks: see item 6 (two strings under strict.js).
- [style] "A result that matches the question's gets a green Solved mark beside QUESTION and a tick in the list." -> "recibe una marca verde Resuelto junto a PREGUNTA y una marca en la lista" has "marca" twice for two different things. Proposed: "Un resultado que coincide con el de la pregunta recibe la etiqueta verde Resuelto junto a PREGUNTA y una marca de verificación en la lista."
- [unclear] Prologue, step 2: "quédate solo con lo que se encontró en el jardín: añade WHERE found_in = 'Garden'". The Spanish text says "jardín" and the value to type is 'Garden' (`onboarding.js` `PROLOGUE_ROWS` are English: "birdcage", "Garden"). Either translate the prologue rows or say the value: "lo que se encontró en el jardín (Garden)". Outside the handbook, flagged because the string sits in this file.
- Checked and consistent with the pages: Ejecutar, Resuelto, Ver la solución, Probar aquí, Calentamiento / Práctica / Reto, Lecciones, función de agregación, subconsulta, combinar, comillas simples / dobles, AAAA-MM-DD.

## bakery_es.py

- [style] Header comment out of date for case-when block 6 (see case-when above) and for the like.html Common mistakes pattern if `'tarta%'` is adopted.
- [style] Product names lean to Spain ("Napolitana de chocolate", "Relámpago de chocolate", "Empanadilla de manzana"). They are understood, and terms.md question 5 already accepts Spain's words; no change proposed. Noted only because the brief asks for neutral Spanish.
