"""
unicode.py: makes letters/unicode.bx from Unicode's own files.

    tools/download.sh
    python3 -I tools/unicode.py > letters/unicode.bx

It has two tables, both read by a two-stage lookup (a page of 256 code points,
then the code point in it):

  letters   what a code point is (a capital, another letter, a digit) and how
            far its capital or small letter is
  ASCII     how each letter is written with a to z

The spellings of Latin letters come from their names ("LATIN SMALL LETTER E
WITH ACUTE" is an e) and from Unicode's decompositions, those of Han characters
from Unihan's Mandarin readings, and those of syllabaries from the names too
("CANADIAN SYLLABICS NU"). The alphabets below are written by hand.
"""

import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

# ---------------------------------------------------------------- alphabets


def pairs(text):
    """'α a  β b' as a dictionary; '-' is nothing."""
    parts = text.split()
    return {parts[i]: parts[i + 1].replace("-", "") for i in range(0, len(parts), 2)}


GREEK = pairs("""
α a  β b  γ g  δ d  ε e  ζ z  η i  θ th  ι i  κ k  λ l  μ m  ν n  ξ x  ο o
π p  ρ r  σ s  ς s  τ t  υ y  φ f  χ ch  ψ ps  ω o  ϝ w  ϟ q  ϡ sp  ϲ s  ϳ j
""")

CYRILLIC = pairs("""
а a  б b  в v  г g  д d  е e  ж zh  з z  и i  й y  к k  л l  м m  н n  о o  п p
р r  с s  т t  у u  ф f  х kh  ц ts  ч ch  ш sh  щ shch  ъ -  ы y  ь -  э e
ю yu  я ya  ё yo  ђ dj  ѓ g  є ye  ѕ dz  і i  ї yi  ј j  љ lj  њ nj  ћ c  ќ k
ѝ i  ў u  џ dz  ґ g  ғ g  қ q  ң n  ө o  ұ u  ү u  һ h  ә a  ҳ h  ҷ j  ӣ i  ӯ u
ҙ z  ҡ q  ҫ s  ӏ -  җ j  ҝ g  ҹ j  ѣ e  ѳ f  ѵ i  ѡ o  ѧ ya  ѫ u
""")

ARMENIAN = pairs("""
ա a  բ b  գ g  դ d  ե e  զ z  է e  ը y  թ t  ժ zh  ի i  լ l  խ kh  ծ ts  կ k
հ h  ձ dz  ղ gh  ճ ch  մ m  յ y  ն n  շ sh  ո o  չ ch  պ p  ջ j  ռ r  ս s  վ v
տ t  ր r  ց ts  ւ v  փ p  ք k  օ o  ֆ f  և ev
""")

GEORGIAN = pairs("""
ა a  ბ b  გ g  დ d  ე e  ვ v  ზ z  თ t  ი i  კ k  ლ l  მ m  ნ n  ო o  პ p
ჟ zh  რ r  ს s  ტ t  უ u  ფ p  ქ k  ღ gh  ყ q  შ sh  ჩ ch  ც ts  ძ dz  წ ts
ჭ ch  ხ kh  ჯ j  ჰ h  ჱ e  ჲ y  ჳ w  ჴ q  ჵ o  ჶ f
""")

HEBREW = pairs("""
א a  ב b  ג g  ד d  ה h  ו v  ז z  ח h  ט t  י y  ך k  כ k  ל l  ם m  מ m  ן n
נ n  ס s  ע a  ף p  פ p  ץ ts  צ ts  ק k  ר r  ש sh  ת t
""")

ARABIC = pairs("""
ا a  ب b  ة a  ت t  ث th  ج j  ح h  خ kh  د d  ذ dh  ر r  ز z  س s  ش sh  ص s
ض d  ط t  ظ z  ع a  غ gh  ف f  ق q  ك k  ل l  م m  ن n  ه h  و w  ى a  ي y  ء -
آ a  أ a  ؤ w  إ i  ئ y  ٱ a  پ p  چ ch  ژ zh  ڤ v  گ g  ک k  ی y  ہ h  ھ h  ے e
ٹ t  ڈ d  ڑ r  ں n  ۀ h  ۆ o  ێ e  ە e  ڵ l  ڕ r  ۇ u  ۈ u  ې e  ڭ ng
""")

THAI = pairs("""
ก k  ข kh  ฃ kh  ค kh  ฅ kh  ฆ kh  ง ng  จ ch  ฉ ch  ช ch  ซ s  ฌ ch  ญ y  ฎ d
ฏ t  ฐ th  ฑ th  ฒ th  ณ n  ด d  ต t  ถ th  ท th  ธ th  น n  บ b  ป p  ผ ph  ฝ f
พ ph  ฟ f  ภ ph  ม m  ย y  ร r  ฤ rue  ล l  ฦ lue  ว w  ศ s  ษ s  ส s  ห h  ฬ l
อ o  ฮ h  ะ a  า a  ำ am  เ e  แ ae  โ o  ใ ai  ไ ai
""")
THAI_SIGNS = {0xE31: "a", 0xE34: "i", 0xE35: "i", 0xE36: "ue", 0xE37: "ue", 0xE38: "u", 0xE39: "u"}

# Latin letters whose name isn't enough.
LATIN = pairs("""
æ ae  œ oe  ø o  ð d  þ th  ß ss  ẞ SS  ı i  ŋ ng  ə e  ł l  đ d  ħ h  ŧ t  ĸ k  ſ s
ƒ f  ĳ ij  ǆ dz  ǉ lj  ǌ nj  ǳ dz  ɛ e  ɔ o  ɖ d  ɣ g  ɩ i  ʋ v  ʒ z  ʃ sh  ʔ -  ƿ w
ȝ y  ɑ a  ɐ a  ʊ u  ʌ v  ɨ i  ʉ u  ɯ u  ɲ n  ɳ n  ɱ m  ɾ r  ɽ r  ʂ s  ʈ t  ʐ z  ʑ z
ɕ s  ɗ d  ɓ b  ɠ g  ɦ h  ɫ l  ɭ l  ʎ l  ɮ lz  ɬ l  ǝ e  ᴀ a  ᴇ e  ɪ i  ɴ n  ʀ r  ʏ y
ǅ Dz  ǈ Lj  ǋ Nj  ǲ Dz  ꝏ oo  ꜩ tz  ꜳ aa  ꜵ ao  ꜷ au  ꜹ av  ꝡ vy  ȣ ou  ƕ hv  ƣ gh
""")

SYMBOLS = {
    "–": "-", "—": "-", "‒": "-", "―": "-", "‐": "-", "‑": "-", "−": "-", "﹘": "-",
    "‘": "'", "’": "'", "‚": "'", "‛": "'", "ʼ": "'", "ʻ": "'", "ʹ": "'", "′": "'",
    "“": '"', "”": '"', "„": '"', "‟": '"', "«": "<<", "»": ">>", "‹": "<", "›": ">",
    "″": '"', "•": "*", "·": "-", "…": "...", "×": "x", "÷": "/", "⁄": "/", "∕": "/",
    "¡": "!", "¿": "?", "¢": "c", "£": "GBP", "€": "EUR", "¥": "JPY", "₹": "INR",
    "₽": "RUB", "₩": "KRW", "₪": "ILS", "₫": "VND", "₺": "TRY", "₴": "UAH", "₿": "BTC",
    "©": "(c)", "®": "(r)", "℗": "(p)", "°": "deg", "±": "+/-", "µ": "u", "§": "S",
    "¶": "P", "†": "+", "‡": "++", "≠": "!=", "≤": "<=", "≥": ">=", "≈": "~", "∞": "inf",
    "←": "<-", "→": "->", "⇐": "<=", "⇒": "=>", "✓": "v", "✔": "v", "№": "No", "¦": "|",
    "。": ".", "、": ",", "・": " ", "「": '"', "」": '"', "『": '"', "』": '"', "〜": "~",
    "।": ".", "॥": ".", "،": ",", "؛": ";", "؟": "?", "۔": ".", "־": "-", "\u00a0": " ",
    "«": "<<", "‰": "%o", "¬": "!", "ª": "a", "º": "o",
}

# Characters that show nothing: soft hyphen, zero-width spaces and joiners,
# direction marks, the byte order mark.
INVISIBLE = [0xAD, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2060, 0xFEFF]

# Kana whose name isn't how they're written in Roman letters.
KANA = {
    "SI": "shi", "TI": "chi", "TU": "tsu", "HU": "fu", "ZI": "ji", "DI": "ji", "DU": "zu",
    "WI": "i", "WE": "e", "WO": "o", "VA": "va", "VI": "vi", "VE": "ve", "VO": "vo",
}

# Scripts whose consonants carry an "a" that a vowel sign replaces. A spelling
# that starts with ` takes the "a" before it away.
INDIC = [
    "DEVANAGARI", "BENGALI", "GURMUKHI", "GUJARATI", "ORIYA", "TAMIL", "TELUGU",
    "KANNADA", "MALAYALAM", "KHMER", "MYANMAR",
]

VOWEL_NAMES = {
    "AA": "a", "II": "i", "UU": "u", "EE": "e", "OO": "o", "VOCALIC R": "ri", "VOCALIC RR": "ri",
    "VOCALIC L": "li", "VOCALIC LL": "li", "CANDRA E": "e", "SHORT E": "e", "CANDRA O": "o",
    "SHORT O": "o", "AE": "ae", "AI": "ai", "AU": "au", "OE": "oe", "OW": "o",
}


# ---------------------------------------------------------------- the files


class Char:
    def __init__(self, fields):
        self.cp = int(fields[0], 16)
        self.name = fields[1]
        self.cat = fields[2]
        self.decomp = fields[5]
        self.digit = fields[6]
        self.upper = int(fields[12] or fields[0], 16)
        self.lower = int(fields[13] or fields[0], 16)


def read_unicode():
    chars, first = {}, None
    for line in open(os.path.join(DATA, "UnicodeData.txt"), encoding="utf-8"):
        c = Char(line.rstrip("\n").split(";"))
        if c.name.endswith(", First>"):
            first = c.cp
        elif c.name.endswith(", Last>"):
            for cp in range(first, c.cp + 1):
                x = Char([f"{cp:X}", "", c.cat] + [""] * 12)
                chars[cp] = x
        else:
            chars[c.cp] = c
    return chars


def read_pinyin():
    out = {}
    for line in open(os.path.join(DATA, "Unihan_Readings.txt"), encoding="utf-8"):
        m = re.match(r"U\+([0-9A-F]+)\tkMandarin\t(\S+)", line)
        if m:
            plain = unicodedata.normalize("NFD", m[2])
            out[int(m[1], 16)] = "".join(c for c in plain if c.isascii())
    return out


# ---------------------------------------------------------------- spellings


def capital(s):
    return s[:1].upper() + s[1:]


def decompose(cp, chars):
    c = chars.get(cp)
    if c is None or not c.decomp:
        return [cp]
    parts = c.decomp.split()
    if parts[0].startswith("<"):
        parts = parts[1:]
    out = []
    for p in parts:
        out += decompose(int(p, 16), chars)
    return out


def by_name(c):
    """The spelling a character's name gives, or None."""
    m = re.match(r"LATIN (CAPITAL|SMALL) LETTER ([A-Z])( WITH .*)?$", c.name)
    if m:
        return m[2] if m[1] == "CAPITAL" else m[2].lower()

    m = re.match(r"(HIRAGANA|KATAKANA) LETTER (SMALL )?([A-Z]+)$", c.name)
    if m:
        return KANA.get(m[3], m[3].lower())

    m = re.match(r"(ETHIOPIC SYLLABLE|CANADIAN SYLLABICS|CHEROKEE LETTER|CHEROKEE SMALL LETTER|YI SYLLABLE) (GLOTTAL |PHARYNGEAL )?([A-Z]+)$", c.name)
    if m:
        text = m[3].lower()
        return text.replace("aa", "a").replace("ee", "e") if m[1][0] == "E" else text

    script = c.name.split(" ")[0]
    if script in INDIC:
        rest = c.name[len(script) + 1 :]
        m = re.match(r"(INDEPENDENT VOWEL|LETTER|VOWEL SIGN) (.*)$", rest)
        if m:
            kind, sound = m[1], m[2]
            text = VOWEL_NAMES.get(sound)
            if text is None:
                text = {"NNA": "na", "TTA": "ta", "TTHA": "tha", "DDA": "da", "DDHA": "dha",
                        "SSA": "sha", "NNNA": "na", "LLA": "la", "LLLA": "zha", "RRA": "ra",
                        "CA": "cha", "CHA": "chha", "NYA": "nya", "DDDHA": "rha", "YYA": "ya"}.get(sound)
            if text is None and re.match(r"[A-Z]+$", sound) and len(sound) <= 4:
                text = sound.lower()
            if text is None:
                return None
            return "`" + text if kind == "VOWEL SIGN" else text
        if rest in ("SIGN VIRAMA", "SIGN COENG", "SIGN ASAT"):
            return "`"
        if rest in ("SIGN ANUSVARA", "SIGN CANDRABINDU", "SIGN BINDI", "TIPPI", "SIGN NIKAHIT"):
            return "n"
        if rest in ("SIGN VISARGA", "SIGN REAHMUK"):
            return "h"
    return None


def spellings(chars, pinyin):
    by_hand = {}
    for table in (GREEK, CYRILLIC, ARMENIAN, GEORGIAN, HEBREW, ARABIC, THAI, LATIN):
        for k, v in table.items():
            by_hand[ord(k)] = v
            up = chars[ord(k)].upper
            if up != ord(k) and up >= 128:
                by_hand.setdefault(up, capital(v))
    by_hand.update({ord(k): v for k, v in SYMBOLS.items()})
    by_hand.update(THAI_SIGNS)
    by_hand.update({cp: "" for cp in INVISIBLE})
    # Georgian capitals (Mtavruli) sit far from their small letters.
    for table in (GEORGIAN,):
        for k, v in table.items():
            by_hand[chars[ord(k)].upper] = capital(v)

    out = {}

    def spell(cp):
        if cp < 128:
            return chr(cp)
        c = chars.get(cp)
        if c is None:
            return ""
        if cp in by_hand:
            return by_hand[cp]
        if c.digit:
            return c.digit
        t = by_name(c)
        if t is not None:
            return t
        if cp in pinyin:
            return pinyin[cp]
        if c.cat[0] == "M":
            return ""
        parts = decompose(cp, chars)
        if parts != [cp]:
            return "".join(spell(p) for p in parts)
        if c.cat[0] == "Z":
            return " "
        return ""

    for cp in chars:
        if cp < 128 or 0xAC00 <= cp <= 0xD7A3 or cp > 0x1FFFF:
            continue
        t = spell(cp)
        if t or cp in by_hand:
            out[cp] = t
    return out


# ---------------------------------------------------------------- the tables


def number(n, width):
    return "".join(chr(48 + (n >> 6 * (width - 1 - i) & 63)) for i in range(width))


def two_stage(values, width, pages):
    """(index of pages, blocks): values maps a code point to a small number."""
    blocks, known, index = [], {}, []
    for page in range(pages):
        block = "".join(number(values.get(page * 256 + i, 0), width) for i in range(256))
        if block not in known:
            known[block] = len(blocks)
            blocks.append(block)
        index.append(number(known[block], 2))
    return "".join(index), "".join(blocks)


def quote(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def main():
    chars = read_unicode()
    version = open(os.path.join(DATA, "VERSION")).read().strip()

    # What each code point is: its kind (0 not in a word, 1 a capital, 2 a small
    # letter, 3 a digit, 4 a letter without case, 5 a mark on the letter before)
    # and the distance to its other case.
    kinds, props = [(0, 0)], {}
    for cp, c in chars.items():
        if cp > 0x1FFFF:
            continue
        kind = 0
        if c.cat in ("Lu", "Lt"):
            kind = 1
        elif c.cat[0] == "M":
            kind = 5
        elif c.cat == "Ll" or c.upper != cp:
            kind = 2
        elif c.cat[0] == "L" or c.cat == "Nl":
            kind = 4
        elif c.cat == "Nd":
            kind = 3
        if kind == 0:
            continue
        other = (c.lower if kind == 1 else c.upper) - cp
        key = (kind, other)
        if key not in kinds:
            kinds.append(key)
        props[cp] = kinds.index(key)

    pinyin = read_pinyin()
    text = spellings(chars, pinyin)
    words = sorted(set(text.values()))
    ids = {w: i + 1 for i, w in enumerate(words)}
    starts, at = [], 0
    for w in [""] + words + [""]:
        starts.append(number(at, 3))
        at += len(w)
    letters = two_stage(props, 2, 512)
    ascii_ = two_stage({cp: ids[t] for cp, t in text.items()}, 2, 512)

    print("/*")
    print(f"  letters/unicode.bx: letters and their spelling, from Unicode {version}.")
    print("  Made by tools/unicode.py: change that, never this file.")
    print("*/")
    print()
    print("// The Unicode version of these tables.")
    print(f'let VERSION = "{version}"')
    print()
    print("// Pages of 256 code points, then a kind for each code point.")
    print(f"let LETTER_PAGES = {quote(letters[0])}")
    print()
    print(f"let LETTERS = {quote(letters[1])}")
    print()
    print("// The kinds: 1 a capital, 2 a small letter, 3 a digit, 4 a letter without")
    print("// case, 5 a mark on the letter before, then the distance to the other case")
    print("// plus 65536.")
    cells = "".join(str(k) + number(d + 65536, 3) for k, d in kinds)
    print(f"let KINDS = {quote(cells)}")
    print()
    print("// Pages of 256 code points, then the number of a spelling.")
    print(f"let ASCII_PAGES = {quote(ascii_[0])}")
    print()
    print(f"let ASCII = {quote(ascii_[1])}")
    print()
    print("// Where each spelling starts in SPELLINGS.")
    print(f"let STARTS = '{''.join(starts)}'".replace("\\", "\\\\"))
    print()
    print(f"let SPELLINGS = {quote(''.join(words))}")
    print(f"{len(kinds)} kinds, {len(words)} spellings, {len(text)} characters", file=sys.stderr)


if __name__ == "__main__":
    main()
