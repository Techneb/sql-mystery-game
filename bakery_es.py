# The bakery's words in Spanish (bakery.values('es')): {English value: Spanish value}. Same rows, ids and numbers;
# people's names, emails, dates and times stay. UTF-8, NFC. No name starts with an accented capital, because SQLite's
# lower(), upper() and ORDER BY handle only ASCII letters (so "Eclair", not "Éclair").
# Neutral Spanish (owner, 2026-12-06): words read across Latin America and Spain, so Croissant, Hojaldre, Eclair,
# Empanada, pastel and repostería, not Spain's cruasán, napolitana, relámpago, empanadilla, bizcocho and bollería.
#
# A literal compared with = takes its value from VALUES as is ('cake' -> 'pastel', 'Hillcrest' -> 'Las Lomas',
# 'Hot cross bun' -> 'Bollo de Pascua'). The examples below need a new pattern, because Spanish puts the noun first
# ("Croissant de almendra"), so the English tricks on "croissant", "C..." and "tart" do not carry over. Each suggested
# pattern returns the same number of rows as the English example (checked on this table with case-sensitive LIKE).
#
# Numbers count the <pre><code> blocks of the page from the top, the bakery script left out.
#
#   like.html, blocks 1 (ILIKE '%croissant%', 2 rows) and 3 (LIKE '%croissant%', 1 row):
#       ILIKE '%tarta de%' -> Tarta de limón, Porción de tarta de queso (2 rows);
#       LIKE '%tarta de%'  -> Porción de tarta de queso only (1 row): the capital T of "Tarta de limón" is missed.
#       The prose (the word at the start of one name and inside the other, one with a capital) then holds as written.
#       '%tarta%' alone would also catch "Tartaleta de frambuesa", so keep the " de".
#   like.html, intro line ('Choc%', '%loaf', '%croissant%'): 'Pan%' (starts with Pan), '%chocolate' (ends with
#       chocolate), '%tarta de%' (contains it anywhere).
#   like.html, the task and blocks 2 and 5 (LIKE 'C%', "starts with a capital C", 6 rows): LIKE 'P%' (6 rows: the
#       three Pan de ..., Panecillos de semillas, the two Porción de ...). The wrong block 4 (GLOB 'C*'): GLOB 'P*'.
#   like.html, block 8 (ILIKE '%choc%' OR ILIKE '%tart%', 4 rows): ILIKE '%choc%' OR ILIKE '%porción%' (4 rows:
#       Hojaldre de chocolate, Eclair de chocolate, the two Porción de ...). '%tart%' would make 5 rows.
#       The sentence on '%choc%' names "Eclair de chocolate" and "Hojaldre de chocolate".
#   like.html, Common mistakes (prose): name = '%tart%' -> name = '%tarta%'; 'croissant%' missing "Almond croissant"
#       -> 'tarta%' missing "Porción de tarta de queso" (lower case, so only the missing % is at fault).
#   exercises.html, block 6 (ILIKE '%croissant%', 2 rows): ILIKE '%croissant%' (2 rows, the same two products).
#   postgresql-vs-sqlite.html, blocks 2 (LIKE '%Croissant%', 1 row) and 3 (ILIKE '%croissant%', 2 rows):
#       LIKE '%Tarta de%' -> Tarta de limón only (1 row); ILIKE '%tarta de%' (2 rows).
#   Wrong examples with a value in double quotes (select-where.html block 8 "bread", postgresql-vs-sqlite.html
#       block 10 "cake"): "pan", "pastel".
#   Same row count, other order or cell text (re-paste only): group-by-having.html blocks 5 and 16 (ORDER BY category
#       now reads pan, pastel, repostería, as in English; MIN(name) and string_agg follow the Spanish names), case-when.html block 6
#       (the same CASE as English: 'repostería' 1, 'pan' 2), every ORDER BY name, set-operations.html block 2.
VALUES = {
    # product.name
    'Almond croissant': 'Croissant de almendra',
    'Apple turnover': 'Empanada de manzana',
    'Baguette': 'Baguette',
    'Brioche': 'Brioche',
    'Carrot cake slice': 'Porción de pastel de zanahoria',
    'Cheesecake slice': 'Porción de tarta de queso',
    'Chocolate eclair': 'Eclair de chocolate',
    'Cinnamon roll': 'Rollo de canela',
    'Coffee eclair': 'Eclair de café',
    'Croissant': 'Croissant',
    'Focaccia': 'Focaccia',
    'Hot cross bun': 'Bollo de Pascua',
    'Lemon tart': 'Tarta de limón',
    'Pain au chocolat': 'Hojaldre de chocolate',
    'Pistachio financier': 'Financier de pistacho',
    'Raspberry tart': 'Tartaleta de frambuesa',
    'Rye loaf': 'Pan de centeno',
    'Seeded rolls': 'Panecillos de semillas',
    'Sourdough loaf': 'Pan de masa madre',
    'Walnut bread': 'Pan de nueces',
    # product.category
    'bread': 'pan',
    'cake': 'pastel',
    'pastry': 'repostería',
    # staff.role (the owner is Margaret Hale, the head baker Tom Becker)
    'owner': 'dueña',
    'head baker': 'maestro panadero',
    'baker': 'panadero',
    'counter': 'mostrador',
    # customer.town (invented)
    'Hillcrest': 'Las Lomas',
    'Old Town': 'Casco Viejo',
    'Riverside': 'La Ribera',
    # refund.reason
    'dropped': 'se cayó',
    'overcharged': 'cobro de más',
    'stale': 'producto pasado',
    'wrong item': 'producto equivocado',
}
