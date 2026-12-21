"""glyphs.py: every character a built page draws must be in a bundled font (PILOT_LESSONS 210; R20f). A character outside Anton and Inter falls back to a system font that differs
between machines (local against cloud). build.py calls check_page on the built page (its data block included) and stops on a miss.
  python3 pipeline/render/engine/glyphs.py PAGE.html"""
import pathlib, sys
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


def check_file(page):
    miss = check_page(pathlib.Path(page).read_text())
    if miss: raise SystemExit(f"GLYPHS: {page} draws {miss} ({', '.join('U+%04X' % ord(m) for m in miss)}), which no bundled font has: change the text, or bundle an OFL font that has it (env/fonts) before filming")
    return True


if __name__ == '__main__':
    print('ok' if check_file(sys.argv[1]) else '')
