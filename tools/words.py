"""
words.py: makes languages/words/tables.bx from english.txt and french.txt.

    python3 -I tools/words.py > languages/words/tables.bx

Each language gets two tables: one word to its plural, and a plural to its
one word. A table is two strings, so a program starts with nothing to build:

  SLOTS  a hash table: 3 characters a slot, each worth 6 bits (its code
         minus 48), saying where the entry starts in POOL, plus 1. 0 is free.
  POOL   the entries, one after the other: "mice>mouse;".

Words that inflect.bx's own rules already get right are left out: `rules`
below are the same rules, and words_test.bx checks every line of the lists
against the real ones.
"""

import os

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "languages", "words")
VOWELS = "aeiou"


# ---------------------------------------------------------------- the rules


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


def french_plural(w):
    if w.endswith(("s", "x", "z")):
        return w
    if w.endswith(("au", "eu")):
        return w + "x"
    if w.endswith("al"):
        return w[:-2] + "aux"
    return w + "s"


def french_singular(w):
    if len(w) < 3 or w.endswith(("ss", "ès", "ais", "ois")):
        return w
    if w.endswith("eaux"):
        return w[:-1]
    if w.endswith("aux"):
        return w[:-3] + "al"
    if w.endswith("s"):
        return w[:-1]
    return w


# ---------------------------------------------------------------- the lists


def read(name):
    lines = []
    for line in open(os.path.join(HERE, name), encoding="utf-8"):
        # inflect.bx looks a phrase up with dashes only: hors-d-œuvre.
        line = line.split("#")[0].replace("'", "-").split()
        if line:
            lines.append(line if len(line) > 1 else line * 2)
    return lines


def answer(word, table, rule):
    """What inflect.bx answers: the whole word, its longest ending, the rule."""
    if word in table:
        return table[word]
    b = word.encode()
    for n in range(min(len(b) - 1, 12), 1, -1):
        end = "-" + b[-n:].decode("utf-8", "replace")
        if end in table:
            return b[:-n].decode() + table[end][1:]
    return rule(word)


def tables(name, plural, singular):
    lines = read(name)
    many, one = {}, {}
    done = set()

    # The endings first: they decide which words still need a line.
    for ends in (True, False):
        for line in lines:
            s, p = line[0], line[1]
            if (s[0] == "-") != ends:
                continue
            put(done, many, s, p, plural)
            put(done, one, s, s, singular)
            for x in line[1:]:
                put(done, one, x, s, singular)
                put(done, many, x, x, plural)
    return many, one


def put(done, table, word, to, rule):
    """Keeps word -> to, unless a line before said otherwise."""
    if (id(table), word) in done:
        return
    done.add((id(table), word))
    if word[0] == "-":
        # An ending is only worth a line when a shorter one or the rule differs.
        if answer("bcd" + word[1:], table, rule) == "bcd" + to[1:]:
            return
    elif "-" not in word and answer(word, table, rule) == to:
        # A joined word always has its line: without one, each part changes.
        return
    table[word] = to


# ---------------------------------------------------------------- the strings


def hashed(word):
    """The hash of inflect.bx: from the last byte to the first."""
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


def acronyms():
    """acronyms.txt on one line, with a space around each."""
    return " " + " ".join(w for line in read("acronyms.txt") for w in dict.fromkeys(line)) + " "


def main():
    print("/*")
    print("  languages/words/tables.bx: the English and French words that don't follow the")
    print("  rules. Made by tools/words.py from the lists in tools/:")
    print("  change those, never this file.")
    print("*/")
    print()
    print("// Words written in capitals that take a small s: IDs, URLs.")
    print(f'let ACRONYMS = "{acronyms()}"')
    for title, name, plural, singular in (
        ("ENGLISH", "en.txt", english_plural, english_singular),
        ("FRENCH", "fr.txt", french_plural, french_singular),
    ):
        many, one = tables(name, plural, singular)
        for kind, table in (("PLURAL", many), ("SINGULAR", one)):
            slots, pool = strings(table)
            print()
            print(f"// {title} {kind}: {len(table)} words and endings.")
            print(f"let {title}_{kind}_SLOTS = '{slots}'".replace("\\", "\\\\"))
            print()
            print(f'let {title}_{kind}_POOL = "{pool}"')


if __name__ == "__main__":
    main()
