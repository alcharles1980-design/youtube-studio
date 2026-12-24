#!/usr/bin/env python3
"""PICTURE-NOTE: each AI picture shows what its note (visuals/image_notes.yaml) asked for (MASTER_PLAN phase 3; audit B2: rockets in 26 of 30 pictures that asked for none).

  python3 pipeline/qa/note_match.py content/<folder> [--out DIR] [--quiet]     score every picture, write DIR/note_match.md (every pair) + DIR/note_match_NN.jpg (the flagged ones), then judge

CLIP ViT-B/32, quantised ONNX (MIT; about 155 MB; onnxruntime on the CPU, about 0.1 s a picture), pinned by revision. It is not a captioner: it scores picture against
text, so each picture is judged by the RANK of its own note among all the video's notes (0 = its own note fits best). Sentences that many notes share (the style
boilerplate) are cut first. A rank above warn_rank_share of the notes is reported for the art-director; above fail_rank_share it FAILs a video dated 2026-12-23 or later.
What it cannot do: it does not list what is in a picture, so a small unasked object passes; with under min_notes notes a rank means nothing and every pair is left to
the art-director (reported, never passed). A reviewed pair goes in visuals/picture_checks_ok.yaml (pic_common.py).
contract_check reads the cache only (.cache/note_match/); the model is downloaded and run only from here and from the pictures pack."""
import collections, hashlib, json, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pic_common as pc

REPO, REVISION = 'Xenova/clip-vit-base-patch32', '6b7c523703ae26e39be4b03774966f8571c7f523'
CACHE = pc.CACHE / 'note_match'
PINS = pc.ROOT / 'requirements-picture-checks.txt'


def pins():
    """-> {package: version} of the runtime the scores depend on (onnxruntime 1.29 and 1.23 judged the same pictures differently): one file for local and cloud"""
    return dict(re.findall(r'(?m)^([\w-]+)==([\w.+]+)', PINS.read_text()))


def require_pins():
    import importlib.metadata as md
    for name, want in pins().items():
        try: have = md.version(name)
        except md.PackageNotFoundError: have = 'not installed'
        if have != want: raise RuntimeError(f'the picture-against-note model needs {name}=={want} (this has {have}; the scores differ between versions, so they are not compared): pip install -r requirements-picture-checks.txt')


def clean_notes(notes):
    """-> {id: the note without the sentences shared by many notes}."""
    sent = lambda n: [s.strip() for s in re.split(r'(?<=\.)\s+', n) if s.strip()]
    text = {k: str((v or {}).get('note', '')) for k, v in notes.items()}
    count = collections.Counter(s for n in text.values() for s in set(sent(n)))
    limit = max(3, .03 * len(text))
    return {k: ' '.join(s for s in sent(n) if count[s] <= limit) or n for k, n in text.items() if n}


def clip_embedders():  # pragma: no cover - the real model; tests inject vectors
    """-> (images(paths) -> (n, d), texts(strings) -> (n, d)), unit vectors."""
    require_pins()
    try:
        import numpy as np, onnxruntime as ort
        from PIL import Image
        from huggingface_hub import hf_hub_download
        from tokenizers import Tokenizer
    except ImportError as e: raise RuntimeError(f'the picture-against-note model needs: pip install onnxruntime tokenizers huggingface_hub ({e})')
    get = lambda f: hf_hub_download(REPO, f, revision=REVISION)
    session = lambda f: ort.InferenceSession(get(f), providers=['CPUExecutionProvider'])
    vision, text, tok = session('onnx/vision_model_quantized.onnx'), session('onnx/text_model_quantized.onnx'), Tokenizer.from_file(get('tokenizer.json'))
    mean, std = np.array([.48145466, .4578275, .40821073], np.float32), np.array([.26862954, .26130258, .27577711], np.float32)
    unit = lambda v: v / np.linalg.norm(v)

    def image(p):
        im = Image.open(p).convert('RGB'); k = 224 / min(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.BICUBIC)
        l, t = (im.width - 224) // 2, (im.height - 224) // 2
        a = (np.asarray(im.crop((l, t, l + 224, t + 224)), np.float32) / 255 - mean) / std
        return unit(vision.run(['image_embeds'], {'pixel_values': a.transpose(2, 0, 1)[None]})[0][0])

    def sentence(s):
        ids = tok.encode(s).ids
        if len(ids) > 77: ids = ids[:76] + ids[-1:]
        return unit(text.run(['text_embeds'], {'input_ids': np.array([ids], dtype=np.int64)})[0][0])

    return (lambda paths: np.stack([image(p) for p in paths])), (lambda strings: np.stack([sentence(s) for s in strings]))


def key(video):
    """the cache key: the pictures' bytes, the notes, the model and its pinned runtime."""
    pics = pc.pictures(video); notes = clean_notes(pc.notes(video))
    rows = [[i, pc.sha(pics[i]), notes[i]] for i in sorted(notes) if i in pics]
    return hashlib.sha256(json.dumps([REVISION, pins(), rows]).encode()).hexdigest(), [r[0] for r in rows], notes


def score(video, embedders=None):
    """-> {id: {'rank', 'of', 'cosine', 'fits_better'}}; written to the cache."""
    k, ids, notes = key(video)
    if not ids: return {}
    images, texts = embedders or clip_embedders(); pics = pc.pictures(video)
    sim = images([pics[i] for i in ids]) @ texts([notes[i] for i in ids]).T
    out = {i: {'rank': int((sim[n] > sim[n, n]).sum()), 'of': len(ids), 'cosine': round(float(sim[n, n]), 3), 'fits_better': ids[int(sim[n].argmax())]} for n, i in enumerate(ids)}
    CACHE.mkdir(parents=True, exist_ok=True); t = CACHE / f'{k}.{os.getpid()}.tmp'; t.write_text(json.dumps(out)); os.replace(t, CACHE / f'{k}.json')
    return out


def scores_of(video):
    name = f'{key(video)[0]}.json'      # the key holds the pictures' bytes, the notes, the model and its runtime: a result for other contents has another name
    for f in (pc.cloud_file('note_cache', name), None if pc.gating() else CACHE / name):      # the cloud's scores first; a gate on a strict video takes no other
        try: return json.loads(f.read_text())
        except (AttributeError, OSError, ValueError): pass
    return None


def flagged(scores, T=None):
    """-> (clear mismatches, doubtful) as id lists, worst first."""
    T = T or pc.targets()['note_match']
    order = sorted(scores, key=lambda i: -scores[i]['rank'])
    share = lambda i: scores[i]['rank'] / scores[i]['of']
    fail = [i for i in order if share(i) > T['fail_rank_share']]
    return fail, [i for i in order if i not in fail and share(i) > T['warn_rank_share']]


def report(video, scores, out):
    from PIL import Image, ImageDraw, ImageFont
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    notes = pc.notes(video); pics = pc.pictures(video); fail, warn = flagged(scores)
    lines = [f'# Picture against note, {pc.name_of(video)}', '', f'{len(scores)} pairs; {len(fail)} clear mismatches, {len(warn)} doubtful. Rank 0 = the picture fits its own note best.', '',
             '| picture | verdict | rank | note |', '|---|---|---|---|']
    for i in sorted(scores, key=lambda i: -scores[i]['rank']):
        v = 'MISMATCH' if i in fail else 'doubtful' if i in warn else 'ok'
        lines.append(f'| {i} | {v} | {scores[i]["rank"]} of {scores[i]["of"]} | {str(notes.get(i, {}).get("note", "")).replace("|", "/")} |')
    (out / 'note_match.md').write_text('\n'.join(lines) + '\n')
    look = fail + warn; font = ImageFont.load_default(size=16)
    for page in range(0, len(look), 12):
        img = Image.new('RGB', (448 * 3, 332 * 4), 'white'); d = ImageDraw.Draw(img)
        for n, i in enumerate(look[page:page + 12]):
            x, y = (n % 3) * 448, (n // 3) * 332
            img.paste(Image.open(pics[i]).convert('RGB').resize((448, 256)), (x, y))
            words = f'{i} (rank {scores[i]["rank"]}): {notes.get(i, {}).get("note", "")}'.split(); rows = ['']
            for w in words:
                if d.textlength(rows[-1] + ' ' + w, font=font) > 432: rows.append(w)
                else: rows[-1] = (rows[-1] + ' ' + w).strip()
            for k, t in enumerate(rows[:4]): d.text((x + 8, y + 260 + k * 17), t, fill='black', font=font)
        img.save(out / f'note_match_{page // 12:02d}.jpg', quality=85)


def check(video):
    """-> [(FAIL|WARN|PASS, message)] from the cache."""
    video = pathlib.Path(video); sev = pc.bad(video); ids = key(video)[1]
    if not pc.notes(video): return []
    cmd = pc.cloud_cmd(video)
    s = scores_of(video)
    if s is None: return [(sev, f'PICTURE-NOTE: {len(ids)} pictures not compared with their notes since they last changed: {cmd}')]
    ok = pc.exceptions(video, 'note_match'); T = pc.targets()['note_match']
    res = []
    missing = len(pc.notes(video)) - len(ids)
    if missing: res.append((sev, f'PICTURE-NOTE: {missing} notes have no picture on this machine or no words, so they were not compared'))
    if len(ids) < T['min_notes']:
        left = [i for i in ids if i not in ok]
        if left: res.append(('WARN', f'PICTURE-NOTE: only {len(ids)} notes (under {T["min_notes"]}), a score means nothing: the art-director reads each pair in note_match.md of the cloud pack ({cmd})'))
        return res or [('PASS', f'PICTURE-NOTE: all {len(ids)} pairs reviewed')]
    fail, warn = flagged(s, T)
    fail = [i for i in fail if i not in ok]; warn = [i for i in warn if i not in ok]
    if fail: res.append((sev, f'PICTURE-NOTE: {len(fail)} pictures do not look like their note (e.g. {", ".join(fail[:8])}): redraw or list as reviewed (note_match.md of the cloud pack)'))
    if warn: res.append(('WARN', f'PICTURE-NOTE: {len(warn)} more pictures are doubtful against their note, for the art-director (e.g. {", ".join(warn[:8])})'))
    return res or [('PASS', f'PICTURE-NOTE: {len(ids)} pictures fit their notes')]


def run(video, out=None):
    s = scores_of(video) or score(video)
    if out: report(video, s, out)


if __name__ == '__main__':
    sys.exit(pc.cli(run, check, sys.argv[1:]))
