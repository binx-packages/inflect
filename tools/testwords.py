"""
testwords.py: makes tests/data/english.txt from AGID and SCOWL, Kevin Atkinson's
word lists (http://wordlist.aspell.net, see NOTICE).

    python3 -I tools/testwords.py agid-2016.01.19 scowl-2020.12.07 > tests/data/english.txt

A line is a singular, a tab, then its plurals, the usual one first: the nouns
of SCOWL up to size 35 (every third regular one, to keep the file small) and
the irregular ones up to size 50. AGID says that some words don't change which
do (sibling, handshake): those are left out.
"""

import glob
import os
import re
import sys

WRONG = re.compile(r"(ling|shake|land|less|geisha|haiku|dead|young|elect|neat|betrothed|won|religious)$")


def main(agid, scowl):
    sizes = {}
    for f in glob.glob(os.path.join(scowl, "final", "*")):
        name, size = os.path.basename(f).rsplit(".", 1)
        if name in ("english-words", "american-words", "canadian-words"):
            for w in open(f, encoding="latin-1"):
                w = w.strip()
                sizes[w] = min(sizes.get(w, 99), int(size))
    regular = 0
    for line in sorted(open(os.path.join(agid, "infl.txt"), encoding="latin-1")):
        m = re.match(r"([a-z]{2,}) N: (.*)$", line.strip())
        if not m or sizes.get(m[1], 99) > 50:
            continue
        one, many = m[1], []
        for form in m[2].split(", "):
            f = re.match(r"([a-z]+)([~<!?]*)(?: ([\d.]+))?(?: \{.*\})?$", form)
            if f and not f[2] and float(f[3] or 0) < 2 and f[1] in sizes and f[1] not in many:
                many.append(f[1])
        if not many or many[0] == one and WRONG.search(one):
            continue
        size = max(sizes[one], sizes[many[0]])
        if many[0] == one + "s":
            regular += 1
            if size > 35 or regular % 3:
                continue
        elif size > 50:
            continue
        print(one + "\t" + " ".join(many))


main(*sys.argv[1:])
