"""pipeline/cf_image.py rights guard (integration join 6, 15 Dec 2026). Run: python3 tests/test_pipeline_cf_image.py
No real request: urllib.request.urlopen and the key reader are replaced by stubs. klein4 passes; klein9, dev2, any other name and an unknown id are refused
(exit text names klein4, no request made); with --not-for-publication the file is written as <name>_NOTPUB.png and the model is recorded beside it."""
import base64, io, json, pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline')); sys.dont_write_bytecode = True
import cf_image
fails = []
def expect(c, m):
    if not c: fails.append(m)
calls = []
def fake_urlopen(req, timeout=0):
    calls.append(json.loads(req.data)['model']); return io.BytesIO(json.dumps({'image': base64.b64encode(b'PNGDATA').decode()}).encode())
cf_image.urllib.request.urlopen = fake_urlopen; cf_image.key = lambda: 'TEST-ONLY-not-a-key'
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t); out = t / 'a.png'
    expect(cf_image.gen('klein4', 'p', str(out)) == str(out) and out.read_bytes() == b'PNGDATA' and calls == ['@cf/black-forest-labs/flux-2-klein-4b'], 'klein4 did not make the picture under its own name')
    for bad in ('klein9', 'dev2', 'schnell', 'phoenix', 'lucid', '@cf/black-forest-labs/flux-2-klein-9b', 'made-up-model'):
        calls.clear(); o = t / f'{abs(hash(bad))}.png'
        try: cf_image.gen(bad, 'p', str(o)); fails.append(f'{bad} was not refused')
        except SystemExit as e: expect('klein4' in str(e) and '--not-for-publication' in str(e), f'the refusal for {bad} does not say what to do: {e}')
        expect(not calls and not o.exists() and not list(t.glob(f'{o.stem}*')), f'{bad}: a request was made or a file written although it was refused')
    calls.clear(); o = t / 'b.png'; got = cf_image.gen('klein9', 'p', str(o), not_for_publication=True)
    expect(got == str(t / 'b_NOTPUB.png') and pathlib.Path(got).read_bytes() == b'PNGDATA' and not o.exists(), f'a not-for-publication picture did not carry _NOTPUB: {got}')
    expect(calls == ['@cf/black-forest-labs/flux-2-klein-9b'], f'wrong model called: {calls}')
    rec = pathlib.Path(got + '.model.txt'); expect(rec.exists() and 'klein9' in rec.read_text() and 'NOT FOR PUBLICATION' in rec.read_text(), 'the model was not recorded beside the picture')
    # the command line: refused without the flag (exit non-zero, no key needed because the guard runs first)
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/cf_image.py'), 'klein9', str(t / 'c.png'), 'p'], capture_output=True, text=True, timeout=60)
    expect(r.returncode != 0 and 'klein4' in r.stderr and not (t / 'c.png').exists() and 'Traceback' not in r.stderr, f'the command line did not refuse klein9: {r.stderr[-300:]}')
print('\n'.join(fails) if fails else 'cf_image guard tests: all good'); sys.exit(1 if fails else 0)
