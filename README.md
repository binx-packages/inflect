# inflect

Words, for [BinX](https://binx-lang.org): plurals and singulars, `snake_case` and its cousins, a type's table and address, slugs, plain ASCII. If you know Laravel's `Str`, you know this package.

```binx
import inflect

fn main() {
  print(inflect.plural("category"))          // categories
  print(inflect.count("latte", 3))           // 3 lattes
  print(inflect.singular("people"))          // person
  print(inflect.snake("OrderLine"))          // order_line
  print(inflect.table("OrderLine"))          // order_lines
  print(inflect.slug("Café de Montréal"))    // cafe-de-montreal
  print(inflect.ordinal(3))                  // 3rd
}
```

- **English and French**, and a way to add your own language. English is the default.
- **A type and its table are the inverse of each other**: `OrderLine` gives `order_lines`, which gives `OrderLine` back. Tested on 4,699 nouns, alone and in longer names; the 24 that don't come back are [listed](#limits).
- **More than A to Z**: `Éric`, `straße`, `İstanbul`, `ΟΔΟΣ` in the cases; 2,793 spellings to ASCII, Chinese, Japanese and Korean among them.
- **Straight-line time**: hostile text can't make a function slow. It asks for no permission.

## Installing

```sh
binx add github.com/binx-packages/inflect
```

## Contents

- [One and many](#one-and-many)
- [Numbers](#numbers)
- [Names, written another way](#names-written-another-way)
- [Names for a framework](#names-for-a-framework)
- [Your own words and settings](#your-own-words-and-settings)
- [French](#french)
- [A language of your own](#a-language-of-your-own)
- [Slugs](#slugs)
- [ASCII](#ascii)
- [Titles and text](#titles-and-text)
- [Compared with Go, Rust and Laravel](#compared-with-go-rust-and-laravel)
- [Choices](#choices)
- [Speed](#speed)
- [Limits](#limits)
- [The word lists, and updating them](#the-word-lists-and-updating-them)
- [Tests](#tests)

## One and many

```binx
inflect.plural("person")                  // people
inflect.plural("status")                  // statuses
inflect.plural("sheep")                   // sheep
inflect.plural("matrix")                  // matrices
inflect.plural("people")                  // people
inflect.singular("analyses")              // analysis
inflect.singular("wolves")                // wolf
inflect.is_plural("people")               // true
inflect.is_singular("people")             // false
inflect.plural_for("coffee", 1)           // coffee
inflect.plural_for("coffee", 2)           // coffees
inflect.count("latte", 3)                 // 3 lattes
```

A plural stays as it is, so you can call `plural` without knowing what you have. `plural_for(word, n)` is the word for that many, and `count(word, n)` adds the number. (BinX functions can't have an optional parameter, so `plural(word, n)` needed a name of its own.)

Capitals stay, and only the word that counts changes:

```binx
inflect.plural("PERSON")                  // PEOPLE
inflect.plural("Person")                  // People
inflect.plural("ID")                      // IDs
inflect.singular("URLs")                  // URL
inflect.plural("mother-in-law")           // mothers-in-law
inflect.plural("point of sale")           // points of sale
inflect.plural("PointOfSale")             // PointsOfSale
inflect.plural("attorney general")        // attorneys general
inflect.plural("passer-by")               // passers-by
inflect.plural("end of day report")       // end of day reports
```

## Numbers

```binx
inflect.ordinal(1)                        // 1st
inflect.ordinal(12)                       // 12th
inflect.ordinal(102)                      // 102nd
inflect.from_ordinal("3rd") ?? 0          // 3
inflect.from_ordinal("3th") ?? 0          // 0
inflect.english().thousands(",").count("order", 12500)    // 12,500 orders
```

`from_ordinal` gives an `Int?`: none when the text isn't an ordinal.

## Names, written another way

| Function | `OrderLine` becomes | |
|---|---|---|
| `snake` | `order_line` | |
| `kebab` | `order-line` | |
| `camel` | `orderLine` | |
| `pascal` | `OrderLine` | Laravel's `studly` |
| `constant` | `ORDER_LINE` | |
| `train` | `Order-Line` | HTTP headers |
| `cobol` | `ORDER-LINE` | |
| `dot` | `order.line` | |
| `path` | `order/line` | |
| `flat` | `orderline` | |
| `headline` | `Order Line` | |
| `sentence` | `Order line` | |
| `words` | `["Order", "Line"]` | a list |

Each one reads any of the others. Where a word starts:

```binx
inflect.snake("XMLHttpRequest")           // xml_http_request
inflect.snake("order2line")               // order2line
inflect.snake("Order2Line")               // order2_line
inflect.snake("IPv4Address")              // ipv4_address
inflect.snake("userIDs")                  // user_ids
inflect.snake("ÉricTremblay")             // éric_tremblay
inflect.snake("İstanbul")                 // istanbul
inflect.constant("straße")                // STRASSE
inflect.snake("don't stop")               // dont_stop
inflect.headline("don't_stop")            // Don't Stop
```

- A capital after a small letter starts a word, and so does the last of several capitals when a small letter follows it.
- Digits go with the letters before them. `digits_apart()` makes them words of their own.
- The `s` of `URLs` and the `v` of `IPv4` stay with their capitals.

Any other case is a value: what goes between the words, the letters of the first word, the letters of the others (`Lower`, `Upper`, `Capital`, or `AsIs` to leave them).

```binx
inflect.english().convert("orderLine", inflect.Case("_", inflect.Capital, inflect.Capital))    // Order_Line
inflect.english().convert("orderLine", inflect.Case(" ", inflect.Upper, inflect.Upper))        // ORDER LINE
```

To know whether a name is already in a case, compare: `inflect.snake(name) == name`.

## Names for a framework

```binx
inflect.table("OrderLine")                // order_lines
inflect.table("shop.orders.OrderLine")    // order_lines
inflect.address("OrderLine")              // order-lines
inflect.type_name("order_lines")          // OrderLine
inflect.type_name("order-lines")          // OrderLine
inflect.foreign_key("OrderLine")          // order_line_id
inflect.foreign_type("order_line_id")     // OrderLine
inflect.pivot("Product", "Order")         // order_product
inflect.base("shop.orders.OrderLine")     // OrderLine
inflect.module("shop.orders.OrderLine")   // shop.orders
```

`type_name(table(T))` is `T` for a type written the usual way. `XMLFeed` comes back as `XmlFeed`, because `xml_feeds` doesn't say which letters were capitals: name the acronym (`acronyms(["XML"])`) and it comes back as `XMLFeed`.

## Your own words and settings

The functions above use the usual settings. Anything else starts with `inflect.english()`, `inflect.french()` or `inflect.language()`: a value with the same functions, and settings to chain. Make it once and keep it.

```binx
let names = inflect.english()
  .word("octopus", "octopodes")
  .same("merch")
  .acronyms(["ID", "API", "OAuth"])

names.plural("octopus")                   // octopodes
names.plural("merch")                     // merch
names.pascal("api_key_id")                // APIKeyID
names.table("OAuthToken")                 // oauth_tokens
names.type_name("oauth_tokens")           // OAuthToken
```

| Setting | What it does |
|---|---|
| `word(one, many)` | A word and its plural, or a whole phrase |
| `with_words({"one": "many"})` | Many of them |
| `same(word)` | A word that doesn't change |
| `ending(one, many)` | A rule: `ending("us", "i")`. The longest ending wins, then the last one added |
| `plurals_by(f)`, `singulars_by(f)` | A rule as a function, `fn(String) -> String?`: `none` leaves the word to the other rules |
| `every_word()` | In a language of your own, every word of a phrase takes the plural |
| `acronyms(list)` | Words with their own spelling, read and written |
| `digits_apart()` | `order2line` is `order_2_line` |
| `separators("_")` | Only these characters separate words: `2026-06-24_report` is two words |
| `keep(".")` | These characters are part of words: `release-v1.2` |
| `ignore_capitals()` | A capital doesn't start a word |
| `key_name("uuid")` | `foreign_key("Order")` is `order_uuid` |
| `thousands(",")` | What `count` puts between thousands |
| `singular_when(f)` | Which numbers take the singular, `fn(Int) -> Bool` |
| `ordinals_by(f)` | How to write an ordinal, `fn(Int) -> String` |
| `feminine()` | Feminine ordinals: `1re` |
| `minor_words(list)` | The words `apa` writes small |

## French

```binx
let fr = inflect.french()

fr.plural("journal")                      // journaux
fr.plural("bijou")                        // bijoux
fr.plural("festival")                     // festivals
fr.plural("prix")                         // prix
fr.singular("yeux")                       // œil
fr.plural("carte bancaire")               // cartes bancaires
fr.plural("numéro de commande")           // numéros de commande
fr.plural("arc-en-ciel")                  // arcs-en-ciel
fr.plural("grand-mère")                   // grands-mères
fr.count("café", 0)                       // 0 café
fr.ordinal(1)                             // 1er
fr.feminine().ordinal(1)                  // 1re
fr.ordinal(2)                             // 2e
fr.from_ordinal("3ème") ?? 0              // 3
fr.table("LigneDeCommande")               // lignes_de_commande
```

In a French phrase every word takes the plural, up to the first small word (`de`, `à`, `en`...). Zero takes the singular.

## A language of your own

A language is a value with its rules. The start of a Spanish one:

```binx
let es = inflect.language()
  .ending("", "es")
  .ending("a", "as")
  .ending("e", "es")
  .ending("o", "os")
  .ending("z", "ces")
  .ending("ión", "iones")
  .same("lunes")
  .every_word()
  .ordinals_by(fn(n) => "{n}.º")

es.plural("casa")                         // casas
es.plural("luz")                          // luces
es.singular("camiones")                   // camión
es.plural("tarjeta roja")                 // tarjetas rojas
es.ordinal(3)                             // 3.º
```

Until you add a rule, no word changes.

## Slugs

```binx
inflect.slug("L'été à Québec: où manger?")          // l-ete-a-quebec-ou-manger
inflect.slug("Opening hours & directions")          // opening-hours-and-directions
inflect.slug("Don't stop")                          // dont-stop
inflect.is_slug("cafe-de-montreal")                 // true
inflect.slugs().language("de").make("Über uns")     // ueber-uns
inflect.slugs().language("fr").make("Thé & café")   // the-et-cafe
inflect.slugs().max(12).make("Café de Montréal")    // cafe-de
inflect.slugs().replace("C++", "cpp").make("C++ à Montréal")    // cpp-a-montreal
inflect.slugs().unicode().make("Café de 北京")       // café-de-北京
```

| Setting | What it does |
|---|---|
| `separator("_")` | What goes between words. `-` by default |
| `language("de")` | How letters, `&` and `@` are spelled. Takes `de`, `de-AT` or `deu` |
| `max(60)` | At most this many characters, without cutting a word. No limit by default. A first word that is too long by itself is cut |
| `cut_words()` | `max` may cut a word |
| `keep_case()` | Capitals stay |
| `unicode()` | Letters of every alphabet stay |
| `keep("._")` | These characters stay |
| `replace(from, to)` | Your own spelling, before anything else. What one replacement writes isn't read by another |
| `keep_repeats()` | Several separators in a row stay |
| `keep_ends()` | Separators at both ends stay |
| `reserved(["new"])` | Slugs that `unique` never gives |
| `fallback("item")` | The slug of a text without a letter. `""` by default |
| `tries(100)` | How many times `unique` may ask |

### A slug nobody has

```binx
let slug = inflect.unique_slug("Café Olimpico", fn(s) => pages.has(s))     // cafe-olimpico-2
```

You give a function that says whether a slug is taken, usually a query. It may fail: `unique_slug` then fails the same way. It asks for `-2`, `-3` and so on up to `-10`, then takes bigger steps and comes back: a slug used a million times takes about 45 questions, not a million. It gives a free slug, not always the lowest free number. After `tries` questions it fails with `Conflict`, and a text without a letter (and no `fallback`) fails with `Invalid`.

`slugs().unique_among(text, list)` does it with a list, and gives the first free number.

Two requests can still ask at the same time. Keep a unique index on the column.

## ASCII

```binx
inflect.ascii("Œuvre à Montréal")         // Oeuvre a Montreal
inflect.ascii("Москва")                   // Moskva
inflect.ascii("北京")                      // bei jing
inflect.ascii("서울")                      // seoul
inflect.ascii_with("Müller", "de", "")    // Mueller
inflect.ascii_with("Київ", "uk", "")      // Kyiv
inflect.ascii_with("5 ☕", "en", "?")      // 5 ?
```

The third parameter of `ascii_with` takes the place of a character without a spelling. These languages spell some letters their own way: `bg`, `da`, `de`, `el`, `hr`, `mk`, `nb` (also `nn`, `no`), `sr`, `uk`. In slugs, 31 languages have their own word for `&`.

## Titles and text

```binx
inflect.title("the best bagels, it's here")          // The Best Bagels, It's Here
inflect.apa("a walk in the old port")                // A Walk in the Old Port
inflect.upper_first("été")                           // Été
inflect.lower_first("Été")                           // été
inflect.upper_words("vieux PORT")                    // Vieux PORT
inflect.initials("Café de Montréal")                 // CDM
inflect.word_count("A latte and a croissant")        // 5
inflect.first_words("A latte and a croissant", 2, "...")    // A latte...
inflect.limit("A latte in Montréal", 10, "...")      // A latte in...
inflect.wrap("A latte and a croissant", 10).replace("\n", " / ")    // A latte / and a / croissant
```

`limit` counts characters and doesn't cut a word. `apa` follows the American Psychological Association: small words stay small, except first, last and after a colon.

## Compared with Go, Rust and Laravel

| | inflect | Go | Rust | Laravel |
|---|---|---|---|---|
| Plural, singular | ✓ | jinzhu/inflection, go-pluralize | Inflector | `plural`, `singular` |
| For a number, with the number | ✓ | go-pluralize | – | `plural($w, $n, prependCount: true)` |
| French | ✓ | – | – | with a setting (Doctrine) |
| Your own words, unchanged words, rules | ✓ | ✓ | – | ✓ |
| A compound's right word (`mothers-in-law`) | ✓ | – | – | – |
| Is it a plural, a singular | ✓ | go-pluralize | – | – |
| Cases | 12, and your own | strcase | heck 8, convert_case, Inflector | 6 |
| Acronyms, digits, separators | ✓ | acronyms | convert_case | – |
| Accents in the cases | ✓ | – | heck, convert_case | ✓ |
| Table, type, foreign key | ✓ | – | Inflector | in Eloquent |
| Ordinals, both ways | ✓ | – | Inflector | `Number::ordinal`, one way |
| Slugs: language, maximum, replacements | ✓ | gosimple/slug | slug (no settings) | language, replacements |
| Unique slugs | ✓ | – | – | – |
| Other alphabets to ASCII ([not all](#limits)) | ✓ | unidecode | deunicode | `ascii`, `transliterate` |

### How many words are right

The same nouns given to each package. The answer is right when the word list (AGID, see [NOTICE](NOTICE)) has it.

| | inflect | go-pluralize 0.2.1 | jinzhu 1.0 | Inflector 0.11 | Laravel 13 |
|---|---|---|---|---|---|
| Plural of 4,699 common nouns | **99.5%** | 95.9% | 94.0% | 91.7% | 95.7% |
| Singular of them | **99.4%** | 95.3% | 93.4% | 88.0% | 95.3% |
| Plural of 13,692 rarer nouns | **97.2%** | 96.4% | 92.7% | 94.8% | 95.4% |
| Singular of them | **96.8%** | 94.3% | 94.0% | 92.0% | 94.8% |

Read these numbers with care: inflect's list was corrected with the help of the same word lists, so the first two lines flatter it. The common nouns hold every irregular one and a third of the regular ones; a list of ordinary words would bring all five closer to 100%.

In French, on 16,606 nouns of the Lexique dictionary (not in this repository, its license doesn't allow it), 98.9% of the plurals and 98.4% of the singulars are right.

The eight cases that heck also has gave the same answer as heck on 3,664 random names; 1,500 of them are in the tests.

## Choices

Where the libraries disagree, or where dictionaries give two answers:

- **`focus` is `focuses`, `cactus` is `cacti`, `index` is `indices`.** One usual plural is written, and `singular` understands the others (`indexes`).
- **`virus` is `viruses`.** Four of the packages above say `viri`, which isn't a word.
- **`lens`, `bias`, `waltz`, `mango`**: `lenses`, `biases`, `waltzes`, `mangoes`. Others say `lens`, `bias`, `waltzs`, `mangos`.
- **`person` is `people`**, also in `salespeople`.
- **`data`, `media` and `metadata` stay the same both ways**, so a type `Media` has the table `media` and comes back. The plural of `medium` is `media`, and it doesn't come back.
- **`staff`, `research`, `weather` and `progress` don't change.**
- **Two words with one plural**: `bases` gives `base`, `axes` gives `axis`, `taxes` gives `tax`, `leaves` gives `leaf`.
- **`order2line` is one word**, as in heck and Laravel. strcase and convert_case write `order_2_line`; `digits_apart()` does too.
- **`userIDs` is `user_ids`.** heck writes `user_i_ds`.
- **`CUSTOMER_NAME` is `customer_name`.** Laravel's `snake` writes `c_u_s_t_o_m_e_r__n_a_m_e`.
- **An apostrophe separates in `l'été`** (`l-ete`) and not in `don't` (`dont`). gosimple/slug and Laravel write `lete`.
- **French compounds follow the 1990 spelling**: `des garde-boues`, `des abat-jours`.

## Speed

One pass over a small list of words, on an Apple M1. Each number is the time for the whole list.

| Benchmark | inflect | inflect `--unchecked` | Go | Rust |
|---|---|---|---|---|
| Plural of 16 words | **1.30 µs** | 1.21 µs | 79.2 µs (jinzhu), 129 µs (go-pluralize) | 11.2 µs (Inflector) |
| Singular of 16 words | **1.46 µs** | 1.34 µs | 113 µs (jinzhu), 242 µs (go-pluralize) | 14.7 µs (Inflector) |
| Table of 8 types | **1.94 µs** | 1.88 µs | 135 µs (strcase and jinzhu) | 8.16 µs (Inflector) |
| `snake` of 8 names | 0.71 µs | 0.72 µs | 0.87 µs (strcase) | 1.76 µs (heck), 4.86 µs (convert_case), **0.51 µs** (Inflector) |
| `pascal` of 8 names | 0.72 µs | 0.72 µs | 0.56 µs (strcase) | 1.94 µs (heck), 5.52 µs (convert_case), **0.43 µs** (Inflector) |
| Slug of 4 titles | 0.96 µs | 0.88 µs | 8.73 µs (gosimple/slug) | **0.28 µs** (slug) |
| The same, with settings (`fr`, 60 characters) | 3.62 µs | 3.44 µs | – | – |
| ASCII of 4 titles | 0.59 µs | 0.52 µs | 0.82 µs (unidecode) | **0.22 µs** (deunicode) |

"inflect" is the default build. `--unchecked` turns off the overflow and index checks of the whole build, which changes little here.

The plurals are far ahead because the irregular words are in a hash table and the rules look at the last letters; the others try one regular expression after another. The slugs, the ASCII and `pascal` are lost to Rust: 3.5, 2.7 and 1.7 times slower. strcase is also faster at `pascal`, and both strcase and Inflector break words with accents, which `snake` and `pascal` don't. A name with an accent, or a setting on names or slugs, takes the longer way through the code: 0.65 µs for `ÉricLine` against 0.07 µs for `OrderLine`, and the slugs of the table's seventh line.

How it was measured: `binx bench`, `go test -bench .` in `bench/go`, `cargo run --release` in `bench/rust`, three rounds taking turns, the best of each. **The computer was busy with other work** (load average 8 to 18): the best numbers of an earlier series agreed within 5%, but measure again on a quiet one before you rely on small differences. BinX's numbers include making the list of words (about 0.04 µs each time), which Go and Rust have as constants.


## Limits

- **24 of the 4,699 nouns don't come back from their table.** Some share a plural with another word, or are hardly nouns: `ax`, `basis`, `by`, `dis`, `his`, `sis`, `us`, `taxis`, `aery`, `blintz`, `pickax`, `doggy`, `hanky`, `hippy`. The plural of the others is a word of its own, and keeps its `s`: `acoustic`, `crossroad`, `good`, `mean`, `phonetic`, `saving`, `short`, `shucks`, `datum`, `medium`. For a type with one of these names, add `.word("Saving", "savings")`.
- **A rare word may be wrong.** No list has them all. Unknown words follow the rules of the language; `word` corrects one.
- **French compounds without a line of their own** go by their first part (`ouvre-`, `demi-`, `porte-`), so rare ones can come out wrong. Some words have a plural that depends on their sense (`ciel`, `œil`); the usual one is given.
- **French rules know nouns, not sentences**: no adjectives' feminine forms, no verbs.
- **Your own rules are endings and functions, not regular expressions**, which jinzhu/inflection and go-pluralize take. A function can use the `regex` package.
- **Settings are values, never global.** Laravel, strcase and jinzhu/inflection change their rules for the whole program; here you pass the value.
- **Turkish `I` and `ı`** follow the English rule in the cases (`I` gives `i`). The `text` package has the Turkish one.
- **Chinese characters are read in Mandarin**, Japanese ones too: `東京` is `dong jing`. Hebrew and Arabic are written without the vowels they don't write. Canadian syllabics are read as in Cree. Emoji have no spelling (deunicode names them). Lao, Khmer, Tibetan and Sinhala have none either: use `slugs().unicode()`.
- **A slug can't end with the time**, as gosimple/slug's `AppendTimestamp` does: `unique` does that work.
- **No random or toggled cases** (convert_case has them), and no tests like `is_snake` (compare with the case).
- **The parts of `Str` that aren't about words** (`contains`, `replace`, `uuid`, `random`, `mask`...) are BinX's own `String` methods, or other packages.

## The word lists, and updating them

`languages/words/en.txt`, `languages/words/fr.txt` and `languages/words/acronyms.txt` were written for this package. `tools/words.py` leaves out the words the rules get right, and writes the others as hash tables in strings (`languages/words/tables.bx`), so a program starts with nothing to build. `tools/unicode.py` makes the letters and their spelling (`letters/unicode.bx`) from Unicode 18.0.0.

```sh
python3 -I tools/words.py > languages/words/tables.bx

tools/download.sh                                  # Unicode's files into tools/data, not committed
python3 -I tools/unicode.py > letters/unicode.bx

binx fmt .
./test.sh
```

## Tests

```sh
./test.sh
```

59 tests, every line of the three files run. It runs `binx test --coverage --min 100`.

| File | What it checks |
|---|---|
| `words_test.bx` | Every line of the word lists, and 4,699 nouns from AGID and SCOWL |
| `inflect_test.bx` | Phrases, capitals, numbers, French, your own words; that a type and its table are the inverse of each other, on four names for each of the 4,699 nouns |
| `case_test.bx` | 1,500 random names in eight cases, against heck; the settings |
| `slug_test.bx` | Slugs against gosimple/slug, unique slugs, 31 languages, ASCII |
| `same_test.bx` | The usual names take a short way through the code, the others a long one: both answer the same on 9,000 random texts |
| `hostile_test.bx` | 21 shapes of slow text, 200,000 pieces long, through 23 functions |

`examples/montreal.bx` is a program that uses most of it.

## License

Apache-2.0: see [LICENSE](LICENSE). The nouns in `tests/data/` come from AGID and SCOWL, by Kevin Atkinson, and the letters from Unicode: see [NOTICE](NOTICE).
