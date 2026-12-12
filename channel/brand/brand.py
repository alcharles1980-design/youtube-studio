"""Wrapper: the canonical code is .claude/skills/capital-unwrapped-brand/scripts/brand.py.
python channel/brand/brand.py kit OUTDIR | thumb "LEAD" "KEY WORDS" FACE OUT.png"""
import pathlib, runpy, sys
SK = pathlib.Path(__file__).resolve().parents[2] / '.claude/skills/capital-unwrapped-brand/scripts'
sys.path.insert(0, str(SK))
runpy.run_path(str(SK / 'brand.py'), run_name='__main__')
