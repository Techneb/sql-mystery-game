"""The Ritz Affair: plot as data. Templates are str.format over V (planted values). ASCII only."""

STOP_WORDS = {"the", "a", "suite", "no", "trunk", "mr", "mrs", "esq", "lord", "senor",
              "senora", "comtesse", "de", "rue", "report", "telegram", "account", "plate",
              "m", "monsieur", "madame", "mme", "miss", "sir", "lady", "countess", "room", "id", "wire", "paris",
              # French and Spanish labels and articles, accents folded (plan 2026-12-04-french-spanish)
              "le", "la", "les", "el", "los", "las", "du", "del", "sr", "sra", "srta", "don", "dona", "condesa",
              "chambre", "habitacion", "malle", "baul", "plaque", "matricula", "placa", "compte", "cuenta", "rapport", "informe",
              "telegramme", "telegrama", "depeche", "cable", "numero",
              "number", "nr", "num", "nro"}

# Season-varying but noise-safe: these full names cannot be produced by generate_db.py's FIRST x LAST pool
# (none of these surnames appear in LAST), so a person.name filter on one is always unambiguous.
# The first is learn's; season N takes the (N-1) % 9 + 1-th, so no two of seasons 1-9 share a fence.
COMPETE_FENCE_NAMES = ["Isidore Vasseur", "Anselme Rocher", "Casimir Lenoir", "Ambroise Fontaine", "Theodule Marchais",
                       "Aristide Bompard", "Leonce Gaudin", "Hilaire Desforges", "Fulbert Lamoureux", "Evariste Pommier"]
# The fence's housemate who also gives no trade: a realistic name too, so the fence is not the only one among the mash-ups.
COMPETE_TENANT_NAMES = ["Honorine Delaunay", "Augustine Perrin", "Clotilde Barbier", "Eulalie Chevalier", "Philomene Garnier",
                        "Leontine Marchand", "Celestine Royer", "Albertine Lemaire", "Josephine Vidal", "Mathilde Brunet"]

# Each chapter: n, part, construct, tables revealed when it opens, answer_key (a key of V), solution SQL,
# the naive SQL a student writes without the construct, and naive_rows (its row count, None = any).
CHAPTERS = [
 dict(n=1, board="Police report", part=1, construct="SELECT / WHERE", tables=["police_report", "interview"], answer_key="report_id",
  discovery=[dict(query="SELECT transcript FROM interview WHERE person_name = 'Marcel Duroc'", must_contain="18th of May", note="Duroc says the lift went at 02:10, past midnight: the theft is filed under the 18th, not the 17th.")],
  solution="SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND date = {theft_date} AND type = 'theft'",
  naive="SELECT id FROM police_report WHERE place = 'Hotel Ritz'", naive_rows=None,
  traps=["SELECT id FROM police_report WHERE description LIKE '%Cagliostro%'",
         "SELECT id FROM police_report WHERE description LIKE '%sapphire%'",
         "SELECT id FROM police_report WHERE description LIKE '%Blue Star%'",
         "SELECT id FROM police_report WHERE description LIKE '%balcony%'",
         "SELECT id FROM police_report WHERE description LIKE '%A. L.%'",
         "SELECT id FROM police_report WHERE description LIKE '%porter%'",
         "SELECT id FROM police_report WHERE description LIKE '%lift%'",
         "SELECT id FROM police_report WHERE description LIKE '%Duroc%'",
         "SELECT id FROM police_report WHERE description LIKE '%Marcel%'",
         "SELECT id FROM police_report WHERE description LIKE '%calling card%'",
         "SELECT id FROM police_report WHERE description LIKE '%pillow%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND description LIKE '%A. L.%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%balcony%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%A. L.%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%lift%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%Duroc%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%Marcel%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%pillow%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%calling card%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%sapphire%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%Blue Star%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%porter%'",
         "SELECT id FROM police_report WHERE description LIKE '%neighbouring%'",
         "SELECT id FROM police_report WHERE description LIKE '%heard%'",
         "SELECT id FROM police_report WHERE description LIKE '%know%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%neighbouring%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%heard%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%know%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%Comtesse%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%suite%'",
         "SELECT id FROM police_report WHERE type = 'theft' AND description LIKE '%Comtesse de Cagliostro%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%Comtesse de Cagliostro%'",
         "SELECT id FROM police_report WHERE type = 'theft' AND description LIKE '%de Cagliostro%'",
         "SELECT id FROM police_report WHERE description LIKE '%thief%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND description LIKE '%thief%'",
         "SELECT id FROM police_report WHERE description LIKE '%heard the lift%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND description LIKE '%heard the lift%'",
         "SELECT id FROM police_report ORDER BY id DESC LIMIT 1",
         "SELECT pr.id FROM police_report AS pr JOIN interview AS i ON pr.id = i.person_id"],
  discovery_compete=[dict(query="SELECT transcript FROM interview WHERE person_name = 'Hippolyte Morand'", must_contain=["11th of June", "a day either side", "no disturbance"])],
  traps_compete=["SELECT id FROM police_report ORDER BY id DESC LIMIT 1", "SELECT pr.id FROM police_report AS pr JOIN interview AS i ON pr.id = i.person_id",
         "SELECT id FROM police_report WHERE description LIKE '%suite%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND description LIKE '%suite%'",
         "SELECT id FROM police_report WHERE description LIKE '%manager%'",
         "SELECT id FROM police_report WHERE description LIKE '%window%'",
         "SELECT id FROM police_report WHERE description LIKE '%floor%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND type = 'burglary'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND description LIKE '%manager%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND description LIKE '%window%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND type = 'burglary' AND description LIKE '%window%'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date = 19120611 AND type = 'burglary'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date = {compete_night_lo}",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date = {compete_night}",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date = {compete_night_hi}",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date = {compete_quiet_day} AND type = 'burglary'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date BETWEEN {compete_night_lo} AND {compete_night_hi}",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date BETWEEN {compete_night_lo} AND {compete_night_hi} AND type = 'burglary'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND type <> 'disturbance'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date BETWEEN 19120609 AND 19120613 AND type <> 'disturbance'",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date >= {compete_night} AND type = 'burglary' ORDER BY date LIMIT 1",
         "SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date <= {compete_night} AND type = 'burglary' ORDER BY date DESC LIMIT 1"],
  objective_compete="The Meurice night manager knows when, give or take a day.",
  answer_form_compete="the report id",
  solution_compete="SELECT id FROM police_report WHERE place = 'Hotel Meurice' AND date BETWEEN {compete_night_lo} AND {compete_night_hi} AND type <> 'disturbance'",
  naive_compete="SELECT id FROM police_report WHERE place = 'Hotel Meurice'", naive_rows_compete=None,
  answer_key_compete="compete_report_id"),
 dict(n=2, board="The neighbour", board_compete="His suite", part=1, construct="ORDER BY / LIMIT", tables=["hotel_register", "suite"], answer_key="neighbour",
  discovery=[dict(query="SELECT description FROM police_report WHERE id = {report_id}", must_contain="neighbouring suite", note="The report: the thief came from the neighbouring suite, the dearest one on the floor, the night of the 17th.")],
  solution="SELECT guest_name FROM hotel_register WHERE floor = 2 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price DESC LIMIT 1",
  naive="SELECT guest_name FROM hotel_register WHERE floor = 2 AND checkin <= {eve_date} AND checkout > {eve_date}", naive_rows=7,
  traps=["SELECT guest_name FROM hotel_register WHERE floor = 2 ORDER BY price DESC LIMIT 1"],
  discovery_compete=[dict(query="SELECT description FROM police_report WHERE id = {compete_report_id}", must_contain=["third floor", "two finest"])],
  objective_compete="The report from chapter I describes his room. Which suite was it at the Ritz, the night of the 17th of May?",
  answer_form_compete="the suite number",
  solution_compete="SELECT suite FROM hotel_register WHERE floor = 3 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price DESC LIMIT 1 OFFSET 2",
  naive_compete="SELECT suite FROM hotel_register WHERE floor = 3 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price DESC LIMIT 1", naive_rows_compete=1,
  traps_compete=["SELECT suite FROM hotel_register WHERE floor = 3 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price DESC LIMIT 2",
         "SELECT suite FROM hotel_register WHERE floor = 3 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price DESC LIMIT 1 OFFSET 1",
         "SELECT suite FROM hotel_register WHERE floor = 3 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price ASC LIMIT 1",
         "SELECT suite FROM hotel_register WHERE floor = 3 ORDER BY price DESC LIMIT 1 OFFSET 2",
         "SELECT suite FROM hotel_register WHERE floor = 2 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price DESC LIMIT 1 OFFSET 2",
         "SELECT suite FROM hotel_register WHERE floor = 2 AND checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price ASC LIMIT 1",
         "SELECT suite FROM hotel_register WHERE checkin <= {eve_date} AND checkout > {eve_date} ORDER BY price DESC LIMIT 1 OFFSET 2",
         "SELECT suite FROM hotel_register WHERE floor = 3 AND price < 240 ORDER BY price DESC LIMIT 1"],
  answer_key_compete="compete_suite2"),
 dict(n=3, board="Licence plate", part=1, construct="LIKE", tables=["cab_ride"], answer_key="plate",
  discovery=[dict(query="SELECT transcript FROM interview WHERE person_name = 'Lord Ashcombe'", must_contain=["{plate_prefix}", "English coins"], note="Ashcombe: the plate began with {plate_prefix}, and the man paid in English coins."),
             dict(query="SELECT DISTINCT currency FROM cab_ride", must_contain="pound", note="The cab book records the currency of each fare: English coins are 'pound'.")],
  solution="SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {theft_date} AND currency = 'pound'",
  naive="SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {theft_date}", naive_rows=None,
  traps=["SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND currency = 'pound'",
         "SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {eve_date} AND currency = 'pound'",
         "SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {theft_date} AND pickup = 'Place Vendome'",
         "SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {theft_date} AND pickup = 'Place Vendome' AND time >= '02:10'",
         "SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {theft_date} AND pickup = 'Opera'",
         "SELECT plate FROM cab_ride WHERE date = {theft_date} AND pickup = 'Place Vendome' AND currency = 'pound'",
         "SELECT plate FROM cab_ride WHERE date = {theft_date} AND pickup = 'Place Vendome' AND currency = 'pound' AND time < '06:00'",
         "SELECT plate FROM cab_ride WHERE date = {theft_date} AND pickup = 'Place Vendome' AND currency = 'pound' AND time BETWEEN '02:00' AND '03:00'",
         "SELECT plate FROM cab_ride WHERE date = {theft_date} AND pickup = 'Place Vendome' AND currency = 'pound' AND time >= '02:10' ORDER BY time LIMIT 1",
         "SELECT plate FROM cab_ride WHERE date = {theft_date} AND pickup = 'Place Vendome' AND currency = 'pound' AND time < '06:00' ORDER BY time DESC LIMIT 1"],
  discovery_compete=[dict(query="SELECT transcript FROM interview WHERE person_name = 'Firmin Lagarde'", must_contain=["{compete_plate_prefix}", "figure before the last was a {lagarde_figure}", "18th of May"])],
  objective_compete="The rival despatcher is sure of two figures of the plate. Find the cab.",
  answer_form_compete="the plate",
  solution_compete="SELECT plate FROM cab_ride WHERE plate LIKE '{compete_plate_pattern}' AND date = {theft_date}",
  naive_compete="SELECT plate FROM cab_ride WHERE plate LIKE '{compete_plate_prefix}%' AND date = {theft_date}", naive_rows_compete=None,
  traps_compete=["SELECT DISTINCT plate FROM cab_ride WHERE dropoff_address_id IS NULL",
         "SELECT plate FROM cab_ride WHERE plate LIKE '{compete_plate_prefix}%' AND dropoff = 'Gare Saint-Lazare' AND date = {theft_date}",
         "SELECT plate FROM cab_ride WHERE plate LIKE '%{lagarde_figure}_' AND date = {theft_date}",
         "SELECT plate FROM cab_ride WHERE plate LIKE '%{lagarde_figure}%' AND date = {theft_date}",
         "SELECT plate FROM cab_ride WHERE plate LIKE '%9%' AND date = {theft_date}",
         "SELECT DISTINCT plate FROM cab_ride WHERE plate LIKE '{compete_plate_pattern}'",
         "SELECT plate FROM cab_ride WHERE plate LIKE '{compete_plate_prefix}%' AND date = {theft_date} AND time < '06:00'",
         "SELECT plate FROM cab_ride WHERE plate LIKE '{compete_plate_prefix}%' AND date = {theft_date} AND currency = 'pound'",
         "SELECT plate FROM cab_ride WHERE pickup = 'Place Vendome' AND plate LIKE '{compete_plate_prefix}%' AND date = {theft_date} AND time < '06:00'"],
  answer_key_compete="compete_plate"),
 dict(n=4, board="Fence's address", part=1, construct="GROUP BY / HAVING", tables=[], answer_key="fence_address",
  discovery=[dict(query="SELECT dropoff, COUNT(*) AS n FROM cab_ride WHERE plate = '{plate}' AND date BETWEEN 19120513 AND 19120519 GROUP BY dropoff ORDER BY n DESC", must_contain="{fence_address}", note="The cab's week, 13th to 19th: one address comes back three times.")],
  solution="SELECT dropoff FROM cab_ride WHERE plate = '{plate}' AND date BETWEEN 19120513 AND 19120519 GROUP BY dropoff HAVING COUNT(*) >= 3",
  naive="SELECT DISTINCT dropoff FROM cab_ride WHERE plate = '{plate}' AND date BETWEEN 19120513 AND 19120519", naive_rows=None,
  traps=["SELECT dropoff FROM cab_ride WHERE plate = '{plate}' AND date = {theft_date}"],
  discovery_compete=[dict(query="SELECT dropoff, COUNT(*) AS fares, COUNT(DISTINCT date) AS days FROM cab_ride WHERE plate = '{compete_plate}' AND date BETWEEN 19120513 AND 19120519 GROUP BY dropoff ORDER BY days DESC, fares DESC", must_contain="{compete_fence_address}")],
  objective_compete="Where did the cab from chapter III keep going back to, the week of the theft?",
  answer_form_compete="the address",
  solution_compete="SELECT dropoff FROM cab_ride WHERE plate = '{compete_plate}' AND date BETWEEN 19120513 AND 19120519 GROUP BY dropoff HAVING COUNT(DISTINCT date) >= 3",
  traps_compete=["SELECT dropoff FROM cab_ride WHERE plate = '{compete_plate}' AND date BETWEEN 19120513 AND 19120519 GROUP BY dropoff HAVING COUNT(*) >= 3",
         "SELECT dropoff FROM cab_ride WHERE plate = '{compete_plate}' AND date BETWEEN 19120513 AND 19120519 GROUP BY dropoff HAVING COUNT(DISTINCT date) >= 2",
         "SELECT dropoff FROM cab_ride WHERE plate = '{compete_plate}' GROUP BY dropoff HAVING COUNT(DISTINCT date) >= 3",
         "SELECT dropoff FROM cab_ride WHERE plate = '{compete_plate}' AND date BETWEEN 19120513 AND 19120519 GROUP BY dropoff ORDER BY COUNT(*) DESC LIMIT 1",
         "SELECT dropoff FROM cab_ride WHERE plate = '{compete_plate}' AND date = {theft_date}"],
  naive_compete="SELECT DISTINCT dropoff FROM cab_ride WHERE plate = '{compete_plate}' AND date BETWEEN 19120513 AND 19120519", naive_rows_compete=None,
  answer_key_compete="compete_fence_address"),
 dict(n=5, board="The fence", part=1, construct="JOIN", tables=["person", "address", "guest_card"], answer_key="fence",
  discovery=[
    dict(query="SELECT id FROM address WHERE number = {fence_number} AND street = '{fence_street}'", row_count=1, note="The address's own id."),
    dict(query="SELECT name, occupation FROM person WHERE address_id = (SELECT id FROM address WHERE number = {fence_number} AND street = '{fence_street}')", row_count=5, note="Its five tenants, one of them a jeweller."),
  ],
  solution="SELECT p.name FROM person AS p JOIN address AS a ON p.address_id = a.id WHERE a.number = {fence_number} AND a.street = '{fence_street}' AND p.occupation = 'jeweller'",
  naive="SELECT p.name FROM person AS p JOIN address AS a ON p.address_id = a.id WHERE a.number = {fence_number} AND a.street = '{fence_street}'", naive_rows=5,
  discovery_compete=[
    dict(query="SELECT id FROM address WHERE number = {compete_fence_number} AND street = '{compete_fence_street}'", row_count=1),
    dict(query="SELECT name, occupation FROM person WHERE address_id = (SELECT id FROM address WHERE number = {compete_fence_number} AND street = '{compete_fence_street}')", row_count=5),
    dict(query="SELECT person_id, transcript FROM interview WHERE person_id IN (SELECT id FROM person WHERE address_id = (SELECT id FROM address WHERE number = {compete_fence_number} AND street = '{compete_fence_street}'))", row_count=1),
  ],
  objective_compete="Who is the fence at the address from chapter IV?",
  answer_form_compete="the person's name",
  solution_compete="SELECT p.name FROM person AS p JOIN address AS a ON p.address_id = a.id JOIN interview AS i ON i.person_id = p.id WHERE a.number = {compete_fence_number} AND a.street = '{compete_fence_street}'",
  traps_compete=["SELECT p.name FROM person AS p JOIN address AS a ON p.address_id = a.id WHERE a.number = {compete_fence_number} AND a.street = '{compete_fence_street}' AND p.occupation = 'jeweller'",
         "SELECT p.name FROM person AS p JOIN address AS a ON p.address_id = a.id WHERE a.number = {compete_fence_number} AND a.street = '{compete_fence_street}' AND p.occupation IS NULL",
         "SELECT person_name FROM interview ORDER BY date DESC LIMIT 1"],
  naive_compete="SELECT p.name FROM person AS p JOIN address AS a ON p.address_id = a.id WHERE a.number = {compete_fence_number} AND a.street = '{compete_fence_street}'", naive_rows_compete=5,
  answer_key_compete="compete_fence_name"),
 dict(n=6, board="Shell account", part=1, construct="JOIN x3 + SUM + HAVING", construct_compete="JOIN x3 + GROUP BY + HAVING", tables=["bank_account", "bank_transaction"], answer_key="shell_account",
  discovery=[
    dict(query="SELECT id FROM bank_account WHERE person_id = (SELECT id FROM person WHERE name = '{fence}')", row_count=1, note="The jeweller's account: {fence_account}."),
    dict(query="SELECT counterparty_id, COUNT(*) AS payments, SUM(amount) AS total, MAX(amount) AS biggest FROM bank_transaction WHERE account_id = {fence_account} AND date BETWEEN 19120501 AND 19120531 GROUP BY counterparty_id ORDER BY total DESC", must_contain="{shell_account}", note="What it paid each account in May. Decoys: the biggest single payment, the biggest total (four payments to one account), and a second account paid in three small pieces."),
  ],
  solution="SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{fence}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING COUNT(*) = 3 ORDER BY SUM(t.amount) DESC LIMIT 1",
  traps=["SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{fence}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id ORDER BY SUM(t.amount) DESC LIMIT 1",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{fence}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING COUNT(*) >= 3 ORDER BY SUM(t.amount) DESC LIMIT 1",
         "SELECT CAST(substr(text, 12, 5) AS INTEGER) FROM telegram WHERE text LIKE 'PAYMENT TO %'",
         "SELECT id FROM bank_account WHERE person_id IS NULL",
         "SELECT id FROM bank_account ORDER BY id DESC LIMIT 1"],
  naive="SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{fence}' AND t.date BETWEEN 19120501 AND 19120531 ORDER BY t.amount DESC LIMIT 1", naive_rows=1,
  discovery_compete=[
    dict(query="SELECT id FROM bank_account WHERE person_id = (SELECT id FROM person WHERE name = '{compete_fence_name}')", row_count=1),
    dict(query="SELECT counterparty_id, COUNT(*) AS payments, MIN(amount) AS smallest, MAX(amount) AS biggest FROM bank_transaction WHERE account_id = {compete_fence_account} AND date BETWEEN 19120501 AND 19120531 GROUP BY counterparty_id", must_contain="{compete_shell_account}"),
  ],
  objective_compete="Which account did the fence from chapter V pay in two equal halves in May?",
  answer_form_compete="the account number",
  solution_compete="SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING COUNT(*) = 2 AND MIN(t.amount) = MAX(t.amount)",
  traps_compete=["SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING COUNT(*) = 2",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING COUNT(*) = 2 ORDER BY SUM(t.amount) DESC LIMIT 1",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING COUNT(*) = 3",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING COUNT(*) = 3 ORDER BY SUM(t.amount) DESC LIMIT 1",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id HAVING MIN(t.amount) = MAX(t.amount)",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' GROUP BY t.counterparty_id HAVING COUNT(*) = 2 AND MIN(t.amount) = MAX(t.amount)",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id ORDER BY SUM(t.amount) DESC LIMIT 1",
         "SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 GROUP BY t.counterparty_id, t.amount HAVING COUNT(*) = 2",
         "SELECT id FROM bank_account WHERE person_id IS NULL AND bank = 'Societe Generale'",
         "SELECT id FROM bank_account ORDER BY id DESC LIMIT 1",
         "SELECT counterparty_id FROM bank_transaction WHERE date BETWEEN 19120501 AND 19120531 GROUP BY counterparty_id HAVING COUNT(*) = 2 AND MIN(amount) = MAX(amount)"],
  naive_compete="SELECT t.counterparty_id FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{compete_fence_name}' AND t.date BETWEEN 19120501 AND 19120531 ORDER BY t.amount DESC LIMIT 1", naive_rows_compete=1,
  answer_key_compete="compete_shell_account"),
 dict(n=7, board="Lupin's telegram", board_compete="Broker's telegram", part=1, construct="CASE WHEN + GROUP BY", tables=["telegram"], answer_key="night_telegram_id",
  discovery=[dict(query="SELECT CASE WHEN time < '06:00' THEN 'night' WHEN time < '12:00' THEN 'morning' WHEN time < '18:00' THEN 'afternoon' ELSE 'evening' END AS period, COUNT(*) AS telegrams FROM telegram WHERE office = 'Ritz' AND date = {theft_date} GROUP BY period ORDER BY telegrams", row_count=4, note="Ganimard's four boxes, counted: the afternoon is the quietest (36), not the night."),
             dict(query="SELECT id, time, sender FROM telegram WHERE office = 'Ritz' AND date = {theft_date} AND time >= '12:00' AND time < '18:00'", row_count=36, note="The quietest box is the afternoon (the races at Longchamp): thirty-six telegrams. Ortega's suspect card gives the letter, R."),
             dict(query="SELECT id, time, sender FROM telegram WHERE office = 'Ritz' AND date = {theft_date} AND sender = 'R.'", row_count=4, note="Four telegrams signed R. that day, one per box; three read alike. Only the afternoon one is in the quietest box.")],
  solution="WITH boxed AS (SELECT id, sender, CASE WHEN time < '06:00' THEN 'night' WHEN time < '12:00' THEN 'morning' WHEN time < '18:00' THEN 'afternoon' ELSE 'evening' END AS period FROM telegram WHERE office = 'Ritz' AND date = {theft_date}), quietest AS (SELECT period FROM boxed GROUP BY period ORDER BY COUNT(*) LIMIT 1) SELECT id FROM boxed WHERE sender = 'R.' AND period = (SELECT period FROM quietest)",
  naive="SELECT id FROM telegram WHERE office = 'Ritz' AND date = {theft_date} AND sender = 'R.'", naive_rows=4,
  traps=["SELECT id FROM telegram WHERE office = 'Ritz' AND date = {theft_date} AND time < '06:00' AND sender = 'R.'",
         "SELECT id FROM telegram WHERE office = 'Ritz' AND date = {theft_date} AND sender = 'R.' AND text LIKE 'PAYMENT%'",
         "WITH boxed AS (SELECT id, sender, CASE WHEN time < '06:00' THEN 'night' WHEN time < '12:00' THEN 'morning' WHEN time < '18:00' THEN 'afternoon' ELSE 'evening' END AS period FROM telegram WHERE office = 'Ritz' AND date = {theft_date}), quietest AS (SELECT period FROM boxed GROUP BY period ORDER BY COUNT(*) LIMIT 1) SELECT id FROM boxed WHERE period = (SELECT period FROM quietest)",
         "WITH boxed AS (SELECT id, sender, CASE WHEN time < '06:00' THEN 'night' WHEN time < '12:00' THEN 'morning' WHEN time < '18:00' THEN 'afternoon' ELSE 'evening' END AS period FROM telegram WHERE office = 'Ritz' AND date = {theft_date}), quietest AS (SELECT period FROM boxed GROUP BY period ORDER BY COUNT(*) DESC LIMIT 1) SELECT id FROM boxed WHERE sender = 'R.' AND period = (SELECT period FROM quietest)"],
  discovery_compete=[dict(query="SELECT CASE WHEN time < '10:00' THEN 'before the bell' WHEN time < '15:00' THEN 'the session' WHEN time < '17:00' THEN 'the call' ELSE 'after hours' END AS box, COUNT(*) AS telegrams FROM telegram WHERE office = 'Bourse' AND date = {theft_date} GROUP BY box ORDER BY telegrams DESC", row_count=4),
             dict(query="SELECT id, time, text FROM telegram WHERE office = 'Bourse' AND date = {theft_date} AND sender = 'A. Brissac'", row_count=3)],
  objective_compete="Find the broker's telegram in the Bourse's busiest box.",
  answer_form_compete="the telegram id",
  solution_compete="WITH boxed AS (SELECT id, sender, CASE WHEN time < '10:00' THEN 'before the bell' WHEN time < '15:00' THEN 'the session' WHEN time < '17:00' THEN 'the call' ELSE 'after hours' END AS box FROM telegram WHERE office = 'Bourse' AND date = {theft_date}), pick AS (SELECT box FROM boxed GROUP BY box ORDER BY COUNT(*) DESC LIMIT 1) SELECT id FROM boxed WHERE sender = 'A. Brissac' AND box = (SELECT box FROM pick)",
  naive_compete="SELECT id FROM telegram WHERE office = 'Bourse' AND date = {theft_date} AND sender = 'A. Brissac'", naive_rows_compete=3,
  traps_compete=["WITH boxed AS (SELECT id, sender, CASE WHEN time < '06:00' THEN 'night' WHEN time < '12:00' THEN 'morning' WHEN time < '18:00' THEN 'afternoon' ELSE 'evening' END AS box FROM telegram WHERE office = 'Bourse' AND date = {theft_date}), pick AS (SELECT box FROM boxed GROUP BY box ORDER BY COUNT(*) DESC LIMIT 1) SELECT id FROM boxed WHERE sender = 'A. Brissac' AND box = (SELECT box FROM pick)",
         "WITH boxed AS (SELECT id, sender, CASE WHEN time < '10:00' THEN 'before the bell' WHEN time < '15:00' THEN 'the session' WHEN time < '17:00' THEN 'the call' ELSE 'after hours' END AS box FROM telegram WHERE office = 'Bourse' AND date = {theft_date}), pick AS (SELECT box FROM boxed GROUP BY box ORDER BY COUNT(*) LIMIT 1) SELECT id FROM boxed WHERE sender = 'A. Brissac' AND box = (SELECT box FROM pick)",
         "WITH boxed AS (SELECT id, sender, CASE WHEN time < '06:00' THEN 'night' WHEN time < '12:00' THEN 'morning' WHEN time < '18:00' THEN 'afternoon' ELSE 'evening' END AS box FROM telegram WHERE office = 'Bourse' AND date = {theft_date}), pick AS (SELECT box FROM boxed GROUP BY box ORDER BY COUNT(*) LIMIT 1) SELECT id FROM boxed WHERE sender = 'A. Brissac' AND box = (SELECT box FROM pick)",
         "SELECT id FROM telegram WHERE sender LIKE '%Brissac%'",
         "SELECT id FROM telegram WHERE office = 'Bourse' AND date = {theft_date} AND text LIKE '%BEFORE DAWN%'",
         "SELECT id FROM telegram WHERE text LIKE '%SOLD%'",
         "SELECT id FROM telegram WHERE text LIKE '%PROCEEDS%'",
         "SELECT id FROM telegram WHERE office = 'Bourse' AND date = {theft_date} AND sender = 'A. Brissac' AND time >= '10:00' AND time < '15:00'",
         "SELECT id FROM telegram WHERE office = 'Bourse' AND date = {theft_date} AND sender = 'A. Brissac' ORDER BY time LIMIT 1",
         "SELECT id FROM telegram WHERE office = 'Bourse' AND date = {theft_date} AND sender = 'A. Brissac' ORDER BY time DESC LIMIT 1"],
  answer_key_compete="compete_telegram_id"),
 dict(n=8, board="Lupin's alias", board_compete="Broker's suite", explain="Rank each suite's orders of the 18th by time: his is the suite whose FIRST order is the champagne, before six (Ortega also drank it that night, but after a coffee). The register names that suite's guest.",
  part=1, construct="RANK() OVER + CTE", tables=["room_service"], answer_key="lupin_alias",
  discovery=[dict(query="SELECT text FROM telegram WHERE id = {night_telegram_id}", must_contain="{champagne}", note="The night telegram names his first order before dawn: {champagne}.")],
  solution="WITH ranked AS (SELECT suite, item, time, RANK() OVER (PARTITION BY suite ORDER BY time) AS rk FROM room_service WHERE date = {theft_date}), his_suite AS (SELECT suite FROM ranked WHERE rk = 1 AND item = '{champagne}' AND time < '06:00') SELECT guest_name FROM hotel_register WHERE floor = 2 AND checkin <= {theft_date} AND checkout > {theft_date} AND suite = (SELECT suite FROM his_suite)",
  naive="SELECT DISTINCT suite FROM room_service WHERE date = {theft_date} AND item = '{champagne}' AND time < '06:00'", naive_rows=2,
  traps=["SELECT guest_name FROM hotel_register WHERE floor = 2 AND checkin <= {theft_date} AND checkout > {theft_date} AND suite = (SELECT suite FROM telegram WHERE id = {night_telegram_id})",
         "SELECT guest_name FROM hotel_register WHERE floor = 2 AND checkin <= {theft_date} AND checkout > {theft_date} AND suite = (SELECT suite FROM room_service WHERE date = {theft_date} AND item = '{champagne}' ORDER BY time LIMIT 1)"],
  discovery_compete=[dict(query="SELECT text FROM telegram WHERE id = {compete_telegram_id}", must_contain="cognac")],
  telegram_compete="MY DEAR GANIMARD STOP GARE DU NORD NINE FIFTEEN STOP DO NOT BE LATE STOP THE BLUE STAR SENDS REGARDS FROM LONDON STOP A L",
  objective_compete="The telegram from chapter VII names his habit. Which suite had it as its last order before dawn on the 18th?",
  answer_form_compete="the suite number",
  solution_compete="WITH ranked AS (SELECT suite, item, time, RANK() OVER (PARTITION BY suite ORDER BY time DESC) AS rk FROM room_service WHERE date = {theft_date} AND time < '06:00') SELECT suite FROM ranked WHERE rk = 1 AND item = 'cognac'",
  naive_compete="SELECT DISTINCT suite FROM room_service WHERE date = {theft_date} AND item = 'cognac' AND time < '06:00'", naive_rows_compete=3,
  traps_compete=["WITH ranked AS (SELECT suite, item, time, RANK() OVER (PARTITION BY suite ORDER BY time) AS rk FROM room_service WHERE date = {theft_date}) SELECT suite FROM ranked WHERE rk = 2 AND item = 'coffee' AND time < '06:00'",
         "WITH ranked AS (SELECT suite, item, time, RANK() OVER (PARTITION BY suite ORDER BY time) AS rk FROM room_service WHERE date = {theft_date}) SELECT suite FROM ranked WHERE rk = 2 AND item = 'cognac' AND time < '06:00'",
         "WITH ranked AS (SELECT suite, item, time, RANK() OVER (PARTITION BY suite ORDER BY time) AS rk FROM room_service WHERE date = {theft_date} AND time < '06:00') SELECT suite FROM ranked WHERE rk = 1 AND item = 'cognac'",
         "WITH ranked AS (SELECT suite, item, time, RANK() OVER (PARTITION BY suite ORDER BY time DESC) AS rk FROM room_service WHERE date = {theft_date}) SELECT suite FROM ranked WHERE rk = 1 AND item = 'cognac' AND time < '06:00'",
         "WITH ranked AS (SELECT suite, item, time, RANK() OVER (PARTITION BY suite ORDER BY time DESC) AS rk FROM room_service WHERE date = {theft_date}) SELECT suite FROM ranked WHERE rk = 1 AND item = 'cognac'",
         "SELECT suite FROM room_service WHERE date = {theft_date} AND item = 'cognac' AND time < '06:00' ORDER BY time DESC LIMIT 1",
         "SELECT suite FROM room_service WHERE date = {theft_date} AND item = 'cognac' AND time < '06:00' ORDER BY time LIMIT 1",
         "SELECT suite FROM room_service WHERE date = {theft_date} AND item = 'cognac' ORDER BY time DESC LIMIT 1",
         "SELECT suite FROM hotel_register WHERE floor = 2 AND checkin = {theft_date}",
         "SELECT suite FROM room_service WHERE date = {theft_date} AND time < '06:00' GROUP BY suite ORDER BY COUNT(*) DESC LIMIT 1"],
  answer_key_compete="compete_suite8"),
 dict(n=9, board="The trunk", explain="Put each of Ashcombe's trunks next to the ticket it travelled on and the name of the ticket's holder, then keep the one whose holder is neither His Lordship nor his valet nor his maid: the unknown gentleman who paid cash.",
  part=2, construct="CTE + JOIN", tables=["train_ticket", "luggage"], answer_key="trunk_no",
  solution="WITH ashcombe_trunks AS (SELECT l.trunk_no, t.person_id FROM luggage AS l JOIN train_ticket AS t ON l.ticket_id = t.id WHERE l.owner_name = '{neighbour}') SELECT trunk_no FROM ashcombe_trunks AS a JOIN person AS p ON a.person_id = p.id WHERE p.name NOT IN ('{neighbour}', 'Bertram Hobbs', 'Ada Pringle')",
  naive="SELECT trunk_no FROM luggage WHERE owner_name = '{neighbour}'", naive_rows=8,
  traps=["SELECT MIN(trunk_no) FROM luggage WHERE owner_name = '{neighbour}' GROUP BY ticket_id HAVING COUNT(*) = 1",
         "SELECT l.trunk_no FROM luggage AS l JOIN train_ticket AS t ON l.ticket_id = t.id WHERE l.owner_name = '{neighbour}' AND t.person_id IN (SELECT t2.person_id FROM luggage AS l2 JOIN train_ticket AS t2 ON l2.ticket_id = t2.id WHERE l2.owner_name = '{neighbour}' GROUP BY t2.person_id HAVING COUNT(*) = 1)",
         "SELECT l.trunk_no FROM luggage AS l JOIN train_ticket AS t ON l.ticket_id = t.id JOIN person AS p ON t.person_id = p.id WHERE l.owner_name = '{neighbour}' AND p.name <> '{neighbour}'",
         "SELECT l.trunk_no FROM luggage AS l JOIN train_ticket AS t ON l.ticket_id = t.id JOIN person AS p ON t.person_id = p.id WHERE p.address_id IS NULL"]),
 dict(n=10, board="Second alias", explain="Regulars have six stays or more. Two stays share a night when each checks in before the other checks out; keep the regular who never shares one with Blakeney. Almagro and Sernine share a night with him (11 January, and the week of the theft), so one name is left: the same man, under two names.",
  part=2, construct="Self-join", tables=[], answer_key="double_alias",
  solution="WITH regulars AS (SELECT guest_name FROM hotel_register GROUP BY guest_name HAVING COUNT(*) >= 6), blakeney AS (SELECT checkin, checkout FROM hotel_register WHERE guest_name = '{lupin_alias}'), shared AS (SELECT DISTINCT y.guest_name FROM hotel_register AS y JOIN blakeney AS x ON x.checkin < y.checkout AND y.checkin < x.checkout) SELECT r.guest_name FROM regulars AS r LEFT JOIN shared AS s ON s.guest_name = r.guest_name WHERE s.guest_name IS NULL",
  naive="SELECT guest_name FROM hotel_register GROUP BY guest_name HAVING COUNT(*) >= 6", naive_rows=None,
  traps=["SELECT DISTINCT guest_name FROM hotel_register WHERE suite = {lupin_suite} AND checkin < 19120501 AND guest_name <> '{lupin_alias}'",
         "SELECT DISTINCT guest_name FROM hotel_register WHERE price = 150 AND guest_name <> '{lupin_alias}'",
         "SELECT guest_name FROM hotel_register WHERE guest_name <> '{lupin_alias}' GROUP BY guest_name ORDER BY SUM(CASE WHEN checkout - checkin = 6 THEN 1 ELSE 0 END) DESC LIMIT 1",
         "SELECT name FROM person WHERE occupation = 'gentleman' AND name <> '{lupin_alias}'"]),
 dict(n=11, board="Silent suite", explain="Merge the night's three ledgers into one list of (suite, time); LAG gives each event the suite's previous one. The silent suite has an event at or before 02:10, when the porter heard the lift, and nothing more until 03:10 or later, an hour on. Velmont's suite is silent longer, 02:30 to 05:55, but only after the lift the porter heard.",
  part=2, construct="LAG() OVER", tables=["lift_log"], answer_key="lupin_suite",
  solution="WITH ev AS (SELECT suite, time FROM lift_log WHERE date = {theft_date} AND time < '06:00' UNION ALL SELECT suite, time FROM room_service WHERE date = {theft_date} AND time < '06:00' UNION ALL SELECT suite, time FROM telegram WHERE date = {theft_date} AND time < '06:00' AND suite IS NOT NULL), gaps AS (SELECT suite, time, LAG(time) OVER (PARTITION BY suite ORDER BY time) AS prev FROM ev) SELECT suite FROM gaps WHERE prev <= '02:10' AND time >= '03:10'",
  naive="SELECT suite FROM lift_log WHERE date = {theft_date} AND time < '06:00' GROUP BY suite HAVING COUNT(*) <= 2", naive_rows=2,
  traps=["SELECT suite FROM lift_log WHERE date = {theft_date} AND time BETWEEN '02:00' AND '02:20'",
         "WITH ev AS (SELECT suite, time FROM lift_log WHERE date = {theft_date} AND time < '06:00' UNION ALL SELECT suite, time FROM room_service WHERE date = {theft_date} AND time < '06:00' UNION ALL SELECT suite, time FROM telegram WHERE date = {theft_date} AND time < '06:00' AND suite IS NOT NULL), gaps AS (SELECT suite, time, LAG(time) OVER (PARTITION BY suite ORDER BY time) AS prev FROM ev) SELECT suite FROM gaps WHERE prev <= '02:10' AND time >= '02:10' AND (CAST(substr(time, 1, 2) AS INTEGER) * 60 + CAST(substr(time, 4, 2) AS INTEGER)) - (CAST(substr(prev, 1, 2) AS INTEGER) * 60 + CAST(substr(prev, 4, 2) AS INTEGER)) = 60"],
  discovery=[dict(query="SELECT time, suite, direction FROM lift_log WHERE date = {theft_date} AND time < '06:00' ORDER BY time", must_contain=["02:05", "03:10"], note="The lift that night: one suite rang at 02:05 (down) and 03:10 (up), and nothing in between.")]),
 dict(n=12, board="Where the money went", explain="Add up each account's transfers to each counterparty after the theft (one hop was paid in two halves). From the shell account's {chain_amount} francs, follow only the transfer worth 98 per cent of the previous one, to the franc (a shell account's other deal that day falls away), seven hops down, then read the owner.",
  part=2, construct="WITH RECURSIVE", tables=[], answer_key="comtesse",
  solution="WITH RECURSIVE flows AS (SELECT account_id, counterparty_id, SUM(amount) AS amount FROM bank_transaction WHERE date >= {theft_date} AND type = 'transfer' GROUP BY account_id, counterparty_id), chain(account_id, amount, hop) AS (SELECT {shell_account}, CAST({chain_amount} AS BIGINT), 0 UNION ALL SELECT f.counterparty_id, f.amount, c.hop + 1 FROM chain AS c JOIN flows AS f ON f.account_id = c.account_id WHERE ABS(f.amount - c.amount * 0.98) <= 1) SELECT p.name FROM chain AS c JOIN bank_account AS b ON b.id = c.account_id JOIN person AS p ON p.id = b.person_id WHERE c.hop = 7",
  naive="WITH RECURSIVE chain(account_id, amount, hop) AS (SELECT {shell_account}, {chain_amount}, 0 UNION ALL SELECT t.counterparty_id, t.amount, c.hop + 1 FROM chain AS c JOIN bank_transaction AS t ON t.account_id = c.account_id WHERE ABS(t.amount - c.amount * 0.98) <= 1) SELECT account_id FROM chain WHERE hop = 7", naive_rows=0,
  traps=["SELECT p.name FROM bank_transaction AS t JOIN bank_account AS b ON b.id = t.counterparty_id JOIN person AS p ON p.id = b.person_id WHERE t.amount > 20000 AND t.date >= {theft_date} ORDER BY t.date DESC LIMIT 1",
         "SELECT p.name FROM bank_account AS b JOIN person AS p ON p.id = b.person_id WHERE b.id >= 60000",
         "SELECT p.name FROM bank_account AS b JOIN person AS p ON p.id = b.person_id ORDER BY b.id DESC LIMIT 1",
         "SELECT p.name FROM bank_transaction AS t JOIN bank_account AS b ON b.id = t.counterparty_id JOIN person AS p ON p.id = b.person_id WHERE t.amount = {chain_last}",
         "SELECT p.name FROM bank_transaction AS t JOIN bank_account AS b ON b.id = t.counterparty_id JOIN person AS p ON p.id = b.person_id WHERE t.amount BETWEEN {chain_last} - 25 AND {chain_last} + 25",
         "SELECT p.name FROM bank_transaction AS t JOIN bank_account AS b ON b.id = t.counterparty_id JOIN person AS p ON p.id = b.person_id WHERE t.amount >= 30000 AND t.date >= {theft_date} AND p.name IN ('Lord Ashcombe', 'Paul Sernine', 'Horace Velmont', 'Raul Ortega', 'Ines de Almagro', 'Rupert Blakeney', 'Mr. Grey', 'Comtesse de Cagliostro')",
         "SELECT p.name FROM bank_account AS b JOIN person AS p ON p.id = b.person_id WHERE p.name IN ('Lord Ashcombe', 'Paul Sernine', 'Horace Velmont', 'Raul Ortega', 'Ines de Almagro', 'Rupert Blakeney', 'Mr. Grey', 'Comtesse de Cagliostro')"]),
]

# "Where to look": the Hint's second level, learn only (chapters_json ships it as `where`; season files never carry it).
# Table names in `backticks` render as links to the schema (app.js whereHtml). Owner-approved texts, 2026-10-28.
WHERE = {
 1: "You have the date. Now search `police_report`: the place, the type of crime and that date leave one report.",   # step 2; step 1 has its own
 2: "Read the theft report from chapter I again: it describes the suite the thief came from. `hotel_register` says who slept in each suite, on which nights, and at what price. A guest slept in a suite on a given night if they checked in on or before that night and checked out after it.",
 3: "Read what the neighbour told Ganimard in `interview`: his valet saw part of the plate and how the man paid. `cab_ride` has a column for each, and one for the date.",
 4: "Take the plate from chapter III and list every ride it made that week. One drop-off address keeps coming back, so count the rides per address.",
 5: "The address from chapter IV has its own id in `address`. `person` points to it: one of the people living there has a trade that fits.",
 6: "Start from the jeweller's own account in `bank_account`, then his May payments in `bank_transaction`. \"Three pieces\" means three payments to the same account, so group by the account that received them.",
 7: "Before choosing a box, count the Ritz telegrams of the 18th in each of Ganimard's four boxes, with CASE WHEN inside a GROUP BY. The quietest box is not the one most people guess. A suspect's card gives the signature letter.",
 8: "Read the telegram from chapter VII again: it names a drink and a habit. The telegram is all in uppercase, but `room_service` writes the drink in ordinary letters. Number each suite's orders of the 18th by time, and look for a suite whose first order matches. The register names its guest.",
 9: "Put each of the neighbour's trunks next to the ticket it travelled on and the name of that ticket's holder. Then ask who belongs to his household and who does not.",
 10: "First find the regulars, guests with six stays or more. Two stays share a night when each one starts before the other ends, so join `hotel_register` to itself on that.",
 11: "A suite can make noise in three ledgers: the lift, room service and telegrams. Put that night's events from all three into one list, then use LAG to measure each suite's gap since its previous event.",
 12: "Start from the account of chapter VI. At each step, follow the one transfer worth 98 per cent of the previous one. Some transfers are paid in parts, so add them up per pair of accounts first. WITH RECURSIVE repeats the step.",
}
for _ch in CHAPTERS:
    _ch["where"] = WHERE[_ch["n"]]

# "How it's done": shown in learn mode once the chapter is solved, above the reference SQL (its discovery queries and
# solution). chapters_json ships each chapter's steps and SQL encrypted under its own answer (howto_box). Story rules:
# never quote an earlier chapter's answer literally, never a planted value (a test checks). `name` renders as code.
HOWTO = {
 1: ['The story names one witness, the night porter Marcel Duroc. Read his statement in `interview` before touching the reports.',
     "He heard the lift at ten past two. Past midnight is already the next day, so the theft is filed under the 18th of May, not the 17th of the chapter's title.",
     'In `police_report`, filter on three columns at once with WHERE and AND: the place (the Ritz), the type (a theft) and that date. One row is left, and its id is the answer.',
     "LIKE on the story's words (sapphire, balcony, the calling card) is the trap. Each word also turns up in other reports, and even among the Ritz's thefts each one matches at least one other, filed on the 17th or the 19th. Only the date tells them apart."],
 2: ['Read the description of the theft report from chapter I. It says the thief came over the balcony of the next suite, the dearest one on the floor, and that the lift went at 02:10: the night of the 17th to the 18th.',
     '`hotel_register` has one row per stay. Keep the second floor and the stays that cover that night: checked in on or before the 17th, checked out after it. Seven stays are left.',
     'Sort them by price, highest first (ORDER BY price DESC), and keep the first row with LIMIT 1. Its guest is the answer.',
     'The trap is sorting by price without the dates. The register runs from January, and the dearest stays on that floor took place in other months, under other names.'],
 3: ['His Lordship told Ganimard what his valet saw. His statement is in `interview`, under his own name: the valet saw how the plate began, and the man paid the driver in English coins.',
     "`cab_ride` has a column for each fact: `plate`, `currency` and `date`. SELECT DISTINCT currency shows that English coins are written 'pound'.",
     'LIKE with a % after the known start matches every plate that begins that way. Add the 18th and the currency, and one cab is left.',
     'Each condition closes a trap. The pattern alone matches dozens of cabs and some four thousand fares. Without the date, a hundred-odd of those fares were paid in pounds, six of them on the 17th. And on the 18th a second cab leaves the square the valet names, at 02:30, paid in francs.'],
 4: ['Start from the plate you found in chapter III and the week the story gives, the 13th to the 19th of May (BETWEEN on `date`).',
     'That cab made some sixty rides that week, too many to read one by one. GROUP BY dropoff puts the rides to each address together, and COUNT(*) counts them.',
     "Keep the groups with HAVING COUNT(*) >= 3 (or sort by the count, as the first query below does): one address comes back three times, two others twice. That is the fence's door.",
     'The trap is the ride of the theft night. That night the cab drops its man in Montmartre with no street written down. The three visits to the fence are by day, on the 13th, the 14th and the 16th, before the job.'],
 5: ['The address from chapter IV has its own row in `address`, split into a number and a street. That row has an id.',
     '`person` stores no street, only `address_id`. A JOIN of `person` to `address` ON person.address_id = address.id lists the five tenants the story promised.',
     "One of them gives the trade Ganimard expects of a fence: occupation = 'jeweller'. That tenant's name is the answer.",
     'A subquery does the same job: find the address id first, then the people whose address_id equals it. The first two queries below take that road.'],
 6: ['The jeweller from chapter V has an account in `bank_account`, linked to him by `person_id`.',
     'His payments are the rows of `bank_transaction` whose account_id is that account; the account paid is `counterparty_id`. Keep May, the 1st to the 31st. The solution joins the three tables in one query; finding his account number first, as the queries below do, works too.',
     '"Three pieces" means three payments to the same account: GROUP BY counterparty_id, then HAVING COUNT(*) = 3.',
     'Two accounts were paid that way. "Paid best" means the bigger total, so ORDER BY SUM(amount) DESC LIMIT 1.',
     'Without the count of three you land on a decoy: the biggest single payment is one transfer, and the biggest May total is four payments to another account.'],
 7: ['Lupin\'s telegram in chapter VI says he wired from the Ritz desk "at its quietest". The story says what quiet means: of Ganimard\'s four boxes, the one with the fewest Ritz telegrams on the 18th.',
     "Each telegram's hour is in `telegram.time`. CASE WHEN turns a time into its box: before 06:00 night, before 12:00 morning, before 18:00 afternoon, else evening. The WHENs are tried in order, so a telegram at 09:30 fails the first test and lands in the morning.",
     'GROUP BY that box and COUNT(*) gives four numbers, one per box. Read them before guessing. The night is busy, and the afternoon has the fewest telegrams, because Paris was at the races at Longchamp.',
     "Ortega's card in the Suspects file gives Lupin's letter, R. Four telegrams from the Ritz were signed R. that day, one in each box, and three of them read alike, so the text cannot tell you which is his.",
     'Keep the R. telegram that sits in the quietest box, the afternoon. Its id is the answer. The guess "a thief sends his telegrams at night" picks the night\'s R. telegram, which is not his.'],
 8: ['The telegram from chapter VII reads "as always my first order before dawn" and names a champagne. Ganimard adds that before dawn means before six.',
     '`room_service` holds every order of the 18th with its suite and time. "First order" means the earliest order of each suite. RANK() OVER (PARTITION BY suite ORDER BY time) numbers each suite\'s orders from 1 and starts again at 1 for the next suite.',
     'Keep the rows ranked 1 whose item is that champagne (the ledger writes it in ordinary letters, not all in uppercase like the telegram) and whose time is before 06:00. One suite is left.',
     'Room service knows suites, not names. `hotel_register` says who slept in that second-floor suite on the night of the 18th (checked in on or before the 18th, out after it). That guest is the answer.',
     "The rank closes two traps that lead to the same wrong suite, Ortega's. He drank the same champagne before dawn, earlier than anyone, but after a coffee: for him it was the second order, so it is not ranked 1."],
 9: ['`luggage` lists every trunk with the name on its label (`owner_name`) and the ticket it travelled on (`ticket_id`). Keep the trunks labelled for the neighbour from chapter II: eight of them.',
     "Join each trunk to `train_ticket` on ticket_id, then the ticket to `person` on person_id, to read the name of the ticket's holder.",
     "His household is three people: His Lordship, his valet and his maid, named in the story. NOT IN removes them, and one trunk is left: it travelled on an outsider's ticket.",
     "A trunk alone on its ticket, or a holder seen only once, looks odd but proves nothing: the maid's trunk travels alone on her own ticket, so either shortcut returns two trunks. The holder's name is what to check."],
 10: ['The telegram of chapter IX says a regular bought the ticket. Regulars have six stays or more: GROUP BY guest_name HAVING COUNT(*) >= 6 in `hotel_register`. That is a hundred-odd names.',
     'Two stays share a night when each one starts before the other ends: a.checkin < b.checkout AND b.checkin < a.checkout. Joining the register to the stays of the gentleman from chapter VIII on that rule lists everyone who slept at the Ritz on a night he was there.',
     'Keep the regulars missing from that list (a LEFT JOIN with IS NULL, or NOT IN). Almagro and Sernine each crossed him at least once, so one regular is left: the same man under a second name.',
     'His suite, his price or the length of his stays lead nowhere: his suite had other guests before May, nobody else pays his price, and his six-night rhythm points at a stranger. The second name shows up only through dates that never overlap.'],
 11: ['The porter heard the lift at 02:10. The story says a second-floor suite went quiet for an hour around then, in every ledger.',
     "Three ledgers record a suite's noise at night: `lift_log`, `room_service` and `telegram` (the telegrams charged to a suite). UNION ALL stacks their (suite, time) pairs into one list for the 18th before 06:00.",
     "LAG(time) OVER (PARTITION BY suite ORDER BY time) puts each event next to the same suite's previous one. The time between the two is that suite's silence.",
     'A silence that merely covers 02:10 is not enough: the lift did a round of the floor at 01:30 and another at 02:20, so every suite on the floor has one. Keep the silence that starts at or before 02:10 and lasts until 03:10 or later, an hour after the lift the porter heard. One suite is left; the lift log (the first query below) shows it rang at 02:05 and again at 03:10.',
     "The longest silence is a trap: Velmont's suite is quiet for longer, but it starts after the lift went, while he was painting. Counting lift rings is another: a second suite rang only twice that night, at 01:30 and 02:20, fifty minutes apart. And a suite can be quiet in the lift while it orders supper or sends a telegram, which is why the three ledgers are stacked before measuring."],
 12: ["Start from the shell account of chapter VI and its forty thousand francs, as the story's table says.",
     'One door was paid in two halves, so first add up the transfers per pair of accounts: GROUP BY account_id, counterparty_id with SUM(amount), on the rows of `type` transfer from the theft day on.',
     'WITH RECURSIVE repeats a step. The first row is the shell account; each next row is the transfer out of the current account worth 98 per cent of the current amount, within a franc (ABS(amount - previous * 0.98) <= 1).',
     "Stop at the seventh door (hop = 7), then join that account to `bank_account` and `person` to read its owner's name.",
     'Other large transfers run in the same weeks, and one account on the road pays somebody else the same day, so following the biggest transfer, or any account above a sum, leads elsewhere. The 98 per cent rule, within a franc, is the one that stays on the road.'],
}
for _ch in CHAPTERS:
    _ch["howto"] = HOWTO[_ch["n"]]

# The Suspects gallery. A suspect appears once met: when the story of an unlocked chapter names them (`meet`),
# or earlier if a query result the student sees shows their name. Each note is added to the bio once chapter n
# is unlocked (reached), so it may tell what the chapter before it revealed, never the one being played.
# `cleared`: the solved chapter that clears them on the case board's suspects strip (crossed out), the chapter
# whose decoy they are: Ashcombe and Ortega once Part I's culprit is named (VIII), Sernine and Almagro with X,
# Velmont with XI. Blakeney is the culprit, never cleared. Nobody is crossed out before VIII is solved, so the
# strip never leaves one face standing while the culprit is still to find (test_site.mjs walks I-XII).
CAST = [
    dict(name="Lord Ashcombe", cleared=8, nationality="English", meet=3,
         bio="Peer of the realm. Collects clocks and grievances.",
         notes=[[3, "Was at the Opera until one, asleep at the Ritz before two. His valet saw a man in an English coat leave by the service door."],
                [9, "Left for London on the boat train of the 19th, with his trunks."],
                [10, "Carried the Blue Star through customs with a clear conscience, in a trunk he never packed."]]),
    dict(name="Paul Sernine", cleared=10, nationality="French", meet=10,
         bio="Rentier. Nobody has ever seen him pay for anything.",
         notes=[[10, "A regular at the Ritz since January."],
                [11, "Slept at the Ritz on the night of 11 January, when Mr. Blakeney did."]]),
    dict(name="Horace Velmont", cleared=11, nationality="French", meet=11,
         bio="Painter of society portraits. Paints mostly at night.",
         notes=[[11, "Seldom in his suite after dark."],
                [12, "Out from 02:30 to 05:55 on the night of the theft, painting the Prefect's wife. The Prefect confirms it, twice."]]),
    dict(name="Raul Ortega", cleared=8, nationality="Argentine", meet=7,
         bio="Cattle baron. Signs everything with a flourish and an R.",
         notes=[[7, "Complains that the Ritz desk keeps mixing up his telegrams with another guest's, who also signs R."],
                [8, "Wired Buenos Aires from the Ritz desk at 06:20 on the 18th: morning, by Ganimard's clock."],
                [9, "Drinks champagne before dawn, but only after his coffee."]]),
    dict(name="Ines de Almagro", cleared=10, nationality="Spanish", meet=10,
         bio="Widow. Never travels without her maid.",
         notes=[[10, "A regular at the Ritz since January, never without her maid."],
                [11, "Slept at the Ritz on the night of 11 January, when Mr. Blakeney did."]]),
    dict(name="Rupert Blakeney", nationality="English", meet=9,
         bio="Gentleman of leisure from Bath.",
         notes=[[9, "His first order before dawn on the 18th: champagne, as always."],
                [10, "Wears an excellent coat, the kind a booking clerk remembers."],
                [11, "At the Ritz every other week since January, never on the same nights as Mr. Grey."],
                [12, "His suite was silent from 02:05 to 03:10 on the night of the theft."]]),
]

# keys are normalised names (see generate_db.normalise), so the page can look a wrong answer up directly
WRONG_SUSPECTS = {
  "paul sernine": "An anagram, Ganimard? Lupin is vain, not stupid. Sernine is released with apologies.",
  "horace velmont": "Velmont went out after the lift the porter heard, to paint the Prefect's wife until dawn. The Prefect confirms it, twice.",
  "raul ortega": "Senor Ortega produces a receipt for the champagne and a lawyer for everything else.",
  "ines almagro": "The Senora faints. The maid does not. Neither is Lupin.",
  "ashcombe": "You arrest the peer in the neighbouring suite. He is the Prefect's cousin. Awkward.",
  "arsene lupin": "Yes. Under which name? That is rather the question.",
  "grey": "Mr. Grey checked out this morning. The concierge is certain, because Mr. Grey tipped him.",
  "ganimard": "The inspector reads your note, takes off his hat, and puts it back on. 'Out.'",
}
WRONG_DEFAULT = [
  "Ganimard reads your note twice and lights his pipe. 'No.'",
  "The clerk before you was dismissed for less. Try again.",
  "Not that, mon petit. Look at the archives again.",
]
ENDINGS = dict(
  part1="Gare du Nord, 20 May, 09:10. **Ganimard** is early: *Lupin had asked him not to be late.* His hand falls on the shoulder of **{lupin_alias}, Esq.**\n\n*'Monsieur {lupin_alias}. You are under arrest.'*\n\nThe gentleman smiles. *'Delighted, Inspector.'* He lets the inspector take the small velvet case from his hand. Ganimard opens it. *It is empty.*\n\nA gendarme leads the prisoner away in handcuffs, still smiling. Behind them, the boat train pulls out, a day behind the Blue Star: *it crossed yesterday, in a trunk.*",
  part2="The **Comtesse** receives **Ganimard** in her suite; the stone, she reminds him, was insured for three hundred thousand francs. She offers tea. Ganimard declines, *which is a first*, and lays the bank's ledger on her desk: sold for forty thousand, insured for three hundred.\n\n*'Arithmetic, Inspector.'*\n\n*'Madame la Comtesse, you are under arrest.'* The jeweller bought nothing: the forty thousand were hers, sent round seven doors to come home as a sale. She asks for her furs. You are promoted to a desk with a window. **Lupin**, in London, sends a telegram.",
)

TEXT = {
 1: dict(
  title="The Night of the 17th",
  title_compete="The Night Manager",
  telegram_compete="MY DEAR GANIMARD STOP NOT ME THIS TIME STOP I HAVE A FRIEND WITH THE SAME TASTE IN ROOMS STOP A L",
  story="*Four in the morning, the Prefecture.* **Ganimard** comes back from the Ritz with his collar undone and his temper worse. He drops a stack of police reports on your desk: *every theft, fraud and lost umbrella in Paris this spring.*\n\n*'**One of these is ours**, clerk. **Marcel Duroc**, the night porter, was in the lobby all night. He never sleeps and never forgets.'*",
  story_compete="*June, four in the morning, the Prefecture.* The Ritz file is still open on **Ganimard**'s desk, and now the *Hotel Meurice* has been burgled. He drops a stack of police reports on your desk: *every theft, fraud and lost umbrella in Paris this spring.*\n\n*'**One of these is the Meurice**, clerk. **Hippolyte Morand**, the night manager, found the damage himself. His clocks and ours have never agreed, so he will swear to the night only to within a day. And mind what he says it was not.'*",
  objective="Which report is ours, filed under that date?",
  answer_form="the report id",
  telegram="MY DEAR GANIMARD STOP YOU FOUND THE REPORT STOP THE BALCONY WAS DELIGHTFUL STOP I LEFT MY CARD ON THE PILLOW STOP A L"),
 2: dict(
  title="The Neighbouring Suite",
  title_compete="Below the Royal Pair",
  telegram_compete="MY DEAR GANIMARD STOP MY FRIEND NEVER WALKS STOP THE RIVAL COMPANY KEEPS BETTER BOOKS THAN YOURS STOP A L",
  story="**Ganimard** drops the report you found back on your desk. *'It is all in here, clerk, if you read it properly. I am not paid to read twice.'*\n\nThe Ritz has sent over its *register*: every guest, every suite and every price since January.",
  story_compete="**Ganimard** reads the Meurice report you found and swears, once. *'A friend, he says. Lupin has no friends, clerk, only names. He has habits, though. What he did at the Meurice in June, he had done at the Ritz in May: the same floor, the same taste in rooms.'*\n\nThe Ritz has sent over its *register*: every guest, every suite and every price since January. *'On that floor, the two dearest suites share one price: the royal pair. He never touches those. Find me **the one just below the royal pair**, the night of the 17th of May.'*",
  objective="The report says where the thief came from. Who slept there that night?",
  answer_form="the guest's name",
  telegram="MY DEAR GANIMARD STOP HIS LORDSHIP SNORES STOP I CROSSED HIS BALCONY TWICE AND HE NEVER STIRRED STOP HIS VALET SLEEPS LESS STOP ASK HIM ABOUT MY COAT STOP A L"),
 3: dict(
  title="A Plate in the Dark",
  story="**His Lordship**, woken at dawn, is displeased but useful. *'My valet saw the man,'* he says, *'and I have told your inspector what he saw. Read it, if you doubt a peer's memory.'*\n\nThe cab company keeps a book of every fare. **Ganimard** wants **the cab that took our man**.",
  story_compete="Whoever slept in that room did not leave on foot. **Ganimard** has found a second cab book: a rival company, which writes down its fares as carefully as the first and trusts its drivers less.\n\nIts despatcher, **Firmin Lagarde**, has already talked to the inspector. *'He is sure of how the plate began, and of one figure near the end. Read what he said, then find me **the cab that took him**.'*",
  objective="Read what the neighbour told Ganimard, then find the cab.",
  answer_form="the plate",
  telegram="MY DEAR GANIMARD STOP THE CAB SMELLED OF CIGARS STOP THE DRIVER KNOWS THE WAY STOP HE HAS TAKEN ME THERE BEFORE STOP READ HIS WEEK STOP A L"),
 4: dict(
  title="The Cab's Week",
  telegram_compete="MY DEAR GANIMARD STOP THREE DAYS AT THE SAME DOOR STOP FIVE TENANTS AND A CONCIERGE WHO SEES NOTHING STOP A L",
  story="**Ganimard** snorts at the plate. *'A gentleman thief does not hail cabs, clerk. He keeps one, with a driver paid to forget where he goes. But the company pays the same driver to write it all down.'*\n\nThe book holds some sixty fares for that cab in the week of the theft, from the 13th to the 19th of May. *'A thief with a plan visits his fence before the job. Find me **the address this cab kept going back to**. I do not want the list. I want the address.'*",
  story_compete="**Ganimard** taps the plate you found in chapter III. *'A second cab book, clerk, and a driver paid to forget. But his company pays him to write it all down.'*\n\nThe book holds that cab's fares for the week of the theft, from the 13th to the 19th of May. *'A wedding brings a cab back to one door again and again in a single afternoon. A fence brings it back day after day. Find me **the address it went back to on three different days**.'*",
  objective="Where did the cab from chapter III keep going, the week of the theft?",
  answer_form="the address",
  telegram="MY DEAR GANIMARD STOP THREE TIMES TO THE SAME DOOR STOP HABIT IS THE ENEMY OF ART STOP THE HOUSE HAS FIVE TENANTS AND ONE OF THEM OWNS A LOUPE STOP A L"),
 5: dict(
  title="The Boarding House",
  telegram_compete="MY DEAR GANIMARD STOP HE BANKS AT THE SOCIETE GENERALE STOP A TIDY MAN PAYS IN TIDY SUMS STOP A L",
  story="The address is a boarding house: five tenants, and a landlady who has *seen nothing since 1889*.\n\n**Ganimard** wants the jeweller among them. Every fence in Paris calls himself a jeweller.",
  story_compete="The address is a boarding house: five tenants, and a concierge who has *minded her own business since the Commune*.\n\nOne of the tenants is a jeweller, and **Ganimard** could not care less. *'Every fence in Paris calls himself a jeweller, clerk, so ours calls himself nothing at all. He came to the police before we came to him: find me **the tenant who gave us a statement**.'*",
  objective="Who is the jeweller at the address from chapter IV?",
  answer_form="the person's name",
  telegram="MY DEAR GANIMARD STOP GRIMAUD PAID ME WELL AND PROMPTLY STOP HE BANKS AT THE CREDIT LYONNAIS STOP HE PAYS A GREAT MANY PEOPLE STOP A L"),
 6: dict(
  title="Follow the Francs",
  telegram_compete="MY DEAR GANIMARD STOP TWO HALVES TO THE FRANC STOP YOU ARE LEARNING STOP HIS BROKER CONFIRMED IT FROM THE BOURSE STOP A L",
  story="The jeweller banks at the *Credit Lyonnais*, and **Ganimard** has a warrant, so the bank hides nothing. Its ledger has one line per transfer: the account that paid, the account that was paid, the sum and the day.\n\n*'A fence pays a thief in three pieces, clerk: one before the job, one for the silence, one for the road. The bank does not blink at small sums. And of all the men he paid that way in May, **ours was paid best**.'*",
  story_compete="The fence banks at the *Societe Generale*, and **Ganimard**'s warrant opens that ledger: one line per transfer, the account that paid, the account that was paid, the sum and the day.\n\n*'A tidy man, clerk. No three pieces for him: he paid his man in **two equal halves** in May, the same to the franc. Not two different sums, and not three.'*",
  objective="Of the accounts the jeweller from chapter V paid in three pieces in May, which received the most?",
  answer_form="the account number",
  telegram="MY DEAR GANIMARD STOP THREE PIECES AND THE BEST SHARE STOP YOU ARE LEARNING STOP I CONFIRMED RECEIPT BY WIRE FROM THE RITZ DESK AT ITS QUIETEST STOP THE CLERK THERE READS NOTHING STOP A L"),
 7: dict(
  title="The Quietest Hour",
  title_compete="The Busiest Hour",
  telegram_compete="MY DEAR GANIMARD STOP YOU READ HIS WIRE STOP A MAN OF HABIT IS A MAN WITH A ROOM NUMBER STOP A L",
  story="Lupin wrote that he confirmed the payment by telegram from the Ritz desk, at its quietest. The desk sent a hundred and seventy-odd telegrams on the 18th, and its clerk is *too proud to have read any of them*.\n\n**Ganimard** does not count hours the way you do. His day has four boxes:\n\n| Box | From | Before |\n| Night | 00:00 | 06:00 |\n| Morning | 06:00 | 12:00 |\n| Afternoon | 12:00 | 18:00 |\n| Evening | 18:00 | midnight |\n\n*'The quietest box is the one with the fewest telegrams, clerk. His telegram is in it. He signs with one letter, which is one more than he needs. Which letter? Ask **Senor Ortega**: his card is in the Suspects file, and the desk has heard his complaint all week.'*",
  story_compete="The money was confirmed by telegram, through a broker at the *Bourse*. **Anatole Brissac** signs every telegram he sends, and the Bourse telegraph office sent dozens on the 18th.\n\nThe Bourse keeps its own hours, and **Ganimard** boxes its day its own way:\n\n| Box | From | Before |\n| Before the bell | 00:00 | 10:00 |\n| The session | 10:00 | 15:00 |\n| The call | 15:00 | 17:00 |\n| After hours | 17:00 | midnight |\n\n*'A broker hides in a crowd, clerk. He sent telegrams in three of those boxes that day, and his real telegram went out in **the busiest box**, the one with the most telegrams.'*",
  objective="Find the telegram he signed at the Ritz desk on the 18th, in the quietest of Ganimard's four boxes.",
  answer_form="the telegram id",
  telegram="MY DEAR GANIMARD STOP YOU READ MY WIRE STOP AS ALWAYS MY FIRST ORDER BEFORE DAWN STOP A MAN OF HABIT IS A MAN WITH A ROOM NUMBER STOP A L"),
 8: dict(
  title="The First Order Before Dawn",
  title_compete="The Last Order Before Dawn",
  story="**Ganimard** reads aloud the telegram you found in chapter VII: *'as always my first order before dawn'*. It names the drink, too.\n\n*'A man of habit is a man with a room number, clerk. And before dawn, at my age, means before six.'*",
  story_compete="**Ganimard** reads aloud the broker's telegram you found in chapter VII. It names his habit before dawn, *as always*.\n\n*'A broker who sells a stolen stone sleeps near it, clerk. That night he slept at the Ritz, and room service writes down every order, in order. I want the suite where it was **the last order before dawn**. And before dawn, at my age, means before six.'*",
  objective="The telegram from chapter VII describes a habit. Whose was it, on the 18th?",
  answer_form="the guest's name",
  telegram="MY DEAR GANIMARD STOP GARE DU NORD NINE FIFTEEN STOP DO NOT BE LATE STOP THE BLUE STAR SENDS REGARDS FROM LONDON STOP CHAPTER IX IF YOU DARE STOP A L"),
 9: dict(
  title="The Trunk",
  story="**Ganimard** has gone home to his cat: his prisoner walked out of the *Depot* on the 21st, and the gendarme who led him away has not been found. *You have not gone home.*\n\nThe Blue Star *'sends regards from London'*. The boat train left the Gare du Nord on the 19th, and the peer from chapter II was on it with his valet, **Bertram Hobbs**, his maid, **Ada Pringle**, and his trunks. Each of the three held a ticket. The *Compagnie du Nord* enters every trunk under an owner's name and a ticket number, and nobody checks that the two agree.",
  objective="Find the trunk labelled for the neighbour that travelled on the ticket of someone outside his household.",
  answer_form="the trunk number",
  telegram="MY DEAR CLERK STOP HIS LORDSHIP CARRIED THE STONE THROUGH CUSTOMS WITH A CLEAR CONSCIENCE STOP THE TICKET WAS BOUGHT BY A REGULAR STOP YOU HAVE NEVER SEEN US TOGETHER STOP A L"),
 10: dict(
  title="Never Seen Together",
  story="The ticket held by no one in His Lordship's household was bought for cash. The booking clerk remembers only *'a regular, monsieur, English, excellent coat'*, which describes half the Ritz's second floor.\n\nThe regulars include the **Senora de Almagro**, **M. Sernine** and the gentleman from chapter VIII. You have *a suspicion of the theatrical kind*: **two names, one man**. And one man cannot sleep in two suites on the same night.",
  objective="Find the regular (six stays or more) who has never slept at the Ritz on the same night as the gentleman from chapter VIII.",
  answer_form="the guest's name",
  telegram="MY DEAR CLERK STOP BLAKENEY IN THE ODD WEEKS GREY IN THE EVEN STOP THE CONCIERGE NEVER NOTICED STOP ON THE NIGHT OF THE 17TH MY SUITE WAS VERY QUIET FOR ONE HOUR STOP A L"),
 11: dict(
  title="The Silence",
  story="**Ganimard** is back at his desk, and wants to know **who was out of his suite when the sapphire went**. A Ritz suite is never quite silent at night: the lift boy notes every ring, room service every order, and the telegraph desk every telegram charged to a suite.\n\nLaid side by side, the three ledgers show one suite on the second floor going quiet for an hour, around the time the porter heard the lift at 02:10. It is not the only quiet suite. **M. Velmont** paints at night, in his studio, and often comes back to the Ritz only at dawn.",
  objective="Which suite fell silent on the night of the theft?",
  answer_form="the suite number",
  telegram="MY DEAR CLERK STOP ONE HOUR AND FIVE MINUTES STOP THE BALCONY THE STONE THE CAB THE JEWELLER AND BACK FOR CHAMPAGNE STOP AND THE FORTY THOUSAND FRANCS STOP WHERE DO YOU THINK THEY WENT STOP A L"),
 12: dict(
  title="Follow the Money",
  story="The forty thousand francs did not stay in the shell account of chapter VI. They moved on, through shell accounts at three other banks, into June. What **Ganimard** knows:\n\n| The road | |\n| Starts | at the shell account of chapter VI, forty thousand francs |\n| First move | the 20th of May, then every three days or so |\n| At every door | two per cent stays behind: the next account gets ninety-eight |\n| One door | was paid in two halves, the same day |\n| Doors | seven |\n\nFollow the ninety-eight per cent, and only the ninety-eight per cent, and **read the name on the last account**. Ganimard will not like it.",
  objective="Follow the ninety-eight per cent from the account of chapter VI, seven doors down. Whose is the last account?",
  answer_form="the person's name",
  telegram="MY DEAR GANIMARD STOP INSURANCE PAYS THREE HUNDRED THOUSAND FOR A STONE WORTH FORTY THOUSAND STOP ARITHMETIC IS THE GREATEST OF CRIMES STOP A L"),
}
for _ch in CHAPTERS:
    _ch.update(TEXT[_ch["n"]])

# Chapter I in two steps (owner, 2026-10-31; learn only, compete keeps one): step 1 asks the date the theft is filed
# under (Duroc's interview: the lift went past midnight, so the 18th, not the 17th of the title), step 2 the report.
# The step shares the chapter's numeral, story and Hint; generate_db checks it like a chapter (solution, traps,
# discovery) and refuses every spelling of the 17th (`wrong`). Its traps are chapter I's report searches reading the
# date instead of the id: each matches a Ritz report of the 17th or the 19th too, so only Duroc settles the night.
CHAPTERS[0]["step1"] = dict(
  n=1, board="Date of the theft", answer_key="theft_date", answer_form="the date",
  objective="Mr. Duroc knows which night. Under which date is the theft filed?",
  where="Read what the night porter told the police in `interview`. He says when he heard the lift. Which date does that hour fall on?",
  discovery=CHAPTERS[0]["discovery"],
  solution="SELECT date FROM interview WHERE person_name = 'Marcel Duroc'",
  naive="SELECT date FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft'", naive_rows=None,
  traps=[t.replace("SELECT id ", "SELECT date ").replace("SELECT pr.id ", "SELECT pr.date ") for t in CHAPTERS[0]["traps"]] +
        ["SELECT date FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND date BETWEEN 19120516 AND 19120519",
         "SELECT date FROM police_report WHERE place = 'Hotel Ritz' ORDER BY date DESC LIMIT 1"],
  wrong=["19120517", "1912-05-17", "17/05/1912", "17 May 1912", "Friday 17 May 1912", "the night of the 17th", "17th of May"])
assert all(t.startswith(("SELECT date ", "SELECT pr.date ")) for t in CHAPTERS[0]["step1"]["traps"]), \
    "a step 1 trap must read the date (a chapter I trap spelled otherwise stayed an id query)"


# Replies to likely wrong answers (owner, 2026-12-08, after the chapter II drop-off study; learn only, plan
# docs/superpowers/plans/2026-12-08-wrong-answer-replies.md). Per question a list in precedence order; each miss has an
# `id` (the only thing GA sees), a `reply` and either `query` (run at build time on that build's database: every
# first-column value is a wrong value; never LIMIT, a tie would hash one row of several) or `values` (formatted with V);
# `date=True` spells each value as a date (generate_db.date_short). generate_db.miss_hashes ships hashes only and
# fails the build when a miss matches nothing, too much (MISS_MAX) or an accepted answer. A reply names the step
# skipped, never a property of the answer, never a count of what is left, never a planted value or an answer.
_NIGHT = "hotel_register WHERE checkin <= {eve_date} AND checkout > {eve_date}"
_WEEK = "FROM cab_ride WHERE plate = '{plate}' AND date BETWEEN 19120513 AND 19120519"
_PAID = "FROM person AS p JOIN bank_account AS b ON b.person_id = p.id JOIN bank_transaction AS t ON t.account_id = b.id WHERE p.name = '{fence}' AND t.date BETWEEN 19120501 AND 19120531"
_TOP = " SELECT acc FROM pay WHERE amount = (SELECT MAX(amount) FROM pay)"
_TRUNKS = "SELECT l.trunk_no FROM luggage AS l JOIN train_ticket AS t ON l.ticket_id = t.id JOIN person AS p ON p.id = t.person_id WHERE l.owner_name = '{neighbour}' AND p.name "
MISSES = {
 "1step": [
  dict(id="decoy_date", date=True, query="SELECT date FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND date BETWEEN 19120516 AND 19120519 AND date NOT IN ({theft_date}, {eve_date})",
       reply="That date is on a report with the right words in it, clerk, and the wrong night. Mr. Duroc was there: read him."),
  dict(id="hour", values=["02:10", "2h10", "2.10 am", "ten past two", "deux heures dix", "las dos y diez"],
       reply="That is an hour, clerk. Under which date does it fall?")],
 1: [
  dict(id="other_day", query="SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND type = 'theft' AND date BETWEEN 19120516 AND 19120519 AND date <> {theft_date}",
       reply="A theft at the Ritz, clerk, filed under another date. You have the date: keep to it."),
  dict(id="not_theft", query="SELECT id FROM police_report WHERE place = 'Hotel Ritz' AND date = {theft_date} AND type <> 'theft'",
       reply="Filed at the Ritz under that date, clerk, and nothing was stolen in it. Look at the type of crime."),
  dict(id="elsewhere", query="SELECT id FROM police_report WHERE place <> 'Hotel Ritz' AND date = {theft_date} AND type = 'theft'",
       reply="A theft filed under that date, clerk, somewhere else in Paris. Ours was at the Ritz."),
  dict(id="date_again", date=True, values=["{theft_date}"], reply="That is the date, clerk. Now the report filed under it.")],
 2: [
  dict(id="no_night", query="SELECT guest_name FROM hotel_register WHERE floor = 2 AND price = (SELECT MAX(price) FROM hotel_register WHERE floor = 2)",
       reply="Nobody paid more on that floor, clerk, but when? The register runs since January, and the thief needed one night."),
  dict(id="victim", values=["{comtesse}"], reply="Madame is the victim, clerk. The report says where the thief came from: read it again."),
  dict(id="same_night", query="SELECT guest_name FROM " + _NIGHT + " AND floor = 2",
       reply="On that floor that night, clerk, and not the only one. The report says more about the suite than that."),
  dict(id="wrong_floor", query="SELECT guest_name FROM " + _NIGHT + " AND price = (SELECT MAX(price) FROM " + _NIGHT + ")",
       reply="The dearest bed in the house that night, clerk, and on the wrong floor. Read the report again.")],
 3: [
  dict(id="other_start", query="SELECT plate FROM cab_ride WHERE date = {theft_date} AND currency = 'pound' AND pickup = 'Place Vendome' AND time < '06:00' AND plate NOT LIKE '{plate_prefix}%'",
       reply="Paid the way the valet saw, clerk, and from the square. But he also read how the plate began."),
  dict(id="francs", query="SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {theft_date} AND pickup = 'Place Vendome' AND currency = 'franc'",
       reply="The right square and the right start, clerk, and still not his cab. The valet noticed one thing more."),
  dict(id="opera", query="SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {theft_date} AND pickup = 'Opera' AND time < '06:00'",
       reply="That cab left from the Opera, clerk. Read where the valet was standing."),
  dict(id="eve", query="SELECT plate FROM cab_ride WHERE plate LIKE '{plate_prefix}%' AND date = {eve_date} AND currency = 'pound'",
       reply="Paid the way the valet saw and the right start, clerk, on the wrong day. The date is the first card on your board."),
  dict(id="prefix", values=["{plate_prefix}"], reply="That is how the plate begins, clerk. I want the rest of it.")],
 4: [
  dict(id="night_ride", query="SELECT dropoff " + _WEEK + " AND date = {theft_date}",
       reply="That is where the cab went on the one night, clerk. I asked where it kept going all week."),
  dict(id="twice", query="SELECT dropoff " + _WEEK + " GROUP BY dropoff HAVING COUNT(*) = 2",
       reply="The cab went there, clerk, but not often enough to call it a habit. Count the rides."),
  dict(id="pickup", query="SELECT pickup " + _WEEK + " GROUP BY pickup HAVING COUNT(*) >= 5",
       reply="That is where fares got in, clerk. I asked where one kept getting out."),
  dict(id="plate", values=["{plate}"], reply="That is the cab, clerk. Where did it keep going?")],
 5: [
  dict(id="housemate", query="SELECT p.name FROM person AS p JOIN address AS a ON p.address_id = a.id WHERE a.number = {fence_number} AND a.street = '{fence_street}'",
       reply="That one lodges at the same door, clerk, but look at the trade. I asked for the jeweller."),
  dict(id="trade", query="SELECT DISTINCT occupation FROM person WHERE occupation = 'jeweller'", reply="The trade I know, clerk. I want the name.")],
 6: [
  dict(id="biggest_one", query="WITH pay AS (SELECT t.counterparty_id AS acc, t.amount AS amount " + _PAID + ")" + _TOP,
       reply="The fattest single payment, clerk. I said three pieces."),
  dict(id="biggest_total", query="WITH pay AS (SELECT t.counterparty_id AS acc, SUM(t.amount) AS amount " + _PAID + " GROUP BY t.counterparty_id)" + _TOP,
       reply="The most money of all, clerk, but count the pieces."),
  dict(id="small_three", query="SELECT t.counterparty_id " + _PAID + " GROUP BY t.counterparty_id HAVING COUNT(*) = 3",
       reply="Three pieces, clerk, and small ones. Of those paid in three, which received the most?"),
  dict(id="own", values=["{fence_account}"], reply="That is his own account, clerk. I asked where the money went."),
  dict(id="wires", query="SELECT CAST(substr(text, 12, 5) AS INTEGER) FROM telegram WHERE text LIKE 'PAYMENT TO %'",
       reply="A number out of a telegram, clerk? The bank keeps a ledger. Use it.")],
 7: [
  dict(id="wrong_box", query="SELECT id FROM telegram WHERE office = 'Ritz' AND date = {theft_date} AND sender = 'R.'",
       reply="You chose the box before you counted, clerk. Four boxes: which is the quietest?")],
 8: [
  dict(id="not_first", query="SELECT guest_name FROM hotel_register WHERE floor = 2 AND checkin <= {theft_date} AND checkout > {theft_date} AND suite IN (SELECT suite FROM room_service WHERE date = {theft_date} AND item = '{champagne}' AND time < '06:00')",
       reply="He drank it before dawn, clerk. Was it the first thing he rang for? The wire says first."),
  dict(id="bottle", values=["{champagne}"], reply="That is the bottle, clerk. Who rang for it?")],
 9: [
  dict(id="household", query=_TRUNKS + "IN ('Bertram Hobbs', 'Ada Pringle')",
       reply="That trunk went on his own servant's ticket, clerk. A valet or a maid is his household."),
  dict(id="own_ticket", query=_TRUNKS + "= '{neighbour}'", reply="His trunk on his own ticket, clerk. Nothing odd in that.")],
 10: [
  dict(id="himself", values=["{lupin_alias}"], reply="He never met himself in the corridor, clerk, I grant you. I want the other man."),
  dict(id="crossed_once", values=["Paul Sernine", "Ines de Almagro"], reply="A regular, clerk, and nearly a stranger to him. But once is not never."),
  dict(id="six_nights", query="WITH n AS (SELECT guest_name, COUNT(*) AS c FROM hotel_register WHERE checkout - checkin = 6 AND guest_name <> '{lupin_alias}' GROUP BY guest_name) SELECT guest_name FROM n WHERE c = (SELECT MAX(c) FROM n)",
       reply="Six nights, clerk? I said six stays.")],
 11: [
  dict(id="lift_only", query="SELECT suite FROM lift_log WHERE date = {theft_date} AND time < '06:00' GROUP BY suite HAVING COUNT(*) <= 2",
       reply="Quiet in the lift, clerk. But the lift is one ledger of three."),
  dict(id="late_silence", values=["{velmont_suite}"], reply="A long silence, clerk, at the wrong hour for our thief. When did the porter hear the lift?"),
  dict(id="robbed", query="SELECT suite FROM " + _NIGHT + " AND guest_name IN ('{comtesse}', '{neighbour}')",
       reply="The thief passed that way, clerk. I asked which suite fell silent.")],
 12: [
  dict(id="big_transfer", query="WITH big AS (SELECT p.name AS name, t.date AS date FROM bank_transaction AS t JOIN bank_account AS b ON b.id = t.counterparty_id JOIN person AS p ON p.id = b.person_id WHERE t.amount > 20000 AND t.date >= {theft_date}) SELECT name FROM big WHERE date = (SELECT MAX(date) FROM big)",
       reply="A fat transfer, clerk, on the wrong road. Follow the ninety-eight per cent, door by door."),
  dict(id="sender", values=["{lupin_alias}", "{double_alias}", "Arsene Lupin"], reply="He sent it, clerk. He did not keep it. Whose is the last account?"),
  dict(id="jeweller", values=["{fence}"], reply="The jeweller paid in, clerk. Follow where the money went after that.")],
}
for _ch in CHAPTERS:
    _ch["misses"] = MISSES[_ch["n"]]
CHAPTERS[0]["step1"]["misses"] = MISSES["1step"]


# French and Spanish (plan docs/superpowers/plans/2026-12-04-french-spanish.md, section 2): an overlay per language
# (plot_fr.py, plot_es.py, UTF-8 NFC, outside the ASCII rule) keyed like this file. localised() merges it over deep
# copies of the English; structure, ids, answers, meet/cleared and the SQL's shape come from this file alone.
OVERLAY_KEYS = {"TEXT", "WHERE", "HOWTO", "CAST", "WRONG_SUSPECTS", "WRONG_DEFAULT", "ENDINGS", "STEP1", "DISCOVERY",
                "BOARD", "EXPLAIN", "SQL_LABELS", "LIKE", "MISSES"}
LEARN_TEXT = ["title", "story", "objective", "answer_form", "telegram"]   # each chapter's TEXT an overlay must translate


def _sql_literals(sql, f):
    """sql with every quoted literal's inner text replaced by f(text); identifiers and {placeholders} untouched."""
    import re
    return re.sub(r"'((?:[^']|'')*)'", lambda m: "'" + f(m.group(1).replace("''", "'")).replace("'", "''") + "'", sql)


def overlay_missing(ov):
    """What a language overlay (a dict) lacks, as readable paths: drift when the English changes fails the build."""
    get = lambda k: ov.get(k) or {}
    out = ["%s[%d]" % (k, ch["n"]) for k in ["WHERE", "HOWTO", "BOARD"] for ch in CHAPTERS if ch["n"] not in get(k)]
    out += ["TEXT[%d].%s" % (ch["n"], f) for ch in CHAPTERS for f in LEARN_TEXT if f not in get("TEXT").get(ch["n"], {})]
    out += ["EXPLAIN[%d]" % ch["n"] for ch in CHAPTERS if ch.get("explain") and ch["n"] not in get("EXPLAIN")]
    out += ["STEP1.%s" % f for f in ["objective", "answer_form", "board", "where"] if f not in get("STEP1")]
    out += ["CAST[%s]" % c["name"] for c in CAST if c["name"] not in get("CAST")]
    out += ["ENDINGS.%s" % k for k in ENDINGS if k not in get("ENDINGS")]
    out += [k for k in ["WRONG_SUSPECTS", "WRONG_DEFAULT"] if not get(k)]
    out += ["MISSES[%s].%s" % (k, m["id"]) for k, ms in MISSES.items() for m in ms if m["id"] not in get("MISSES").get(k, {})]
    return out


def localised(lang="en", overlay=None, cells=None):
    """The learn plot in one language: a namespace with CHAPTERS, CAST, WRONG_SUSPECTS, WRONG_DEFAULT, ENDINGS.
    overlay: a module or dict with any of OVERLAY_KEYS; None is the English as it is (any other language must cover
    every text, overlay_missing). cells: {english: translated} for the database's categorical values, which rewrites
    the plot SQL's plain literals (SQL_LABELS first, for CASE labels); a literal holding % is a LIKE pattern and goes
    through the overlay's LIKE map. Anything unmapped (names, places, plates) stays."""
    import copy, types
    ov = overlay if isinstance(overlay, dict) else {k: getattr(overlay, k) for k in OVERLAY_KEYS if hasattr(overlay, k)}
    assert set(ov) <= OVERLAY_KEYS, "unknown overlay keys %s" % (set(ov) - OVERLAY_KEYS)
    if lang != "en":
        missing = overlay_missing(ov)
        assert not missing, "%s overlay lacks %s" % (lang, ", ".join(missing[:20]))
    chapters = copy.deepcopy(CHAPTERS)   # one deepcopy: step 1 keeps sharing chapter I's discovery list
    cells, labels, like = cells or {}, ov.get("SQL_LABELS", {}), ov.get("LIKE", {})
    sqlx = lambda sql: _sql_literals(sql, lambda s: like.get(s, s) if "%" in s else labels.get(s, cells.get(s, s)))
    for ch in chapters:
        n = ch["n"]
        ch.update(ov.get("TEXT", {}).get(n, {}))
        for k, key in [("WHERE", "where"), ("HOWTO", "howto"), ("BOARD", "board"), ("EXPLAIN", "explain")]:
            if n in ov.get(k, {}):
                ch[key] = ov[k][n]
        for d, tr in zip(ch.get("discovery", []), ov.get("DISCOVERY", {}).get(n, [])):
            d.update(tr)
        if "step1" in ch:
            ch["step1"].update(ov.get("STEP1", {}))
        for q in [ch] + ([ch["step1"]] if "step1" in ch else []):
            for k in ["solution", "naive"]:
                q[k] = sqlx(q[k])
            if "traps" in q:
                q["traps"] = [sqlx(t) for t in q["traps"]]
            for m in q["misses"]:   # the reply in this language, the query with this database's literals
                m.update(reply=ov.get("MISSES", {}).get("1step" if q is not ch else n, {}).get(m["id"], m["reply"]))
                if "query" in m:
                    m["query"] = sqlx(m["query"])
        for d in ch.get("discovery", []):   # shared with step 1: rewritten once
            d["query"] = sqlx(d["query"])
    cast = copy.deepcopy(CAST)
    for c in cast:
        c.update(ov.get("CAST", {}).get(c["name"], {}))
    return types.SimpleNamespace(lang=lang, CHAPTERS=chapters, CAST=cast,
                                 WRONG_SUSPECTS=dict(ov.get("WRONG_SUSPECTS") or WRONG_SUSPECTS),
                                 WRONG_DEFAULT=list(ov.get("WRONG_DEFAULT") or WRONG_DEFAULT),
                                 ENDINGS={**ENDINGS, **ov.get("ENDINGS", {})})
