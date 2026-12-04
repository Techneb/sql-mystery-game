"""The bakery's French words (bakery.values('fr')): VALUES {english value: French value}. Same rows, ids and numbers.

People's names and emails stay. UTF-8, NFC, straight quotes; no apostrophe in a value (bakery.value refuses one).

Choices that keep the examples working:
- Categories sort like the English ones (bread < cake < pastry, pain < pâtisserie < viennoiserie), and so do the towns
  (Hillcrest < Old Town < Riverside, Hauteville < Le Vieux Bourg < Rivebelle): every grouped result keeps its row order.
- No product starts with an accented capital. SQLite sorts 'É' after 'Z', so the two eclairs are religieuses, which
  keeps ORDER BY name readable.
- Six products start with P, as six English ones start with C.
- Brioche (11) and Petite brioche de Pâques (20, the Hot cross bun, launched before Easter) are the pair with the
  same word capitalised in one name and in lower case in the other. English has Croissant and Almond croissant;
  French puts the noun first in both, so that pair cannot show the case of LIKE.
- Slices lose "slice" (Gâteau aux carottes, Flan pâtissier): "Part de ..." would add two names in P.

Examples whose pattern or text needs adapting on the French pages (every other example keeps its SQL, with each
quoted value replaced through VALUES, and returns the same rows as the English one):

  page                        example (English)                       French
  like.html #2, #5            name LIKE 'C%' (6 rows)                 name LIKE 'P%' (6 rows, other products:
                                                                      ids 2, 3, 5, 10, 16, 20)
  like.html #4 (wrong)        name GLOB 'C*'                          name GLOB 'P*' (refused the same way)
  like.html #1                name ILIKE '%croissant%' (ids 4, 6)     works as it is (same 2 rows); to pair it with
                                                                      #3, use ILIKE '%brioche%' (ids 11, 20: 2 rows,
                                                                      prices 2.10 and 1.50)
  like.html #3                name LIKE '%croissant%' (1 row, id 6)   name LIKE '%brioche%' (1 row, id 20, 1.50);
                                                                      '%croissant%' returns no row in French
  postgresql-vs-sqlite #2     name LIKE '%Croissant%' (1 row, id 4)   name LIKE '%Brioche%' (1 row, id 11);
                                                                      '%Croissant%' returns 2 rows in French
  postgresql-vs-sqlite #3     name ILIKE '%croissant%' (ids 4, 6)     name ILIKE '%brioche%' (ids 11, 20), to go
                                                                      with #2
  exercises.html #6           name ILIKE '%croissant%' (ids 4, 6)     unchanged: same 2 rows
  like.html #8                '%choc%' OR '%tart%' (ids 5, 7, 8, 17)  unchanged: same 4 rows
  subqueries.html #3          p.name = 'Hot cross bun'                p.name = 'Petite brioche de Pâques'
  group-by-having.html #5     MIN(name) AS first_alphabetically       unchanged SQL; the names shown differ
  group-by-having.html #16    string_agg(name, ', ' ORDER BY name)    unchanged SQL; the lists read in French order
  ctes.html #2,               ORDER BY name on products               unchanged SQL; the same rows in French
  exercises.html #11                                                  alphabetical order (re-paste)
  select-where.html #8,       category = "bread", category = "cake"   category = "pain", category = "pâtisserie"
  postgresql-vs-sqlite #10    (wrong: double quotes)                  (refused the same way)

Checked on 2026-12-04 by running the 167 examples of site/learn/*.html on both bakeries: with the patterns above, every
example returns the same number of rows, and the same numbers in the same order except the two ORDER BY name
examples and the brioche pair.

Labels written inside the queries ('small', 'dear', 'early', 'yes', 'referred by Alice'...) are not database
values: the page translators translate them in the SQL and the result is re-pasted.
"""

VALUES = {
    # product.name
    'Baguette': 'Baguette',
    'Sourdough loaf': 'Pain au levain',
    'Rye loaf': 'Pain de seigle',
    'Croissant': 'Croissant',
    'Pain au chocolat': 'Pain au chocolat',
    'Almond croissant': 'Croissant aux amandes',
    'Lemon tart': 'Tarte au citron',
    'Chocolate eclair': 'Religieuse au chocolat',
    'Carrot cake slice': 'Gâteau aux carottes',
    'Seeded rolls': 'Petits pains aux graines',
    'Brioche': 'Brioche',
    'Focaccia': 'Fougasse',
    'Cinnamon roll': 'Roulé à la cannelle',
    'Apple turnover': 'Chausson aux pommes',
    'Cheesecake slice': 'Flan pâtissier',
    'Walnut bread': 'Pain aux noix',
    'Raspberry tart': 'Tarte aux framboises',
    'Coffee eclair': 'Religieuse au café',
    'Pistachio financier': 'Financier à la pistache',
    'Hot cross bun': 'Petite brioche de Pâques',
    # product.category
    'bread': 'pain',
    'pastry': 'viennoiserie',
    'cake': 'pâtisserie',
    # customer.town
    'Riverside': 'Rivebelle',
    'Hillcrest': 'Hauteville',
    'Old Town': 'Le Vieux Bourg',
    # staff.role
    'owner': 'patronne',
    'head baker': 'chef boulanger',
    'counter': 'comptoir',
    'baker': 'boulanger',
    # refund.reason
    'stale': 'rassis',
    'wrong item': 'mauvais article',
    'dropped': 'tombé',
    'overcharged': 'erreur de prix',
}
