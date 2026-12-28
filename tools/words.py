"""
words.py: makes languages/words/<code>_words.bx from languages/words/<code>.txt,
for every list there, or for the codes given:

    python3 -I tools/words.py [fr pt ...]

A list has words, endings and one setting. README.md ("A new language in the
package") says how to write one.

  camión camiones      a word and its plural, then other plurals singular() reads
  lunes                a word that doesn't change
  -ión -iones          an ending, for every longer word without a line of its own
  - -s                 the shortest ending: what holds for all the others
  accents: names       the names of types have no accents (Proces for procès)
  accents: optional    and in a text people may leave them out too

When two lines disagree, the first one wins.

Each language gets two tables: one word to its plural, and a plural to its
one word. A table is two texts, so a program starts with nothing to build:

  SLOTS  a hash table: 3 characters a slot, each worth 6 bits (its code
         minus 48), saying where the entry starts in POOL, plus 1. 0 is free.
  POOL   the entries, one after the other: "mice>mouse;".

Lines that change nothing (a word the endings already get right) are left out
of the tables. English also has rules written in languages/en.bx, for speed:
english_plural and english_singular below are the same ones. The tests check
every line of the lists against what inflect answers.
"""

import glob
import os
import sys
import unicodedata

# The longest word or phrase, and the longest ending, in bytes: the same
# numbers as in languages/lists.bx.
LONGEST_PHRASE = 24
LONGEST_ENDING = 10

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = os.path.join(ROOT, "languages", "words")
VOWELS = "aeiou"


def english_plural(w):
    if w.endswith(("ss", "us")):
        return w + "es"
    if w.endswith(("sis", "xis")):
        return w[:-2] + "es"
    if w.endswith("s"):
        return w
    if w.endswith(("x", "z", "ch", "sh")):
        return w + "es"
    if w.endswith("y") and len(w) > 1 and (w[-2] not in VOWELS or w.endswith("quy")):
        return w[:-1] + "ies"
    return w + "s"


def english_singular(w):
    if len(w) < 3 or not w.endswith("s"):
        return w
    if w.endswith(("ss", "us", "sis", "xis", "itis", "polis")):
        return w
    if w.endswith("ies"):
        return w[:-3] + "y" if len(w) > 4 else w[:-1]
    if w.endswith(("sses", "shes", "ches", "xes", "zzes", "tzes", "oes")):
        return w[:-2]
    if w.endswith("uses") and w[-5:-4] not in ("a", "o"):
        return w[:-2]
    return w[:-1]


def as_it_is(w):
    """The other languages have no rule but their endings."""
    return w


# ---------------------------------------------------------------- the lists


def read(code):
    """(lines, what the list says about accents)"""
    lines, accents = [], ""
    path = os.path.join(WORDS, code + ".txt")
    for number, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.split("#")[0].split()
        if not line:
            continue
        if line[0] == "accents:":
            accents = line[1]
            if accents not in ("names", "optional"):
                raise SystemExit(f"{path}:{number}: accents are names or optional")
            continue
        # Phrases are looked up with dashes only: hors-d-œuvre.
        line = [w.replace("'", "-") for w in line]
        for w in line:
            if len(w.encode()) > (LONGEST_ENDING + 1 if w[0] == "-" else LONGEST_PHRASE - 1):
                raise SystemExit(f"{path}:{number}: too long for languages/lists.bx: {w}")
            if (w[0] == "-") != (line[0][0] == "-"):
                raise SystemExit(f"{path}:{number}: a word and an ending on one line: {' '.join(line)}")
        lines.append(line if len(line) > 1 else line * 2)
    return lines, accents


def plain(w):
    """The word without its accents, as inflect.ascii writes it."""
    w = w.replace("œ", "oe").replace("æ", "ae")
    return "".join(c for c in unicodedata.normalize("NFD", w) if not unicodedata.combining(c))


def answer(word, table, rule, shortest):
    """What inflect answers: the whole word, its longest ending, the rule."""
    if word in table:
        return table[word]
    b = word.encode()
    for n in range(min(len(b) - 1, LONGEST_ENDING), shortest - 1, -1):
        end = "-" + b[len(b) - n :].decode("utf-8", "replace")
        if end in table:
            return b[: len(b) - n].decode() + table[end][1:]
    return rule(word)


def tables(lines, plural, singular, shortest, accents):
    """(one -> many, many -> one), without what needs no line."""
    many, one = pairs(lines)
    if accents == "optional":
        # The words without their accents come last: they never win. The plural
        # of one that looks like a plural then (pais, ingles) is for names only.
        twins = [[plain(w) for w in l] for l in lines if l[0][0] == "-" or l[0][-1] != "s"]
        more_many, more_one = pairs(twins)
        many, one = {**more_many, **many}, {**more_one, **one}
        for line in lines:
            if line[0][-1] == "s":
                one.setdefault(plain(line[1]), plain(line[0]))
    if accents:
        # The name of a type has no accents, and is one word for certain: a =
        # before it. Pais is a country, where pais in a text is parents.
        # A word that has none anyway comes first: the type Email has emails,
        # whatever émail says.
        words = [l for l in lines if l[0][0] != "-"]
        for s, p, *_ in sorted(words, key=lambda l: l[0] != plain(l[0])):
            many.setdefault("=" + plain(s), plain(p))
        for s, p, *_ in words:
            many.setdefault("=" + plain(p), plain(p))
            one.setdefault("=" + plain(p), plain(s))
    return needed(many, plural, shortest), needed(one, singular, shortest)


def pairs(lines):
    """What each line says, both ways. The first line has the last word."""
    many, one = {}, {}
    # A plural stays as it is, and so does a singular. But in Italian -e is a
    # singular (ordine) and a plural (carte), so for endings that comes last.
    endings = [l for l in lines if l[0][0] == "-"]
    words = [l for l in lines if l[0][0] != "-"]
    for s, p, *more in endings:
        many.setdefault(s, p)
        for w in (p, *more):
            one.setdefault(w, s)
    for s, p, *more in endings + words:
        many.setdefault(s, p)
        one.setdefault(s, s)
        for w in (p, *more):
            one.setdefault(w, s)
            many.setdefault(w, w)
    return many, one


def needed(table, rule, shortest):
    """The entries that a shorter ending or the rule doesn't already give."""
    out = {}
    endings = sorted((w for w in table if w[0] == "-"), key=lambda w: len(w.encode()))
    for w in endings:
        if answer("bcw" + w[1:], out, rule, shortest) != "bcw" + table[w][1:]:
            out[w] = table[w]
    # The words for names last: they need a line when the others answer wrong.
    for w in sorted((w for w in table if w[0] != "-"), key=lambda w: w[0] == "="):
        # A joined word always has its line: without one, each part changes.
        name = w.removeprefix("=")
        if name in out and out[name] == table[w]:
            continue
        if "-" in w or answer(name, out, rule, shortest) != table[w]:
            out[w] = table[w]
    return out


# ---------------------------------------------------------------- the strings


def hashed(word):
    """The hash of languages/lists.bx: from the last byte to the first."""
    h = 0
    for c in reversed(word.encode()):
        h = (h * 33 + c) & 0xFFFFFF
    return h


def number(n, width):
    return "".join(chr(48 + (n >> 6 * (width - 1 - i) & 63)) for i in range(width))


def strings(table):
    size = 64
    while size < 3 * len(table):
        size *= 2
    slots = [0] * size
    pool, at = [], 0
    for word, to in table.items():
        i = hashed(word) & size - 1
        while slots[i]:
            i = i + 1 & size - 1
        slots[i] = at + 1
        entry = word + ">" + to + ";"
        pool.append(entry)
        at += len(entry.encode())
    return "".join(number(x, 3) for x in slots), "".join(pool)


def text(s):
    return "'" + s.replace("\\", "\\\\") + "'"


def write(code):
    lines, accents = read(code)
    english = code == "en"
    plural, singular = (english_plural, english_singular) if english else (as_it_is, as_it_is)
    many, one = tables(lines, plural, singular, 2 if english else 0, accents)
    out = [
        "/*",
        f"  languages/words/{code}_words.bx: made by tools/words.py from {code}.txt. Change",
        "  that, never this file.",
        "*/",
        "",
        "import languages.{WordList}",
    ]
    for kind, table, says in (("MANY", many, "one word to its plural"), ("ONE", one, "a plural to its one word")):
        slots, pool = strings(table)
        out += ["", f"// {len(table)} words and endings: {says}."]
        out += [f"let {kind}_SLOTS = {text(slots)}", "", f"let {kind}_POOL = {text(pool)}"]
    out += ["", "fn words() -> WordList {", "  WordList(MANY_SLOTS, MANY_POOL, ONE_SLOTS, ONE_POOL)", "}", ""]
    with open(os.path.join(WORDS, code + "_words.bx"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    every = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(WORDS, "*.txt")))
    for code in sys.argv[1:] or every:
        write(code)
