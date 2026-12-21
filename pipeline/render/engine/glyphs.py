"""glyphs.py: every character a built page draws must be in a bundled font (PILOT_LESSONS 210; R20f). A character outside Anton and Inter falls back to a system font that differs
between machines (local against cloud). build.py calls check_page on the built page (its data block included) and stops on a miss.
  python3 pipeline/render/engine/glyphs.py PAGE.html"""
import json, pathlib, sys
FONTS = pathlib.Path(__file__).resolve().parents[3] / 'env/fonts'
_COV = []


def covered():
    if not _COV:
        from fontTools.ttLib import TTFont
        c = set()
        for f in FONTS.glob('*'):
            if f.suffix.lower() in ('.ttf', '.otf'): c |= set(TTFont(f).getBestCmap())
        _COV.append(c)
    return _COV[0]


def check_page(text):
    """-> characters in `text` that no bundled font draws"""
    c = covered(); return sorted({ch for ch in text if ord(ch) > 127 and ch.isprintable() and ord(ch) not in c})


def decode_escapes(text):
    """build.py writes its data with json.dumps, so a script character reaches the page as \\uXXXX (and a surrogate pair for one outside the BMP): decode those before checking."""
    import re
    def one(m):
        try: return json.loads('"' + m.group(0) + '"')
        except ValueError: return ''
    return re.sub(r'(?:\\u[dD][89abAB][0-9a-fA-F]{2}\\u[dD][c-fC-F][0-9a-fA-F]{2})|\\u[0-9a-fA-F]{4}', one, text)


def decode_css(text):
    """CSS escapes (content:'\\2022') inside <style> blocks (hf_rev4_P4)"""
    import re
    return re.sub(r'(?is)(<style.*?>)(.*?)(</style>)', lambda m: m.group(1) + re.sub(r'\\([0-9a-fA-F]{1,6})\s?', lambda e: chr(int(e.group(1), 16)) if int(e.group(1), 16) <= 0x10FFFF else '', m.group(2)) + m.group(3), text)


def check_file(page):
    import html; miss = check_page(html.unescape(decode_css(decode_escapes(pathlib.Path(page).read_text()))))      # json escapes and HTML entities (hf_rev3_P4)
    if miss: raise SystemExit(f"GLYPHS: {page} draws {miss} ({', '.join('U+%04X' % ord(m) for m in miss)}), which no bundled font has: change the text, or bundle an OFL font that has it (env/fonts) before filming")
    return True


if __name__ == '__main__':
    print('ok' if check_file(sys.argv[1]) else '')
