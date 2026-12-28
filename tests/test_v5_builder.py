"""The SpaceX v5 page builder (28 Dec 2026): (1) pipeline/render/engine/build.py hands a spec with BUILDER to that file; (2) a picture that is missing FAILS
the build: a placeholder reached a sample ("Picture to come" behind AUGUST 2002)."""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
V5 = ROOT / 'content/2026-12-17-spacex-filings-story/visuals/v5'

def run(*a): return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)

with tempfile.TemporaryDirectory() as d:
    video = pathlib.Path(d) / 'content/v'; (video / 'visuals').mkdir(parents=True); (video / 'voice').mkdir()
    (video / 'visuals/spec.py').write_text("BUILDER = 'visuals/b.py'\nSPEC = []\n")
    (video / 'visuals/b.py').write_text("import sys, pathlib; pathlib.Path(sys.argv[2], 'mine').write_text(sys.argv[1])\n")
    r = run(ROOT / 'pipeline/render/engine/build.py', video, pathlib.Path(d) / 'work')
    assert r.returncode == 0 and (pathlib.Path(d) / 'work/mine').exists(), r.stdout + r.stderr
    if V5.exists():
        (pathlib.Path(d) / 'pipeline').symlink_to(ROOT / 'pipeline')
        import wave, yaml
        (video / 'voice/lines.json').write_text(json.dumps([dict(p=0, s=0, sec='Hook', text='One line.')]))
        (video / 'voice/narration_words.json').write_text(json.dumps(dict(words=[['One', 0.0, 0.5, 0], ['line.', 0.5, 1.0, 0]])))
        for n in ('hook_mix.wav', 'body.wav'):
            with wave.open(str(video / 'voice' / n), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(bytes(16000))
        pic = dict(file='visuals/backgrounds/nowhere.jpg', from_words='One line', credit='ILLUSTRATION', text=dict(type='label', words='One', arrives_on='One', place='bottom left'))
        (video / 'visuals/SCENES.yaml').write_text(yaml.safe_dump(dict(scenes=[dict(paragraph=0, scene='x.1', headline='One', source_line='', pictures=[pic])])))
        r = run(V5 / 'build_scenes.py', video, pathlib.Path(d) / 'w2', '--hook')
        assert r.returncode != 0 and 'V5 BUILD FAIL' in r.stderr and 'SCENES: FAIL' in r.stdout and 'nowhere' in r.stdout, r.stdout + r.stderr
if V5.exists():      # the three build stops of the draft 5d pictures review
    sys.path.insert(0, str(V5)); import stops
    assert stops.kicker('Chapter 3: The dish pays') and not any(stops.kicker(x) for x in ('Promise', 'Payoff', 'Close', 'Hook', None))
    assert stops.too_short([('a', 'gchart', 1.5, 2.5), ('b', 'gchart', 2.5, 2.5)]) == ['a gchart 1.50 s of 2.5']
    said = [['the', 1.0], ['airlines,', 1.4], ['shipping', 2.6]]
    assert stops.label_spoken('Airlines', said, 1.0, 3.0) and not stops.label_spoken('Homes', said, 1.0, 3.0)
    assert not stops.label_spoken('Shipping firms', said, 4.0, 6.0)
    assert stops.label_spoken('Starship (model)', said, 4.0, 6.0)         # the same disclosure written after the name
    assert stops.label_spoken('Model: none in 2025', said, 4.0, 6.0)      # a model disclosure, not a label of a noun
    built = (V5 / 'build_scenes.py').read_text()
    assert all(x in built for x in ('kicker(SEC[', 'short = too_short(WHOLE)', 'label_spoken(pic[', 'if UNSPOKEN', 'if short: sys.exit'))
print('test_v5_builder: OK')
