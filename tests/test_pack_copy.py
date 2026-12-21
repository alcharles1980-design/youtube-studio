"""PILOT_LESSONS 115: the pictures pack's check copy holds every data file of visuals/ (scene_plan.json), not only the .py files."""
import pathlib, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[1]
for d in ('pipeline/qa', 'pipeline/voice', 'pipeline/render/engine'): sys.path.insert(0, str(R / d))
import pictures_pack as pp
def test_copy_has_json():
    root = pathlib.Path(tempfile.mkdtemp()); v = root / 'vid'; (v / 'visuals/backgrounds').mkdir(parents=True); (v / 'voice').mkdir()
    (v / 'visuals/spec.py').write_text('SPEC=[]'); (v / 'visuals/scene_plan.json').write_text('{}')
    pp.make_copy({'video': v, 'copy': root / 'zz'})
    assert (root / 'zz/visuals/scene_plan.json').exists() and (root / 'zz/visuals/spec.py').exists()
if __name__ == '__main__':
    test_copy_has_json(); print('pack copy test: all good')
