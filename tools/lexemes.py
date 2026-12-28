#!/usr/bin/env python3
"""The nouns of a language from Wikidata's lexemes, one plural and its word on a line.

    python3 -I tools/lexemes.py it > tools/data/it.tsv

Wikidata's lexemes are in the public domain (CC0:
https://www.wikidata.org/wiki/Wikidata:Copyright). The lists are for looking at, and
for measuring: tools/data isn't committed, and what goes into languages/ is chosen
by hand.

A line is: singular, plural, gender, lexeme. In languages with cases it's the
nominative; in Norwegian and Danish, the forms without the article (et hus, hus).
Russian, Ukrainian, Polish and Czech have two columns more, what follows a number:
the genitive singular (2 кота) and the genitive plural (5 котов).
"""

import csv
import io
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

LANGUAGES = {
    "it": "Q652", "nb": "Q25167", "tr": "Q256", "eo": "Q143", "de": "Q188",
    "nl": "Q7411", "ca": "Q7026", "gl": "Q9307", "ru": "Q7737", "pl": "Q809",
    "cs": "Q9056", "uk": "Q8798", "ar": "Q13955",
}

# What a form says about itself.
SINGULAR, PLURAL, NOMINATIVE, GENITIVE = "Q110786", "Q146786", "Q131105", "Q146233"
AFTER_NUMBERS = {"ru", "uk", "pl", "cs"}
DEFINITE = "Q53997851"
GENDERS = {"Q499327": "m", "Q1775415": "f", "Q1775461": "n", "Q1305037": "c"}

# A form may say one of these besides its number. Anything else is another case,
# or a form with a possessive: leave it out.
FINE = {SINGULAR, PLURAL, NOMINATIVE, "Q53997857", *GENDERS}

# The nouns come in ten parts, so that no question is a heavy one.
QUERY = """SELECT ?x ?f ?text ?feature ?gender WHERE {
  ?x dct:language wd:%s ; wikibase:lexicalCategory wd:Q1084 .
  FILTER(STRENDS(STR(?x), "%d"))
  ?x ontolex:lexicalForm ?f . ?f ontolex:representation ?text .
  OPTIONAL { ?f wikibase:grammaticalFeature ?feature }
  OPTIONAL { ?x wdt:P5185 ?gender }
}"""


def ask(query, tries=4):
    request = urllib.request.Request(
        "https://query.wikidata.org/sparql",
        urllib.parse.urlencode({"query": query}).encode(),
        {"User-Agent": "package-survey/1.0", "Accept": "text/csv"},
    )
    try:
        with urllib.request.urlopen(request, timeout=100) as answer:
            return list(csv.DictReader(io.StringIO(answer.read().decode())))
    except urllib.error.HTTPError:
        if tries == 1:
            raise
        time.sleep(15)          # the service is busy
        return ask(query, tries - 1)


def main(code):
    forms = {}
    genders = {}
    for part in range(10):
        for row in ask(QUERY % (LANGUAGES[code], part)):
            lexeme, form, feature, gender = (row[k].rsplit("/", 1)[-1] for k in ("x", "f", "feature", "gender"))
            texts, features = forms.setdefault(lexeme, {}).setdefault(form, (set(), set()))
            texts.add(row["text"])
            if feature:
                features.add(feature)
            if gender in GENDERS:
                genders.setdefault(lexeme, set()).add(GENDERS[gender])
        time.sleep(2)

    out = set()
    for lexeme, list_of in forms.items():
        def of(number, case=NOMINATIVE):
            fine = FINE - {NOMINATIVE} | {case}
            return {
                t
                for texts, features in list_of.values()
                if number in features and features <= fine and (case != GENITIVE or case in features)
                for t in texts
            }

        more = ()
        if code in AFTER_NUMBERS:
            more = ("/".join(sorted(of(number, GENITIVE))) for number in (SINGULAR, PLURAL))
        more = tuple(more)
        for one in of(SINGULAR):
            for many in of(PLURAL):
                out.add((one, many, "".join(sorted(genders.get(lexeme, ()))), lexeme, *more))
    for line in sorted(out):
        print("\t".join(line))


main(sys.argv[1])
