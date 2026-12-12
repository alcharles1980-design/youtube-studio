"""Say it like a narrator: turn script text into the words the voice should speak (12 Dec 2026).

Kokoro reads digits as plain numbers ("1986" -> "nineteen hundred eighty-six", "2025" -> "two thousand twenty-five",
"1960s" -> "nineteen hundred sixty-z"). normalize() fixes years, decades and listed words BEFORE synthesis.
Rules (Albert, 12 Dec 2026): 1100-1999 -> "nineteen eighty-six"; 2000-2009 -> "two thousand eight";
2010 onwards -> "twenty twenty-five". A 4-digit number is NOT a year when it has a comma, a $ sign, a decimal,
or is followed by a unit word (dollars, people, percent, shares, words, ...).
Pronunciation list: PRON below (respellings Kokoro reads correctly). Add new ones here, never in a script.

python say.py "In 1986 he hired Ajit Jain."      # prints the spoken text
python say.py --check script.md                  # read-back list: every number, year, abbreviation and listed name
"""
import re, sys

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
TENS_PL = {"twenty": "twenties", "thirty": "thirties", "forty": "forties", "fifty": "fifties", "sixty": "sixties",
           "seventy": "seventies", "eighty": "eighties", "ninety": "nineties"}

def two(n):
    if n < 20: return ONES[n]
    t, o = divmod(n, 10)
    return TENS[t] + ("" if o == 0 else "-" + ONES[o])

def year(y):
    hi, lo = divmod(y, 100)
    if 2000 <= y <= 2009: return "two thousand" + ("" if y == 2000 else " " + ONES[lo])
    if lo == 0: return two(hi) + " hundred"
    if lo < 10: return two(hi) + " oh " + ONES[lo]
    return two(hi) + " " + two(lo)

def decade(y):                       # 1960 -> nineteen sixties ; 2020 -> twenty twenties
    hi, lo = divmod(y, 100)
    if y == 2000: return "two thousands"
    if lo == 0: return two(hi) + " hundreds"
    if lo == 10: return two(hi) + " tens"
    return two(hi) + " " + TENS_PL[TENS[lo // 10]]

UNITS = r"(?:dollars?|people|percent|shares?|words?|employees|staff|points?|billion|million|thousand|times|miles|cars|policies|families|coins)"

# Respellings that Kokoro (misaki/espeak) pronounces correctly. Keys are whole words, case-sensitive.
PRON = {
    "AAA": "triple A",
    "AQR": "A. Q. R.",          # "A Q R" is read "uh Q R"
    "Ajit": "a JEET",           # Ajit Jain: uh-JEET
    "GEICO's": "Geicos",        # "GEICO's" drops the s
    "Byrne": "Burn",            # Jack Byrne
    "Lasse": "Lahseh",          # Lasse Heje Pedersen (Danish)
    "Heje": "Hai-eh",
    "BNSF": "B N S F",
    "T-bills": "T bills",
    "×": "times",
    "≈": "about",
    "&": "and",
}

def normalize(text):
    s = text
    s = re.sub(r"\b(1[1-9]|20)(\d)0s\b", lambda m: decade(int(m.group(1) + m.group(2) + "0")), s)   # decades
    def yr(m):
        y = int(m.group(0))
        return year(y)
    # a year: 4 digits 1100-2099, not part of a bigger number, no $ before, no unit word after
    s = re.sub(r"(?<![\$\d,.])\b(1[1-9]\d\d|20\d\d)\b(?![\d,.]\d)(?!\s+" + UNITS + r"\b)", yr, s)
    for k, v in PRON.items():
        s = re.sub(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", v, s) if k[0].isalnum() else s.replace(k, v)
    # 0.79 -> "point seven nine" (how a narrator says it)
    s = re.sub(r"(?<![\d.])0\.(\d+)\b", lambda m: "point " + " ".join(ONES[int(d)] for d in m.group(1)), s)
    s = s.replace('"', "")
    return s

def readback(text):
    """Every token worth a human check: numbers, years, all-caps words, listed words, symbols."""
    rows = []
    for m in re.finditer(r"\$?\d[\d,]*(?:\.\d+)?s?%?|\b[A-Z]{2,}[a-z]?\b|[×≈&$]|\b(?:" + "|".join(re.escape(k) for k in PRON if k[0].isalnum()) + r")\b", text):
        a, b = max(0, m.start() - 25), min(len(text), m.end() + 25)
        ctx = text[a:b].replace("\n", " ")
        rows.append((m.group(0), ctx, normalize(ctx)))
    return rows

if __name__ == "__main__":
    if sys.argv[1] == "--check":
        txt = open(sys.argv[2]).read()
        txt = re.sub(r"\[[^\]]*\]", "", txt.split("\n## Sources")[0])
        txt = "\n".join(l for l in txt.splitlines() if not l.startswith("#"))
        seen = set()
        for tok, ctx, said in readback(txt):
            if (tok, said) in seen: continue
            seen.add((tok, said)); print(f"{tok:>10} | ...{ctx.strip()}... -> {said.strip()}")
    else:
        print(normalize(" ".join(sys.argv[1:])))
