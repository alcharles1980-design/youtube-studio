"""Watch-and-listen review of a full render by Gemini (gate 10c, optional and on trial in channel/QUALITY_STANDARD.md).
Gemini watches and hears the video in about four-minute parts, with the script for each part beside it, and reports
the kinds of fault Albert found by watching v5 (13 Dec 2026), each with a timestamp and a confidence. It is a second
pair of eyes and ears, not a judge: every item it raises is checked (listen to the time, look at the frame) before
anything is changed, and its silence proves nothing.
Uses the watch tool (/home/claude/tools/claude-video, Gemini engine; key in ~/.config/watch). Each part is uploaded to
Google's Files API and deleted after the answer: only for our own unreleased renders, which Albert approved (13 Dec 2026).
Free tier: about 20 parts a day, so one 16-minute video (4-5 parts) can be reviewed about four times a day.
usage: python pipeline/qa/gemini_review.py VIDEO.mp4 CONTENT_DIR OUT_PREFIX [--sentences S.json] [--part-len 240] [--only 0,2]
  CONTENT_DIR  the video's folder (voice/sentences.json and voice/hook_durs.json give the words and their times)
  --sentences  a sentences.json from the render's own voice build when the folder has moved on (e.g. /tmp/v5voice/full)
Writes OUT_PREFIX.json (items with absolute times) and OUT_PREFIX.md; raw answers in OUT_PREFIX_parts/."""
import json, re, subprocess, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'render' / 'engine')); import heavylock  # noqa: E402

WATCH = pathlib.Path('/home/claude/tools/claude-video/skills/watch/scripts/watch.py')
MODELS = ['gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-3.7-flash', 'gemini-3.8-flash']   # 'high demand' (503) or a used-up daily quota (429, ~20 a day per model): try the next
KINDS = {
    'SLIP': 'a word or phrase that sounds wrong or odd to the ear (e.g. "over the year" heard where "years" was meant; "insurance hold")',
    'LIST': 'a list whose last item does not join the others in grammar or rhythm (e.g. "... disputes the bill, a lawyer gets involved, or ...")',
    'AGENCY': 'the same company or person called by two different names in one breath, or a "they" with no clear owner',
    'SLURRED': 'a word the voice slurs, lisps, swallows or mispronounces (compare the heard word with the script)',
    'ENDING': 'a sentence whose last word is rushed, squeezed, clipped, or rises like a question when it should fall',
    'WORDING': 'a plain word that an ordinary viewer would expect differently (e.g. "a railway" where "a railway company" is meant)',
    'SEAM': 'an awkward chapter change or transition: the picture waits, then cuts or cross-fades muddily, or a label appears late',
    'HELD': 'a picture that stays the same for many seconds while the voice talks about something new',
    'MISMATCH': 'the picture shows a figure, name, date or label that differs from what the voice says at that moment',
    'OTHER': 'anything else a first-time viewer would notice as a mistake: audio glitch, clipped sound, garbled on-screen text',
}

PROMPT = """You are a strict first-time viewer checking a finished documentary video before it is published. Watch AND listen.
This clip is part {k} of {n} and runs {L} seconds; give every time relative to the start of THIS clip (0:00).
Here is the script the narrator should be saying in this clip, with approximate clip times:
{script}

Report only real faults a viewer would notice, of these kinds:
{kinds}

Rules: compare what you HEAR with the script word by word and report any word that is not clearly said. Say where a
picture stays unchanged for 5 seconds or more while the voice moves on. Do not report the style choices themselves
(cartoon pictures, a narrator character in the corner, no music). Do not invent faults: if a stretch is clean, report
nothing for it. Give at most 12 items, most serious first.
Answer ONLY with a JSON array in a ```json fenced block; each item:
{{"time": "m:ss", "end": "m:ss", "kind": one of {kindlist}, "heard_or_seen": "what you heard or saw, quoted",
 "script_says": "the script words at that time, or empty", "why": "why a viewer would notice", "confidence": 0.0-1.0,
 "fix": "the smallest change that would fix it"}}"""


def mmss(t): t = max(0.0, t); return f'{int(t // 60)}:{t % 60:04.1f}'
def secs(s):
    try: return sum(float(x) * 60 ** i for i, x in enumerate(reversed(str(s).strip().split(':'))))
    except ValueError: return None


def timeline(content, sentences=None):
    """Every narrated sentence with its time in the video (hook then body; body times restart at the cut)."""
    content = pathlib.Path(content)
    sents = json.load(open(sentences or content / 'voice/sentences.json'))
    hook_d = sum(json.load(open(content / 'voice/hook_durs.json'))['durs'])
    out, body0 = [], None
    for x in sents:
        if x.get('sec') == 'Hook': t = x['t0']
        else:
            body0 = x['t0'] if body0 is None else body0
            t = hook_d + x['t0'] - body0
        out.append(dict(t=t, d=x.get('dur', 0), text=x['text']))
    return out


def ask(clip, question, raw, tries=6):
    import os
    for k in range(tries):
        model = MODELS[k % len(MODELS)]
        r = subprocess.run([sys.executable, WATCH, str(clip), '--engine', 'gemini', '--question', question],
                           capture_output=True, text=True, timeout=900, env=dict(os.environ, WATCH_GEMINI_MODEL=model))
        raw.write_text(r.stdout + '\n\n<!-- stderr -->\n' + r.stderr[-2000:])
        if '## Answer' in r.stdout: return f'(model {model})\n' + r.stdout.split('## Answer', 1)[1]
        time.sleep(20 * (k + 1))
    return None


def parse(answer):
    m = re.search(r'```json\s*(\[.*?\])\s*```', answer, re.S) or re.search(r'(\[\s*\{.*\}\s*\])', answer, re.S)
    if not m: return None
    try: return json.loads(m.group(1))
    except json.JSONDecodeError: return None


def review(video, content, out, sentences=None, part_len=240.0, only=None):
    out = pathlib.Path(out); parts_dir = pathlib.Path(str(out) + '_parts'); parts_dir.mkdir(parents=True, exist_ok=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout)
    lines = timeline(content, sentences)
    n = max(1, round(dur / part_len)); edges = [dur * i / n for i in range(n + 1)]
    items, notes = [], []
    for k in range(n):
        if only is not None and k not in only: continue
        a, b = max(0.0, edges[k] - 3), min(dur, edges[k + 1] + 3)          # 3 s overlap so a seam is never cut in half
        clip = parts_dir / f'part{k}.mp4'
        if not clip.exists():
            with heavylock.held('gemini_review clip'):      # Q12: only while ffmpeg runs, not while the service answers
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{a:.3f}', '-i', video, '-t', f'{b - a:.3f}', '-vf', 'scale=854:-2',
                                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-c:a', 'aac', '-b:a', '128k', clip], check=True)
        script = '\n'.join(f'[{mmss(x["t"] - a)}] {x["text"]}' for x in lines if a - 2 <= x['t'] < b)
        q = PROMPT.format(k=k + 1, n=n, L=round(b - a), script=script or '(no narration)',
                          kinds='\n'.join(f'- {k_}: {v}' for k_, v in KINDS.items()), kindlist=list(KINDS))
        cached = parts_dir / f'part{k}.json'
        if cached.exists(): got = json.load(open(cached))
        else:
            ans = ask(clip, q, parts_dir / f'part{k}.md')
            got = parse(ans) if ans else None
            if got is None: notes.append(f'part {k + 1}: no usable answer (see {parts_dir.name}/part{k}.md)'); continue
            json.dump(got, open(cached, 'w'), indent=1)
        for it in got:
            t0 = secs(it.get('time', '')); t1 = secs(it.get('end', '')) or t0
            if t0 is None: continue
            it.update(t0=round(a + t0, 1), t1=round(a + t1, 1), part=k + 1, at=mmss(a + t0))
            items.append(it)
    # the overlap can report one fault twice: keep the more confident
    items.sort(key=lambda x: x['t0']); kept = []
    for it in items:
        if kept and it['kind'] == kept[-1]['kind'] and abs(it['t0'] - kept[-1]['t0']) < 2.5:
            if float(it.get('confidence', 0)) > float(kept[-1].get('confidence', 0)): kept[-1] = it
            continue
        kept.append(it)
    res = dict(file=str(video), parts=n, part_len=round(dur / n, 1), items=kept, notes=notes)
    out.with_suffix('.json').write_text(json.dumps(res, indent=1))
    L = [f'# Gemini watch-and-listen review: {pathlib.Path(video).name}', '',
         f'{n} parts of about {dur / n:.0f} s. Gemini\'s observations, not checked yet: listen at each time before changing anything.', '']
    L += [f'- {x}' for x in notes]
    L += ['| Time | Kind | Heard or seen | Script | Why | Conf. | Fix |', '|---|---|---|---|---|---|---|']
    L += [f"| {i['at']} | {i['kind']} | {i.get('heard_or_seen', '')} | {i.get('script_says', '')} | {i.get('why', '')} | {i.get('confidence', '')} | {i.get('fix', '')} |" for i in kept]
    out.with_suffix('.md').write_text('\n'.join(L) + '\n')
    return res


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    only = [int(x) for x in opt('--only').split(',')] if opt('--only') else None
    r = review(a[0], a[1], a[2], opt('--sentences'), float(opt('--part-len', 240)), only)
    print(f"{len(r['items'])} items from {r['parts']} parts; notes: {r['notes']}")
