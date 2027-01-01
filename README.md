# inflect

Words, for [BinX](https://binx-lang.org): plurals and singulars, `snake_case` and its cousins, a type's table and address, slugs, plain ASCII.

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

  print(inflect.language("fr").plural("journal"))        // journaux
  print(inflect.french().plural("journal"))              // journaux: the same
  print(inflect.language("pt-BR").plural("pão"))         // pães
  print(inflect.brazilian_portuguese().plural("pão"))    // pães: the same
}
```

- **16 languages**: `language("pt-BR")`, a code that the editor completes and the compiler checks, or a function by its name, `brazilian_portuguese()`. `locale(code)` takes a code that arrives while the program runs. English is the default, and a command starts a new language.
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
- [Languages](#languages): [French](#french), [Spanish](#spanish), [Portuguese](#portuguese) and [the others](#italian)
- [A language of your own](#a-language-of-your-own)
- [Slugs](#slugs)
- [ASCII](#ascii)
- [Titles and text](#titles-and-text)
- [Compared with other libraries](#compared-with-other-libraries)
- [Choices](#choices)
- [Speed](#speed)
- [Limits](#limits)
- [A new language in the package](#a-new-language-in-the-package)
- [The folders](#the-folders)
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

The functions above use the usual settings. Anything else starts with `inflect.english()`, `inflect.language("fr-CA")` or `inflect.canadian_french()`: a value with the same functions, and settings to chain. Make it once and keep it.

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
| `with_forms(forms)` | A word and what it is after each number: [more forms than two](#more-forms-than-two) |
| `feminine()` | Feminine ordinals: `1re` |
| `minor_words(list)` | The words `apa` writes small |

## Languages

```binx
inflect.language("fr").plural("journal")           // journaux
inflect.french().plural("journal")                 // journaux
inflect.language("pt-BR").plural("animal")         // animais
inflect.brazilian_portuguese().plural("animal")    // animais
inflect.locale("pt-BR")?.plural("animal")          // animais
```

- **`language("fr")`** when you write the program. The editor completes the code, and a wrong one is an error before the program runs.
- **`french()`, `canadian_french()`, `brazilian_portuguese()`** and the like are the same thing by name: one for each language with plurals, and for the regions in bold below.
- **`locale(code)`** when the code arrives while the program runs, from a browser or a setting. `fr-CA`, `fr_CA`, `fr-ca` and `fra-CA` are the same, and a region without changes of its own speaks its language: `fr-SN` gives `fr`. A language that isn't there is an error.

The codes are the cases of an enum, `inflect.Locale`: `"pt-BR"` and `inflect.PtBR` are the same value. The name is for where no function asks for a language, such as a variable or a list.

| Codes | What they are |
|---|---|
| `en`, `en-US`, `en-CA`, `en-GB`, `en-AU` | English |
| `es`, `es-ES`, `es-MX`, `es-AR`, `es-CO`, `es-419` | Spanish |
| `fr`, `fr-FR`, `fr-BE`, `fr-CH` | French |
| **`fr-CA`** | French in Canada, `canadian_french()`: `@` in a slug is `arobas`, and `arobase` in `fr` |
| **`pt-BR`**, `pt` | Portuguese in Brazil, `brazilian_portuguese()`. `pt` and `portuguese()` are the short form |
| **`pt-PT`** | Portuguese in Portugal, `european_portuguese()`: zero takes the plural (`0 cafés`), an ordinal has a dot (`1.º`), and a few words have another plural (`hífenes`) |
| `it`, `it-IT`, `it-CH` | Italian |
| `de`, `de-DE`, `de-AT`, `de-CH` | German |
| `nl`, `nl-NL`, `nl-BE` | Dutch |
| `ca`, `ca-ES`, `ca-AD` | Catalan |
| `gl`, `gl-ES` | Galician |
| `nb`, `nb-NO` | Norwegian Bokmål. `locale` reads `no` and `nn` as it too |
| `ru`, `ru-RU`, `ru-BY`, `ru-KZ` | Russian |
| `uk`, `uk-UA` | Ukrainian |
| `pl`, `pl-PL` | Polish |
| `cs`, `cs-CZ` | Czech |
| `tr`, `tr-TR` | Turkish |
| `eo` | Esperanto |
| `bg` `da` `el` `et` `fi` `hr` `hu` `id` `kk` `lt` `lv` `mk` `ro` `sk` `sl` `sr` `sv` `vi` | Letters and signs, for [slugs](#slugs) and [ASCII](#ascii), and [which form a number asks for](#more-forms-than-two). Their plurals aren't here yet |
| `ar`, `cy`, `ga`, `he`, `hi`, `ja`, `zh` and 175 more | Only which form a number asks for |

A language without plurals leaves every word as it is, `has_words()` says which ones, and `locale` refuses them, so that you can choose another:

```binx
inflect.Sv.has_words()                  // false
inflect.language("sv").plural("bok")    // bok
inflect.Locale.from("fr_ca")?           // fr-CA
inflect.Locale.all().len()              // 249
```

`Locale` is an enum with a text, so it can be a field of your own types: it's written `pt-BR` in JSON, in a form and in a database.

Every word of a phrase takes the plural in French, Spanish, Portuguese, Italian, Catalan, Galician and Esperanto, up to the first small word (`de`, `à`, `con`...). In Russian, Ukrainian, Polish and Czech it's the first noun and the adjectives beside it: `новый заказ клиента` gives `новые заказы клиента`. A type's name has no accents in BinX, and neither has its table: `Cancion` gives `canciones`, which gives `Cancion` back.

### More forms than two

English has a word for one and a word for many. Russian has three, and the end of the number picks one: 21 кот, 22 кота, 25 котов. In Russian, Ukrainian, Polish and Czech, `count` knows them:

```binx
let ru = inflect.language("ru")

ru.count("кот", 21)             // 21 кот
ru.count("кот", 22)             // 22 кота
ru.count("кот", 25)             // 25 котов
ru.count("новый заказ", 5)      // 5 новых заказов
ru.plural_for("страница", 5)    // страниц
```

For a word that it doesn't know, or has wrong, `with_forms` gives them. For a whole sentence, or in any other language, you give the forms and the language picks:

```binx
let cats = inflect.Forms(one: "кот", few: "кота", many: "котов")
let ru = inflect.language("ru").with_forms(cats)

ru.count("кот", 3)              // 3 кота
ru.choose(1, cats)              // кот
ru.choose(3, cats)              // кота
ru.count_forms(25, cats)        // 25 котов
ru.choose_decimal(1.5, cats)    // кота
ru.form(25)                     // many
```

This is what `trans_choice` does in Laravel, with names in the place of `|`:

```binx
let orders = inflect.Forms(zero: "No orders yet", one: "One order", other: "Many orders")

inflect.choose(0, orders)                      // No orders yet
inflect.choose(1, orders)                      // One order
inflect.choose(3, orders)                      // Many orders
```

- **The names are those of Unicode CLDR**, which translators use too: `zero`, `one`, `two`, `few`, `many`, `other`. They say little by themselves: `few` is 2, 3, 4, 22, 23... in Russian, and 3 to 10 in Arabic. `binx run tools/language.bx try ru` shows the numbers of each.
- **Give the forms your language has.** When the one a number asks for is missing, the nearest one is used, never an empty text.
- **`zero` is for 0 in every language**, when you give it.
- **For the forms alone** there's `counting`. It has the numbers of every language and the words of none: `inflect.counting("ru").choose(3, cats)`.
- **For a place in a row** there's `choose_place` and `place_form`: `Forms(one: "st", two: "nd", few: "rd", other: "th")` in English.

The rules are those of CLDR 49.1, for its 226 language codes. The tests compare them with every example number that CLDR gives: 12,303 of them for counts, and 2,728 for places. CLDR also has rules for numbers written short (`2M`), which aren't here.

### French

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

Zero takes the singular.

### Spanish

```binx
let es = inflect.spanish()

es.plural("luz")                          // luces
es.plural("camión")                       // camiones
es.plural("joven")                        // jóvenes
es.plural("régimen")                      // regímenes
es.plural("carácter")                     // caracteres
es.plural("lunes")                        // lunes
es.plural("rubí")                         // rubíes
es.singular("clubs")                      // club
es.plural("tarjeta bancaria")             // tarjetas bancarias
es.plural("punto de venta")               // puntos de venta
es.plural("palabra clave")                // palabras clave
es.plural("ONG")                          // ONG
es.count("camión", 0)                     // 0 camiones
es.ordinal(1)                             // 1.º
es.feminine().ordinal(3)                  // 3.ª
es.from_ordinal("1er") ?? 0               // 1
es.table("LineaDePedido")                 // lineas_de_pedido
es.type_name("canciones")                 // Cancion
```

Abbreviations don't change. Where two plurals are right (`rubíes` and `rubís`, `clubes` and `clubs`), the first one is written and both are read.

### Portuguese

```binx
let pt = inflect.brazilian_portuguese()

pt.plural("pão")                          // pães
pt.plural("mão")                          // mãos
pt.plural("limão")                        // limões
pt.plural("fuzil")                        // fuzis
pt.plural("réptil")                       // répteis
pt.plural("lápis")                        // lápis
pt.plural("guarda-chuva")                 // guarda-chuvas
pt.plural("guarda-noturno")               // guardas-noturnos
pt.plural("pôr do sol")                   // pores do sol
pt.plural("palavra-chave")                // palavras-chave
pt.count("pão", 0)                        // 0 pão
pt.ordinal(1)                             // 1º
pt.feminine().ordinal(2)                  // 2ª
pt.table("ItemDePedido")                  // itens_de_pedido
pt.type_name("situacoes")                 // Situacao
pt.table("Pais")                          // paises
pt.plural("pais")                         // pais
```

`portuguese()` and `language("pt")` are the short form of the same language. The last two lines aren't a mistake: a type `Pais` can only be a country (`país`), and `pais` in a text is already the plural of `pai`. A word with three right plurals (`vilões`, `vilãos`) writes the most usual one and reads the others.

Portugal is `inflect.european_portuguese()`, or `language("pt-PT")`. The words it spells its own way (`bebé`, `ténis`, `sénior`) are known in both.

```binx
let portugal = inflect.european_portuguese()

portugal.count("café", 0)    // 0 cafés
portugal.ordinal(1)          // 1.º
portugal.plural("hífen")     // hífenes
```

### Italian

```binx
let it = inflect.italian()

it.plural("libro")                        // libri
it.plural("amica")                        // amiche
it.plural("amico")                        // amici
it.plural("arancia")                      // arance
it.plural("problema")                     // problemi
it.plural("uovo")                         // uova
it.plural("città")                        // città
it.singular("ordini")                     // ordine
it.plural("carta di credito")             // carte di credito
it.count("caffè", 3)                      // 3 caffè
it.ordinal(1)                             // 1º
it.table("Indirizzo")                     // indirizzi
```

`-i` is the plural of words in `-o`, `-e`, `-io` and some in `-a`, so `singular` needs to know the word. For one that isn't in the list it guesses from the end, and it's right nine times out of ten.

### German

```binx
let de = inflect.german()

de.plural("Haus")                         // Häuser
de.plural("Rechnung")                     // Rechnungen
de.plural("Schlüssel")                    // Schlüssel
de.plural("Lehrerin")                     // Lehrerinnen
de.plural("Museum")                       // Museen
de.singular("Bücher")                     // Buch
de.plural("Glas mit Wasser")              // Gläser mit Wasser
de.plural("PDF")                          // PDFs
de.ordinal(3)                             // 3.
de.table("Haus")                          // haeuser
de.type_name("haeuser")                   // Haus
```

A German plural can end in five ways, with or without an umlaut, and the word doesn't say which. Usual words are in the list. For a rare one inflect guesses from the end, and about one in six of those is wrong. Only the noun changes: `rotes Auto` gives `rotes Autos`, where German says `rote Autos`. The cases (`den Häusern`) are out.

### Dutch

```binx
let nl = inflect.dutch()

nl.plural("bestelling")                   // bestellingen
nl.plural("huis")                         // huizen
nl.plural("boom")                         // bomen
nl.plural("foto")                         // foto's
nl.plural("stad")                         // steden
nl.plural("museum")                       // musea
nl.singular("brieven")                    // brief
nl.plural("PDF")                          // PDF's
nl.ordinal(3)                             // 3e
nl.table("Sleutel")                       // sleutels
```

### Catalan

```binx
let ca = inflect.catalan()

ca.plural("casa")                         // cases
ca.plural("camió")                        // camions
ca.plural("amiga")                        // amigues
ca.plural("peix")                         // peixos
ca.plural("targeta de crèdit")            // targetes de crèdit
ca.singular("cançons")                    // cançó
ca.ordinal(1)                             // 1r
ca.ordinal(5)                             // 5è
ca.feminine().ordinal(1)                  // 1a
ca.table("Comanda")                       // comandes
```

### Galician

```binx
let gl = inflect.galician()

gl.plural("canción")                      // cancións
gl.plural("animal")                       // animais
gl.plural("papel")                        // papeis
gl.plural("luz")                          // luces
gl.plural("tarxeta de crédito")           // tarxetas de crédito
gl.table("Pedido")                        // pedidos
```

### Norwegian

```binx
let nb = inflect.norwegian_bokmal()

nb.plural("bil")                          // biler
nb.plural("lærer")                        // lærere
nb.plural("sykkel")                       // sykler
nb.plural("bok")                          // bøker
nb.plural("sykehus")                      // sykehus
nb.plural("kopp med kaffe")               // kopper med kaffe
nb.ordinal(3)                             // 3.
nb.table("Bestilling")                    // bestillinger
nb.plural("biler")                        // biler
nb.plural("PDF")                          // PDF-er
```

The forms are those without the article: `biler`, not `bilene`. Only the noun changes, so `rød bil` gives `rød biler`, where Norwegian says `røde biler`. A plural stays a plural, but give `plural` a singular when you can: many words in `-er` are people, and for one plural in three of the usual words the answer is wrong (`arbeider`, works, is also a worker: `arbeidere`).

### Russian

```binx
let ru = inflect.russian()

ru.plural("заказ")                        // заказы
ru.plural("город")                        // города
ru.plural("человек")                      // люди
ru.singular("дети")                       // ребёнок
ru.plural("новый заказ клиента")          // новые заказы клиента
ru.count("рубль", 2)                      // 2 рубля
ru.count("год", 5)                        // 5 лет
ru.plural("ООО")                          // ООО
ru.ordinal(3)                             // 3-й
ru.table("Заказ")                         // заказы
```

### Ukrainian

```binx
let uk = inflect.ukrainian()

uk.plural("рік")                          // роки
uk.plural("ім'я")                         // імена
uk.plural("нова книга")                   // нові книги
uk.count("замовлення", 5)                 // 5 замовлень
uk.count("сторінка", 5)                   // 5 сторінок
```

### Polish

```binx
let pl = inflect.polish()

pl.plural("zamówienie")                   // zamówienia
pl.plural("użytkownik")                   // użytkownicy
pl.plural("karta kredytowa")              // karty kredytowe
pl.count("plik", 3)                       // 3 pliki
pl.count("plik", 5)                       // 5 plików
pl.count("osoba", 21)                     // 21 osób
pl.table("Zamowienie")                    // zamowienia
```

### Czech

```binx
let cs = inflect.czech()

cs.plural("objednávka")                   // objednávky
cs.plural("zákazník")                     // zákazníci
cs.plural("nové auto")                    // nová auta
cs.count("kniha", 3)                      // 3 knihy
cs.count("kniha", 5)                      // 5 knih
cs.table("Objednavka")                    // objednavky
```

What to know about these four:

- **Words after a number are the surest part.** For a plural back to its singular, a word that isn't in the list is wrong [about one time in five](#how-many-words-are-right), and more often in Russian: `заказы` is of `заказ`, and `базы` of `база`. Give `count` the singular when you have it.
- **A type with a rare name may not come back from its table**, for the same reason. A framework should keep the table's name beside the type, or add the word with `word`.
- **A Russian or Ukrainian type in Latin letters stays as it is**: `Zakaz` has the table `zakaz`. The rules read Cyrillic, so `Заказ` has `заказы`.
- **Words in Latin letters don't change** in Russian and Ukrainian: `5 email`. Neither do abbreviations.
- **Only the first form of a dictionary is here**, and the one a number asks for. The other cases are out: `без заказа`, `с заказами`.

### Turkish

```binx
let tr = inflect.turkish()

tr.plural("kitap")                        // kitaplar
tr.plural("ürün")                         // ürünler
tr.plural("saat")                         // saatler
tr.plural("kredi kartı")                  // kredi kartları
tr.count("kitap", 3)                      // 3 kitap
tr.table("Urun")                          // urunler
tr.title("istanbul ve izmir")             // İstanbul Ve İzmir
```

The last vowel picks `-lar` or `-ler`, and a word after a number stays in the singular. In `kredi kartı` the plural goes before the last vowel. inflect knows some twenty of these; for the others, add yours: `.word("fatura adresi", "fatura adresleri")`.

The capital of `i` is `İ`, and `I` is the capital of `ı`, in plurals, titles, `upper_first`, `upper_words` and `initials`. The names of a program (`snake`, `table`, `constant`...) keep the English `i`.

### Esperanto

```binx
let eo = inflect.esperanto()

eo.plural("ruĝa domo")                    // ruĝaj domoj
eo.plural("taso da kafo")                 // tasoj da kafo
eo.ordinal(3)                             // 3-a
```

## A language of your own

A language is a value with its rules. The start of a Latin one:

```binx
let la = inflect.own_language()
  .ending("a", "ae")
  .ending("um", "a")
  .ending("us", "i")
  .ending("ex", "ices")
  .word("rex", "reges")
  .word("nomen", "nomina")
  .every_word()
  .ordinals_by(fn(n) => "{n}.")

la.plural("rosa")                         // rosae
la.plural("codex")                        // codices
la.singular("codices")                    // codex
la.plural("rex")                          // reges
la.plural("terra nova")                   // terrae novae
la.ordinal(3)                             // 3.
```

Until you add a rule, no word changes. When two endings share a plural, the last one added wins in the singular, and a word with the other ending needs its own line. To give the language to everyone, see [A new language in the package](#a-new-language-in-the-package).

## Slugs

```binx
inflect.slug("L'été à Québec: où manger?")                      // l-ete-a-quebec-ou-manger
inflect.slug("Opening hours & directions")                      // opening-hours-and-directions
inflect.slug("Don't stop")                                      // dont-stop
inflect.is_slug("cafe-de-montreal")                             // true
inflect.slugs().language("de").make("Über uns")                 // ueber-uns
inflect.slugs().language("fr").make("Thé & café")               // the-et-cafe
inflect.slugs().max(12).make("Café de Montréal")                // cafe-de
inflect.slugs().replace("C++", "cpp").make("C++ à Montréal")    // cpp-a-montreal
inflect.slugs().unicode().make("Café de 北京")                    // café-de-北京
```

| Setting | What it does |
|---|---|
| `separator("_")` | What goes between words. `-` by default |
| `language("de")` | How letters, `&` and `@` are spelled. For a code from outside: `language(inflect.Locale.from(code)?)`, which reads `de`, `de-AT` and `deu` |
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
let slug = inflect.unique_slug("Café Olimpico", fn(s) => pages.has(s))    // cafe-olimpico-2
```

You give a function that says whether a slug is taken, usually a query. It may fail: `unique_slug` then fails the same way. It asks for `-2`, `-3` and so on up to `-10`, then takes bigger steps and comes back: a slug used a million times takes about 45 questions, not a million. It gives a free slug, not always the lowest free number. After `tries` questions it fails with `Conflict`, and a text without a letter (and no `fallback`) fails with `Invalid`.

`slugs().unique_among(text, list)` does it with a list, and gives the first free number.

Two requests can still ask at the same time. Keep a unique index on the column.

## ASCII

```binx
inflect.ascii("Œuvre à Montréal")               // Oeuvre a Montreal
inflect.ascii("Москва")                         // Moskva
inflect.ascii("北京")                             // bei jing
inflect.ascii("서울")                             // seoul
inflect.ascii_with("Müller", "de", "")    // Mueller
inflect.ascii_with("Київ", "uk", "")      // Kyiv
inflect.ascii_with("5 ☕", "en", "?")      // 5 ?
```

The third parameter of `ascii_with` takes the place of a character without a spelling. These languages spell some letters their own way: `Bg`, `Da`, `De`, `El`, `Hr`, `Mk`, `Nb`, `Sr`, `Uk`. In slugs, 34 languages have their own word for `&`.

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

## Compared with other libraries

| | inflect | Go | Rust | Laravel |
|---|---|---|---|---|
| Plural, singular | ✓ | jinzhu/inflection, go-pluralize | Inflector | `plural`, `singular` |
| For a number, with the number | ✓ | go-pluralize | – | `plural($w, $n, prependCount: true)` |
| French, Spanish, Portuguese, Italian, German, Dutch, Catalan, Galician, Norwegian, Russian, Ukrainian, Polish, Czech, Turkish, Esperanto | ✓ | – | – | with a setting (Doctrine) |
| The form for a number, in 226 language codes | ✓ | – | – | `trans_choice` |
| The word itself after a number: `5 заказов` | Russian, Ukrainian, Polish, Czech | – | – | – |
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

The other languages were checked with dictionaries that aren't in this repository, because their licenses don't fit this one: Lexique for French, Apertium's (GNU GPL) for Dutch, and FreeLing's (GNU Affero GPL) for the others, except Turkish and Esperanto. "Frequent" are the nouns among the 50,000 words most used in film subtitles. The last column is a type that comes back from its table.

| | Nouns | Plural | Singular | Type and back |
|---|---|---|---|---|
| French | 16,606 | 98.9% | 98.4% | – |
| Spanish, frequent | 9,832 | 98.74% | 99.19% | 99.45% |
| Spanish, all | 49,254 | 98.78% | 97.78% | 97.96% |
| Portuguese, frequent | 10,063 | 99.03% | 98.89% | 99.42% |
| Portuguese, all | 57,313 | 99.30% | 98.63% | 98.67% |
| Italian, frequent | 9,497 | 98.7% | 98.1% | 97.5% |
| Italian, all | 16,791 | 98.0% | 95.7% | 95.4% |
| Italian, words that aren't in inflect's source | 4,157 | 94.9% | 89.8% | 90.4% |
| German, frequent | 6,328 | 96.3% | 97.7% | 97.1% |
| German, all | 13,879 | 94.4% | 96.3% | 96.7% |
| German, words that aren't in inflect's source | 1,998 | 83.3% | 87.3% | 93.4% |
| Dutch, frequent | 5,643 | 93.4% | 95.7% | 97.4% |
| Dutch, all | 10,382 | 92.1% | 94.9% | 97.0% |
| Dutch, words that aren't in inflect's source | 9,060 | 91.2% | 94.2% | 96.7% |
| Catalan, frequent | 10,140 | 98.7% | 96.8% | 95.2% |
| Catalan, all | 42,826 | 99.1% | 96.1% | 95.0% |
| Galician, frequent | 8,962 | 99.8% | 99.1% | 98.8% |
| Galician, all | 30,821 | 99.8% | 98.2% | 97.8% |
| Norwegian, frequent | 11,456 | 96.1% | 97.3% | 90.4% |
| Norwegian, all | 106,974 | 95.9% | 94.4% | 90.2% |
| Norwegian, words that aren't in inflect's source | 82,807 | 94.8% | 93.8% | 89.9% |
| Turkish, frequent | 4,624 | 99.7% | 100.0% | 100.0% |
| Turkish, all | 18,131 | 98.5% | 100.0% | 100.0% |

Italian, German, Dutch and Norwegian words come from Wikidata. Their third line is the honest one for a word nobody thought of: `singular` in Italian is wrong for one in ten, and `plural` in German for one in six. Catalan and Galician are rules and words written by hand. Turkish was checked with the dictionary of Zemberek (Apache 2.0), without the 338 plurals it lists as words. Esperanto has no exceptions: 4,211 of Wikidata's 4,212 nouns are right, and the other is a mistake there. On the frequent words, the rules of Doctrine Inflector 2.1, which Laravel uses, give 90.5% of the Italian plurals, 78.0% of the Norwegian and 97.5% of the Turkish ones.

Russian, Ukrainian, Polish and Czech were checked with Apertium's dictionaries (GNU GPL), and Russian with FreeLing's too. "After 2" is the word after 2, 3 and 4, when it isn't the plural; "after 5" is `5 заказов`.

| | Nouns | Plural | Singular | Type and back | After 2 | After 5 |
|---|---|---|---|---|---|---|
| Russian, frequent | 6,365 | 98.6% | 92.3% | 89.6% | 97.8% | 97.1% |
| Russian, all | 51,726 | 99.0% | 91.2% | 89.7% | 98.3% | 97.5% |
| Russian, words that aren't in inflect's source | 6,284 | 94.5% | 80.0% | 78.0% | 95.1% | 90.7% |
| The same, in FreeLing's dictionary | 13,388 | 93.1% | 70.8% | 66.1% | 91.9% | 87.9% |
| Ukrainian, frequent | 2,713 | 98.0% | 82.7% | 81.8% | – | 95.8% |
| Ukrainian, all | 6,132 | 97.6% | 82.1% | 81.4% | – | 96.3% |
| Ukrainian, words that aren't in inflect's source | 5,409 | 97.4% | 80.0% | 79.2% | – | 96.3% |
| Polish, frequent | 4,080 | 94.3% | 80.2% | 78.5% | – | 95.8% |
| Polish, all | 14,930 | 96.0% | 85.4% | 83.7% | – | 97.5% |
| Polish, words that aren't in inflect's source | 13,395 | 95.6% | 84.3% | 82.8% | – | 97.6% |
| Czech, frequent | 4,464 | 92.7% | 88.2% | 87.0% | – | 97.8% |
| Czech, all | 13,098 | 91.4% | 85.0% | 83.7% | – | 97.6% |
| Czech, words that aren't in inflect's source | 9,786 | 89.0% | 81.9% | 80.6% | – | 97.4% |

The words of Russian and Czech, and part of the Polish ones, come from Wikidata, with their forms after a number. Ukrainian is rules and words written by hand: Wikidata has 49 of its nouns. The endings of all four were corrected after looking at what came out different in these dictionaries, so the lines of new words flatter them too. For Ukrainian we kept the numbers from before that: 88.6% of the plurals and 94.1% after 5.

The same care is needed here: the first lists were written by hand, then corrected after looking at the frequent words that came out different, so the lines of frequent words flatter them. In the other direction, part of what counts as wrong is a mistake of the dictionary (`infieis` for `infiéis`), or another plural that people write (`esprays` for `espráis`).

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
| Plural of 16 words | **1.11 µs** | 1.01 µs | 79.2 µs (jinzhu), 129 µs (go-pluralize) | 11.2 µs (Inflector) |
| Singular of 16 words | **1.27 µs** | 1.13 µs | 113 µs (jinzhu), 242 µs (go-pluralize) | 14.7 µs (Inflector) |
| Table of 8 types | **1.81 µs** | 1.76 µs | 135 µs (strcase and jinzhu) | 8.16 µs (Inflector) |
| `snake` of 8 names | 0.72 µs | 0.72 µs | 0.87 µs (strcase) | 1.76 µs (heck), 4.86 µs (convert_case), **0.51 µs** (Inflector) |
| `pascal` of 8 names | 0.72 µs | 0.72 µs | 0.56 µs (strcase) | 1.94 µs (heck), 5.52 µs (convert_case), **0.43 µs** (Inflector) |
| Slug of 4 titles | 0.99 µs | 0.91 µs | 8.73 µs (gosimple/slug) | **0.28 µs** (slug) |
| The same, with settings (`fr`, 60 characters) | 3.48 µs | 3.33 µs | – | – |
| Plural of 8 words in French | 1.33 µs | 1.21 µs | – | – |
| Plural of 8 words in Spanish | 1.74 µs | 1.63 µs | – | – |
| Plural of 8 words in Portuguese | 3.05 µs | 2.89 µs | – | – |
| Plural of 8 words in Italian | 1.65 µs | 1.53 µs | – | – |
| Plural of 8 words in German | 4.46 µs | 4.33 µs | – | – |
| Plural of 8 words in Dutch | 2.10 µs | 2.06 µs | – | – |
| Plural of 8 words in Catalan | 2.94 µs | 2.83 µs | – | – |
| Plural of 8 words in Galician | 2.04 µs | 1.91 µs | – | – |
| Plural of 8 words in Norwegian | 1.86 µs | 1.78 µs | – | – |
| Plural of 8 words in Russian | 7.55 µs | 7.25 µs | – | – |
| The word after 7, 8 words in Russian | 15.6 µs | 15.2 µs | – | – |
| Plural of 8 words in Ukrainian | 7.91 µs | 7.51 µs | – | – |
| Plural of 8 words in Polish | 2.91 µs | 2.80 µs | – | – |
| Plural of 8 words in Czech | 3.99 µs | 3.91 µs | – | – |
| Plural of 8 words in Turkish | 4.24 µs | 4.16 µs | – | – |
| Plural of 8 words in Esperanto | 1.92 µs | 1.84 µs | – | – |
| The form for 8 numbers in Russian | 0.92 µs | 0.91 µs | – | – |
| ASCII of 4 titles | 0.60 µs | 0.53 µs | 0.82 µs (unidecode) | **0.22 µs** (deunicode) |

"inflect" is the default build. `--unchecked` turns off the overflow and index checks of the whole build, which changes little here.

The plurals are far ahead because the irregular words are in a hash table and the rules look at the last letters; the others try one regular expression after another. The slugs, the ASCII and `pascal` are lost to Rust: 3.5, 2.7 and 1.7 times slower. strcase is also faster at `pascal`, and both strcase and Inflector break words with accents, which `snake` and `pascal` don't. A name with an accent, or a setting on names or slugs, takes the longer way through the code: 0.65 µs for `ÉricLine` against 0.07 µs for `OrderLine`, and the slugs of the table's seventh line. The other languages take it for each word with an accent; half of the Portuguese words above have one. The German ones have capitals, which cost time too.

How it was measured: `binx bench`, `go test -bench .` in `bench/go`, `cargo run --release` in `bench/rust`, three rounds taking turns, the best of each. **The computer was busy with other work** (load average 8 to 40): the best numbers of an earlier series agreed within 5%, but measure again on a quiet one before you rely on small differences. The Go and Rust numbers are from the first version of this package, on the same computer. BinX's numbers include making the list of words (about 0.04 µs each time), which Go and Rust have as constants.


## Limits

- **Bytes that aren't text**: a visitor's text (`req.body`) may hold some. Each becomes `�`, or is left out of a slug.
- **`locale(code)` brings the words of every language** into the program, because the code can be any of them. When you know the language, write it: `language("fr")`.
- **24 of the 4,699 nouns don't come back from their table.** Some share a plural with another word, or are hardly nouns: `ax`, `basis`, `by`, `dis`, `his`, `sis`, `us`, `taxis`, `aery`, `blintz`, `pickax`, `doggy`, `hanky`, `hippy`. The plural of the others is a word of its own, and keeps its `s`: `acoustic`, `crossroad`, `good`, `mean`, `phonetic`, `saving`, `short`, `shucks`, `datum`, `medium`. For a type with one of these names, add `.word("Saving", "savings")`.
- **A rare word may be wrong.** No list has them all. Unknown words follow the rules of the language; `word` corrects one.
- **Compounds without a line of their own**, in French, Spanish and Portuguese, go by their first part (`ouvre-`, `ex-`, `guarda-`), so rare ones can come out wrong. Some words have a plural that depends on their sense (`ciel`, `œil`); the usual one is given.
- **The rules know nouns, not sentences**: no adjectives' feminine forms, no verbs.
- **Your own rules are endings and functions, not regular expressions**, which jinzhu/inflection and go-pluralize take. A function can use the `regex` package.
- **Settings are values, never global.** Laravel, strcase and jinzhu/inflection change their rules for the whole program; here you pass the value.
- **Names of a program follow the English rule for `I`** in Turkish too: `snake` gives `i`, not `ı`. Titles and plurals follow the Turkish one.
- **`·` in Catalan** stays in a word: `col·lecció` is one word, and `colleccio` in a slug.
- **Chinese characters are read in Mandarin**, Japanese ones too: `東京` is `dong jing`. Hebrew and Arabic are written without the vowels they don't write. Canadian syllabics are read as in Cree. Emoji have no spelling (deunicode names them). Lao, Khmer, Tibetan and Sinhala have none either: use `slugs().unicode()`.
- **A slug can't end with the time**, as gosimple/slug's `AppendTimestamp` does: `unique` does that work.
- **No random or toggled cases** (convert_case has them), and no tests like `is_snake` (compare with the case).
- **The parts of `Str` that aren't about words** (`contains`, `replace`, `uuid`, `random`, `mask`...) are BinX's own `String` methods, or other packages.

## A new language in the package

You need to speak it. A command makes the files, filled with explained examples:

```sh
binx run tools/language.bx new ro Romanian
```

```
languages/ro/language.txt     its name, its aliases, its accents
languages/ro/endings.txt      -ă -e
languages/ro/words.txt        om oameni
languages/ro/phrases.txt      which words of a phrase take the plural
languages/ro/ordinals.txt     what follows a number to say its place
languages/ro/titles.txt       the words a title writes small
languages/ro/signs.txt        how a slug says & and @
```

In a language where 2 or 5 ask for a form that isn't the plural, `--only few,many,other` makes a file for each such form. A line is a word, or how it ends, and what it becomes: `день дней` in `languages/ru/many.txt`. A word without a line takes its plural.

Replace the examples with yours, and look at what comes out. These two read the files as they are:

```sh
binx run tools/language.bx try ro "om" "casă"
binx run tools/language.bx check ro
```

`try` shows each word's plural, singular, count, table and slug. `check` says what's missing and what contradicts itself, with the file and the line. When both are right:

```sh
binx run tools/language.bx make
./test.sh
```

`make` writes `made/`, which programs use, and `language("ro")` knows its plurals, with the shortcut `romanian()`. The tests check every line of your files. Write the words yourself: never copy a list whose license doesn't allow it.

**A region** has its whole name, and only what differs from its language, one word if that's all:

```sh
binx run tools/language.bx new pt-AO "Angolan Portuguese" --only words,signs
```

This makes `words.txt` and `signs.txt` in `languages/pt/pt_ao/`, and a `language.txt` with the name, which gives programs `inflect.angolan_portuguese()`. A line in them wins over the same line of `languages/pt/`; everything else is Portuguese. All that differs in Canadian French is one line, `@: arobas`.

**An alias** is a word in `language.txt`: `aliases: fr-BE fr-CH` makes `language("fr-BE")` work. With a name it has a function too: `aliases: pt-BR = Brazilian Portuguese` makes `brazilian_portuguese()`. When it needs a rule of its own, it becomes a region, and programs stay the same:

```sh
binx run tools/language.bx new pt-BR --only words
```

This makes `languages/pt/pt_br/words.txt`. One line in it wins over the one of `languages/pt/`, for `pt-BR` only.

**How it counts** comes from Unicode CLDR, for each language that CLDR has. `new xx --only counting` makes the file for one that it doesn't have, or has wrong.

**A rule in code** goes in `rules.bx`, when text can't say it: `languages/en/` and `languages/tr/` have one. Run `make` twice after you change it, because the first time compiles it.

`binx run tools/language.bx` lists the commands and the topics.

### Languages without words yet

- **Arabic** counts, and has no plurals. A usual plural changes the inside of the word (`كتاب` is `كتب`), so its end doesn't say it, and the free list we found writes vowels that texts leave out. [`Forms`](#more-forms-than-two) does it with the forms you give, all six of them.
- **Cases** (`den Häusern`) are out: inflect gives the form of a dictionary.

## The folders

| Folder | What is in it |
|---|---|
| `inflect.bx` | The door: every public name and the settings |
| `languages/` | What people write: a folder for each language, with a text file for each topic, and its regions inside |
| `made/` | What `make` writes from it, never edited: a file for each language, and the enum `Locale` |
| `letters/` | Letters of every alphabet, and their capitals |
| `cases/` | Where words start, `snake_case` and its cousins, titles |
| `plurals/` | Plurals, singulars, counts and ordinals, for any language |
| `names/` | A type, its table and back |
| `slugs/` | Slugs and ASCII |
| `text/` | The first words of a text, its lines |
| `tools/` | `language.bx`, the command above, with its steps in `tools/making/`; `cldr/`, the counting rules as Unicode publishes them; `unicode.py`, which makes `letters/unicode.bx` |
| `tests/` | The tests, those of each language in `tests/languages/`, and `tests/data/` |
| `bench/`, `examples/` | The benchmarks, with the Go and Rust ones, and a program |

`make` leaves out the words the endings get right, and writes the others as hash tables in strings, so a program starts with nothing to build. The letters come from Unicode 18.0.0:

```sh
tools/download.sh                                  # Unicode's files into tools/data, not committed
python3 -I tools/lexemes.py it > tools/data/it.tsv # the nouns of Wikidata, to choose from
python3 -I tools/unicode.py > letters/unicode.bx
```

## Tests

```sh
./test.sh
```

183 tests, and every line of the package and of its command runs. `./test.sh` is `binx test --coverage --min 100`.

| File in `tests/` | What it checks |
|---|---|
| `languages/lists_test.bx` | Every line and every ending of every word list, and that every word of them comes back from its table |
| `languages/en_test.bx` | 4,699 nouns from AGID and SCOWL |
| `languages/fr_test.bx` and those of the other languages | Words, phrases, numbers, tables, titles and slugs of each, and their regions |
| `languages/counting_test.bx` | Which form a number asks for: CLDR's own examples, for each of its languages |
| `tools/language_test.bx` | The command: a language from nothing, a region, every mistake it explains; that `made/` is up to date |
| `inflect_test.bx` | Phrases, capitals, numbers, every case of `Locale`, codes, your own words; that a type and its table are the inverse of each other, on four names for each of the 4,699 nouns |
| `case_test.bx` | 1,500 random names in eight cases, against heck; the settings |
| `slug_test.bx` | Slugs against gosimple/slug, unique slugs, 34 languages, ASCII |
| `same_test.bx` | The usual names take a short way through the code, the others a long one: both answer the same on 9,000 random texts |
| `hostile_test.bx` | 21 shapes of slow text, 60,000 pieces long, through 30 functions |

`examples/montreal.bx` is a program that uses most of it.

## From 0.2

What to change in a program that uses 0.2:

| 0.2 | Now |
|---|---|
| `inflect.language()`, a language of your own | `inflect.own_language()`. `language("fr")` is French |
| `slugs().language(code)`, `ascii_with(text, code, "")`, with a code in a variable | `slugs().language(inflect.Locale.from(code)?)`. A code in quotes, `language("de")`, works as before |
| `locales()` gave texts | It gives `inflect.Locale`, which prints the same |
| A slug in an unknown language used English | `Locale.from` fails |
| `br` was another name for `pt` | It's Breton. `pt-BR` is Portuguese |

## License

Apache-2.0: see [LICENSE](LICENSE). The nouns in `tests/data/` come from AGID and SCOWL, by Kevin Atkinson, the letters and the counting rules from Unicode, and part of the Italian, Norwegian, Dutch, German, Russian, Czech and Polish words from Wikidata (public domain): see [NOTICE](NOTICE).
