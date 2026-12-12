"""Wrapper: the canonical code is .claude/skills/capital-unwrapped-brand/scripts/analyst.py.
Run this file to re-export the 15 faces into channel/character/faces/."""
import pathlib, runpy, sys
SK = pathlib.Path(__file__).resolve().parents[2] / '.claude/skills/capital-unwrapped-brand/scripts'
sys.path.insert(0, str(SK))
from analyst import analyst, LOCKED, FACES  # noqa: E402,F401
if __name__ == '__main__':
    d = pathlib.Path(__file__).parent / 'faces'; d.mkdir(exist_ok=True)
    for i, e in enumerate(FACES, 1):
        svg = analyst(e, s=600, **LOCKED).replace('<svg aria-hidden="true"', '<svg xmlns="http://www.w3.org/2000/svg"')
        (d / f'{i:02d}-{e}.svg').write_text(svg)
